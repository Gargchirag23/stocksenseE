"""
make_schema_diagram.py - draws the relational schema diagram straight from MySQL's
information_schema, so it always matches the real database.

Usage (MySQL running, stocksense loaded):
    python tools/diagrams/make_schema_diagram.py
    dot -Tpng -Gdpi=130 docs/diagrams/schema.dot -o docs/diagrams/03_schema_diagram.png
"""
import pathlib
import subprocess

DB = "stocksense"


def mysql(sql):
    out = subprocess.run(["mysql", "-uroot", "-N", "-B", DB, "-e", sql], capture_output=True, text=True, check=True).stdout
    return [line.split("\t") for line in out.strip("\n").split("\n") if line]


columns = mysql("""
    SELECT TABLE_NAME, COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_KEY
    FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = 'stocksense'
      AND TABLE_NAME IN (SELECT TABLE_NAME FROM information_schema.TABLES
                         WHERE TABLE_SCHEMA = 'stocksense' AND TABLE_TYPE = 'BASE TABLE')
    ORDER BY TABLE_NAME, ORDINAL_POSITION""")
pks = {(t, c) for t, c in mysql("""
    SELECT TABLE_NAME, COLUMN_NAME FROM information_schema.KEY_COLUMN_USAGE
    WHERE TABLE_SCHEMA = 'stocksense' AND CONSTRAINT_NAME = 'PRIMARY'""")}
fks = mysql("""
    SELECT k.TABLE_NAME, k.COLUMN_NAME, k.REFERENCED_TABLE_NAME, k.REFERENCED_COLUMN_NAME, r.DELETE_RULE, k.CONSTRAINT_NAME
    FROM information_schema.KEY_COLUMN_USAGE k
    JOIN information_schema.REFERENTIAL_CONSTRAINTS r
      ON r.CONSTRAINT_SCHEMA = k.CONSTRAINT_SCHEMA AND r.CONSTRAINT_NAME = k.CONSTRAINT_NAME
    WHERE k.TABLE_SCHEMA = 'stocksense' AND k.REFERENCED_TABLE_NAME IS NOT NULL
    ORDER BY k.TABLE_NAME, k.CONSTRAINT_NAME, k.ORDINAL_POSITION""")
uniques = {(t, c) for t, c in mysql("""
    SELECT s.TABLE_NAME, s.COLUMN_NAME FROM information_schema.STATISTICS s
    WHERE s.TABLE_SCHEMA = 'stocksense' AND s.NON_UNIQUE = 0 AND s.INDEX_NAME <> 'PRIMARY'""")}
fk_cols = {(t, c) for t, c, *_ in fks}

tables = {}
for t, c, typ, nullable, _ in columns:
    tables.setdefault(t, []).append((c, typ, nullable))

GROUP = {  # colour per area of the business
    "category": "#DCE8F7", "product": "#DCE8F7", "supplier": "#DCE8F7", "product_supplier": "#DCE8F7",
    "warehouse": "#E3F1E3", "stock": "#E3F1E3", "stock_movement": "#E3F1E3",
    "purchase_order": "#FCE9D6", "po_item": "#FCE9D6",
    "customer": "#F3E3F3", "sales_order": "#F3E3F3", "so_item": "#F3E3F3",
}

lines = ['digraph schema {',
         '  graph [rankdir=LR, fontname="Helvetica", label="StockSense – Relational Schema Diagram (generated from MySQL information_schema)", '
         'labelloc=t, fontsize=24, nodesep=0.5, ranksep=1.3, pad=0.4, splines=true, bgcolor="white"];',
         '  node [shape=plain, fontname="Helvetica"];',
         '  edge [color="#1F4E79", penwidth=1.4, arrowsize=0.9, arrowhead=normal, fontname="Helvetica", fontsize=11, fontcolor="#555555"];']
for t, cols in tables.items():
    rows = [f'<TR><TD BGCOLOR="#1F4E79" COLSPAN="2"><FONT COLOR="white" POINT-SIZE="15"><B>{t}</B></FONT></TD></TR>']
    for c, typ, nullable in cols:
        mark = []
        if (t, c) in pks: mark.append("PK")
        if (t, c) in fk_cols: mark.append("FK")
        if (t, c) in uniques and (t, c) not in pks: mark.append("UQ")
        name = c
        if (t, c) in pks: name = f"<B><U>{c}</U></B>"
        elif (t, c) in fk_cols: name = f"<I>{c}</I>"
        typ_txt = typ.upper().replace("UNSIGNED", "").strip() + ("" if nullable == "NO" else " NULL")
        tag = " ".join(mark)
        rows.append(f'<TR><TD ALIGN="LEFT" PORT="{c}_in" BGCOLOR="{GROUP.get(t, "#FFFFFF")}">'
                    f'{name}{f" <FONT COLOR=\"#B85A17\" POINT-SIZE=\"10\"><B>{tag}</B></FONT>" if tag else ""}</TD>'
                    f'<TD ALIGN="LEFT" PORT="{c}_out" BGCOLOR="#FFFFFF"><FONT COLOR="#555555" POINT-SIZE="11">{typ_txt}</FONT></TD></TR>')
    lines.append(f'  {t} [label=<<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="5" COLOR="#1F4E79">{"".join(rows)}</TABLE>>];')

seen = set()
for t, c, rt, rc, rule, cname in fks:
    if cname in seen and t == "stock_movement":
        continue          # composite FK: draw one arrow for (product_id, warehouse_id)
    seen.add(cname)
    label = "ON DELETE " + rule
    if t == "stock_movement":
        label = "(product_id, warehouse_id) → stock\\nON DELETE " + rule   # composite foreign key
    lines.append(f'  {t}:{c}_out:e -> {rt}:{rc}_in:w [label="{label}"];')

lines.append('  legend [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" COLOR="#999999">'
             '<TR><TD ALIGN="LEFT"><B>Legend</B></TD></TR>'
             '<TR><TD ALIGN="LEFT"><B><U>column</U></B> PK = primary key</TD></TR>'
             '<TR><TD ALIGN="LEFT"><I>column</I> FK = foreign key</TD></TR>'
             '<TR><TD ALIGN="LEFT">UQ = UNIQUE (candidate key)</TD></TR>'
             '<TR><TD ALIGN="LEFT">arrow: FK → referenced PK</TD></TR>'
             '<TR><TD ALIGN="LEFT">NULL = column may be empty</TD></TR></TABLE>>];')
lines.append('}')

out = pathlib.Path(__file__).resolve().parents[2] / "docs" / "diagrams" / "schema.dot"
out.write_text("\n".join(lines), encoding="utf-8")
print(f"{len(tables)} tables, {len(seen)} foreign keys -> {out}")
