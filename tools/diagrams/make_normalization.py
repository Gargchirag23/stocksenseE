"""
make_normalization.py - builds the normalization diagrams (UNF -> 1NF -> 2NF -> 3NF -> BCNF),
the functional-dependency diagrams, and one PDF with every diagram of the project.

Writes docs/diagrams/normalization.html; render it with tools/diagrams/render.js.
"""
import html
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "docs" / "diagrams"
e = html.escape


# ------------------------------------------------------------ helpers
def table(name, cols, rows, key=(), fk=(), note="", cls=""):
    head = "".join(f'<th class="{"pk" if c in key else "fk" if c in fk else ""}">{e(c)}</th>' for c in cols)
    body = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in r) + "</tr>" for r in rows)
    keytxt = f'<div class="key">Key: {", ".join(key)}</div>' if key else ""
    return (f'<div class="tbl {cls}"><div class="tname">{e(name)}</div>'
            f'<table><tr>{head}</tr>{body}</table>{keytxt}{f"<div class=note>{note}</div>" if note else ""}</div>')


def fd_svg(attrs, fds, title):
    """Classic FD diagram: attributes in a row of boxes, each FD drawn as a bracket
    above the row from its determinant(s) to its dependents, one level per FD."""
    W_BOX, GAP, X0 = 100, 6, 100
    uid = 'm' + str(abs(hash(title)) % 10**6)   # unique marker ids per diagram
    x = {a: X0 + i * (W_BOX + GAP) for i, a in enumerate(attrs)}
    box_y, box_h, level_h = 40 + len(fds) * 34, 46, 34
    width = X0 + 20 + len(attrs) * (W_BOX + GAP)
    height = box_y + box_h + 60
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{e(title)}">',
             '<defs>' + "".join(
                 f'<marker id="{uid}{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
                 f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for i, (_, _, c, _) in enumerate(fds)) + '</defs>']
    for a in attrs:
        cls = "kbox" if a.startswith("*") else "abox"
        name = a.lstrip("*")
        parts.append(f'<rect x="{x[a]}" y="{box_y}" width="{W_BOX}" height="{box_h}" rx="4" class="{cls}"/>'
                     f'<text x="{x[a] + W_BOX / 2}" y="{box_y + 28}" text-anchor="middle" class="{"ktxt" if cls == "kbox" else "atxt"}">{e(name)}</text>')
    for i, (lhs, rhs, colour, label) in enumerate(fds):
        level = box_y - 16 - i * level_h
        xs = [x[a] + W_BOX / 2 + (i % 3 - 1) * 14 for a in lhs]
        xt = [x[a] + W_BOX / 2 + (i % 3 - 1) * 14 for a in rhs]
        left, right = min(xs + xt), max(xs + xt)
        parts.append(f'<line x1="{left}" y1="{level}" x2="{right}" y2="{level}" stroke="{colour}" stroke-width="2.5"/>')
        for sx in xs:
            parts.append(f'<line x1="{sx}" y1="{box_y}" x2="{sx}" y2="{level}" stroke="{colour}" stroke-width="2.5"/>'
                         f'<circle cx="{sx}" cy="{box_y - 3}" r="4" fill="{colour}"/>')
        for tx in xt:
            parts.append(f'<line x1="{tx}" y1="{level}" x2="{tx}" y2="{box_y - 2}" stroke="{colour}" stroke-width="2.5" marker-end="url(#{uid}{i})"/>')
        parts.append(f'<text x="{left - 6}" y="{level + 5}" text-anchor="end" class="fdl" fill="{colour}">{e(label)}</text>')
    parts.append(f'<text x="{X0}" y="{height - 18}" class="cap">Dot = determinant (left side of the FD); arrow = dependent attribute. Shaded boxes are the key of the relation.</text>')
    parts.append("</svg>")
    return "".join(parts)


# ------------------------------------------------------------ data (same rows as docs/normalization.md)
R = "₹"
unf_rows = [
    ["101", "03-12-2025", "Sri Lakshmi Textiles", "Bengaluru", "9845011111",
     '<span class="rep">CS-ANK-WHT : Cotton Ankle Socks White : Cotton Socks : 10 : 291<br>WS-THM-BLK : Thermal Socks Black : Woollen &amp; Thermal : 6 : 699</span>',
     '<span class="rep">Tiruppur Knitwear (Tiruppur)<br>Ludhiana Woollen Mills (Ludhiana)</span>'],
    ["102", "05-12-2025", "Hubballi Vastra Bhandar", "Hubballi", "9448010101",
     '<span class="rep">WS-THM-BLK : Thermal Socks Black : Woollen &amp; Thermal : 8 : 699</span>',
     '<span class="rep">Ludhiana Woollen Mills (Ludhiana)<br>Tiruppur Knitwear (Tiruppur)</span>'],
    ["103", "05-12-2025", "Sri Lakshmi Textiles", "Bengaluru", "9845011111",
     '<span class="rep">ST-COT-WHT : Cotton Sewing Thread White : Sewing Thread : 12 : 223</span>',
     '<span class="rep">Erode Cotton Spinners (Erode)<br>Kolkata Thread House (Kolkata)</span>'],
]
nf1 = [
    ["101", "03-12-2025", "9845011111", '<span class="dup">Sri Lakshmi Textiles</span>', '<span class="dup">Bengaluru</span>', "CS-ANK-WHT", "Cotton Ankle Socks White", "Cotton Socks", "Everyday cotton…", "240", "10", "291"],
    ["101", "03-12-2025", "9845011111", '<span class="dup">Sri Lakshmi Textiles</span>', '<span class="dup">Bengaluru</span>', "WS-THM-BLK", '<span class="dup">Thermal Socks Black</span>', '<span class="dup">Woollen &amp; Thermal</span>', "Winter wear…", "540", "6", "699"],
    ["102", "05-12-2025", "9448010101", "Hubballi Vastra Bhandar", "Hubballi", "WS-THM-BLK", '<span class="dup">Thermal Socks Black</span>', '<span class="dup">Woollen &amp; Thermal</span>', "Winter wear…", "540", "8", "699"],
    ["103", "05-12-2025", "9845011111", '<span class="dup">Sri Lakshmi Textiles</span>', '<span class="dup">Bengaluru</span>', "ST-COT-WHT", "Cotton Sewing Thread White", "Sewing Thread", "Cotton sewing…", "180", "12", "223"],
]
nf1_cols = ["order_no", "order_date", "shop_phone", "shop_name", "shop_city", "sku", "product_name", "category_name", "category_desc", "cost_price", "qty", "unit_price"]

FDS_MAIN = [
    (["*order_no"], ["order_date", "shop_phone"], "#1f77b4", "FD1"),
    (["shop_phone"], ["shop_name", "shop_city"], "#d62728", "FD2 (transitive)"),
    (["*sku"], ["product_name", "category_name", "cost_price"], "#2ca02c", "FD3 (partial)"),
    (["category_name"], ["category_desc"], "#9467bd", "FD4 (transitive)"),
    (["*order_no", "*sku"], ["qty", "unit_price"], "#e07a2f", "FD5 (full)"),
]
ATTRS_MAIN = ["*order_no", "order_date", "shop_phone", "shop_name", "shop_city", "*sku", "product_name",
              "category_name", "category_desc", "cost_price", "qty", "unit_price"]
FDS_SUP = [
    (["*supplier_gstin"], ["supplier_name", "supplier_city"], "#d62728", "FD6 (partial)"),
    (["*sku", "*supplier_gstin"], ["supply_price", "lead_time_days"], "#e07a2f", "FD7 (full)"),
]
ATTRS_SUP = ["*sku", "*supplier_gstin", "supplier_name", "supplier_city", "supply_price", "lead_time_days"]


def step(n, title, sub):
    return f'<div class="stephead"><span class="nf">{n}</span><div><h2>{e(title)}</h2><p>{sub}</p></div></div>'


sections = []

# 0 - overview of the steps
sections.append(f'''<section id="n0_overview" class="sheet">
<h1>StockSense – Normalization at a glance</h1>
<div class="flow">
 <div class="fstep"><b>UNF</b><span>Sales register: repeating groups in one cell</span></div><div class="arrow">→</div>
 <div class="fstep"><b>1NF</b><span>Atomic values · key (order_no, sku)</span><i>removes repeating groups</i></div><div class="arrow">→</div>
 <div class="fstep"><b>2NF</b><span>5 tables</span><i>removes partial dependencies (FD1, FD3, FD6)</i></div><div class="arrow">→</div>
 <div class="fstep"><b>3NF</b><span>7 tables</span><i>removes transitive dependencies (FD2, FD4)</i></div><div class="arrow">→</div>
 <div class="fstep last"><b>BCNF</b><span>Every determinant is a candidate key</span><i>= tables in 01_schema.sql</i></div>
</div>
<table class="sum"><tr><th>Normal form</th><th>Rule</th><th>Problem found in our data</th><th>Fix</th></tr>
<tr><td>1NF</td><td>Atomic values, no repeating groups</td><td>“items” and “suppliers” cells hold many values</td><td>One row per order line; suppliers moved to their own relation</td></tr>
<tr><td>2NF</td><td>No partial dependency on part of a composite key</td><td>order_no → order_date, shop… ; sku → product details ; gstin → supplier details</td><td>Split into ORDER, PRODUCT, ORDER_ITEM, SUPPLIER, PRODUCT_SUPPLIER</td></tr>
<tr><td>3NF</td><td>No transitive dependency (non-key → non-key)</td><td>shop_phone → shop_name, city ; category_name → description</td><td>Split out CUSTOMER and CATEGORY</td></tr>
<tr><td>BCNF</td><td>Every determinant is a superkey</td><td>None left: only keys (id, sku, gstin, phone, name) determine other columns</td><td>No change needed</td></tr></table>
</section>''')

# 1 - UNF
sections.append(f'''<section id="n1_unf" class="sheet">
{step("UNF", "Unnormalized: the owner’s sales register", "One spreadsheet row per order. The highlighted cells hold <b>repeating groups</b> (several items and several suppliers in one cell).")}
{table("SALES_REGISTER (UNF)", ["order_no", "order_date", "shop_name", "shop_city", "shop_phone", "items  (sku : product : category : qty : price)", "supplier_details"], unf_rows)}
<div class="anoms">
 <div class="anom"><b>Insertion anomaly</b>A new shop (e.g. Panaji Kids Wear) cannot be recorded until it places an order.</div>
 <div class="anom"><b>Update anomaly</b>Sri Lakshmi Textiles’ phone is repeated in 30+ rows; changing only some leaves two different numbers.</div>
 <div class="anom"><b>Deletion anomaly</b>Deleting order 102 (Hubballi’s only order) also deletes the shop’s city and phone.</div>
</div></section>''')

# 2 - FD diagrams
sections.append(f'''<section id="n2_fd" class="sheet">
{step("FD", "Functional dependency diagrams", "Each line shows X → Y: knowing the value of X fixes the value of Y.")}
<h3>Sales relation (after making values atomic)</h3>
<div class="svgwrap">{fd_svg(ATTRS_MAIN, FDS_MAIN, "FD diagram of the sales relation")}</div>
<h3>Product–supplier relation</h3>
<div class="svgwrap">{fd_svg(ATTRS_SUP, FDS_SUP, "FD diagram of the product supplier relation")}</div>
<table class="sum"><tr><th>FD</th><th>Dependency</th><th>Type w.r.t. key</th><th>Removed in</th></tr>
<tr><td>FD1</td><td>order_no → order_date, shop_phone</td><td>Partial (part of key order_no, sku)</td><td>2NF</td></tr>
<tr><td>FD2</td><td>shop_phone → shop_name, shop_city</td><td>Transitive (order_no → shop_phone → …)</td><td>3NF</td></tr>
<tr><td>FD3</td><td>sku → product_name, category_name, cost_price</td><td>Partial</td><td>2NF</td></tr>
<tr><td>FD4</td><td>category_name → category_desc</td><td>Transitive (sku → category_name → …)</td><td>3NF</td></tr>
<tr><td>FD5</td><td>(order_no, sku) → qty, unit_price</td><td>Full dependency on the whole key</td><td>stays (SO_ITEM)</td></tr>
<tr><td>FD6</td><td>supplier_gstin → supplier_name, supplier_city</td><td>Partial (part of key sku, gstin)</td><td>2NF</td></tr>
<tr><td>FD7</td><td>(sku, supplier_gstin) → supply_price, lead_time_days</td><td>Full</td><td>stays (PRODUCT_SUPPLIER)</td></tr></table>
</section>''')

# 3 - 1NF
sections.append(f'''<section id="n3_1nf" class="sheet">
{step("1NF", "First Normal Form: atomic values", "Every cell now holds one value: one row per order line. Key = <b>(order_no, sku)</b>. Grey cells show the redundancy that is still there.")}
{table("SALES_1NF", nf1_cols, nf1, key=("order_no", "sku"))}
{table("PRODUCT_SUPPLIER_1NF", ["sku", "supplier_gstin", "supplier_name", "supplier_city", "supply_price", "lead_time_days"],
       [["WS-THM-BLK", "03AACFL7788M1ZQ", '<span class="dup">Ludhiana Woollen Mills</span>', '<span class="dup">Ludhiana</span>', "540.00", "10"],
        ["WS-THM-BLK", "33AABCT4521K1Z8", "Tiruppur Knitwear Exports", "Tiruppur", "572.40", "5"],
        ["WS-THM-GRY", "03AACFL7788M1ZQ", '<span class="dup">Ludhiana Woollen Mills</span>', '<span class="dup">Ludhiana</span>', "540.00", "10"]],
       key=("sku", "supplier_gstin"))}
</section>''')

# 4 - 2NF
sections.append(f'''<section id="n4_2nf" class="sheet">
{step("2NF", "Second Normal Form: remove partial dependencies", "Attributes that depend on only <b>part</b> of a composite key move to their own table (FD1, FD3, FD6).")}
<div class="decomp">
 <div class="from">SALES_1NF<br><small>(order_no, sku)</small></div><div class="bigarrow">⟶</div>
 <div class="tgrid">
 {table("ORDER_2NF", ["order_no", "order_date", "shop_phone", "shop_name", "shop_city"], [["101", "03-12-2025", "9845011111", '<span class="dup">Sri Lakshmi Textiles</span>', '<span class="dup">Bengaluru</span>'], ["102", "05-12-2025", "9448010101", "Hubballi Vastra Bhandar", "Hubballi"], ["103", "05-12-2025", "9845011111", '<span class="dup">Sri Lakshmi Textiles</span>', '<span class="dup">Bengaluru</span>']], key=("order_no",), note="still transitive: order_no → shop_phone → shop_name")}
 {table("PRODUCT_2NF", ["sku", "product_name", "category_name", "category_desc", "cost_price"], [["CS-ANK-WHT", "Cotton Ankle Socks White", "Cotton Socks", "Everyday cotton…", "240"], ["WS-THM-BLK", "Thermal Socks Black", '<span class="dup">Woollen &amp; Thermal</span>', '<span class="dup">Winter wear…</span>', "540"]], key=("sku",), note="still transitive: sku → category_name → category_desc")}
 {table("ORDER_ITEM_2NF", ["order_no", "sku", "qty", "unit_price"], [["101", "CS-ANK-WHT", "10", "291"], ["101", "WS-THM-BLK", "6", "699"], ["102", "WS-THM-BLK", "8", "699"], ["103", "ST-COT-WHT", "12", "223"]], key=("order_no", "sku"), cls="ok")}
 </div></div>
<div class="decomp">
 <div class="from">PRODUCT_SUPPLIER_1NF<br><small>(sku, gstin)</small></div><div class="bigarrow">⟶</div>
 <div class="tgrid">
 {table("SUPPLIER_2NF", ["supplier_gstin", "supplier_name", "supplier_city"], [["03AACFL7788M1ZQ", "Ludhiana Woollen Mills", "Ludhiana"], ["33AABCT4521K1Z8", "Tiruppur Knitwear Exports", "Tiruppur"]], key=("supplier_gstin",), cls="ok")}
 {table("PRODUCT_SUPPLIER_2NF", ["sku", "supplier_gstin", "supply_price", "lead_time_days"], [["WS-THM-BLK", "03AACFL7788M1ZQ", "540.00", "10"], ["WS-THM-BLK", "33AABCT4521K1Z8", "572.40", "5"]], key=("sku", "supplier_gstin"), cls="ok")}
 </div></div>
</section>''')

# 5 - 3NF / BCNF
sections.append(f'''<section id="n5_3nf" class="sheet">
{step("3NF", "Third Normal Form and BCNF: remove transitive dependencies", "Shop details move to CUSTOMER and category details to CATEGORY (FD2, FD4). Surrogate keys are added. Every determinant is now a key, so all tables are in <b>BCNF</b>.")}
<div class="tgrid three">
{table("customer", ["customer_id", "shop_name", "city", "phone"], [["1", "Sri Lakshmi Textiles", "Bengaluru", "9845011111"], ["10", "Hubballi Vastra Bhandar", "Hubballi", "9448010101"]], key=("customer_id",), note="phone UNIQUE", cls="ok")}
{table("sales_order", ["so_id", "customer_id", "order_date"], [["101", "1", "2025-12-03"], ["102", "10", "2025-12-05"], ["103", "1", "2025-12-05"]], key=("so_id",), fk=("customer_id",), cls="ok")}
{table("so_item", ["so_id", "product_id", "quantity", "unit_price"], [["101", "1", "10", "291"], ["101", "8", "6", "699"], ["102", "8", "8", "699"], ["103", "22", "12", "223"]], key=("so_id", "product_id"), cls="ok")}
{table("category", ["category_id", "name", "description"], [["1", "Cotton Socks", "Everyday cotton…"], ["2", "Woollen &amp; Thermal Socks", "Winter wear…"], ["5", "Sewing Thread", "Cotton sewing…"]], key=("category_id",), note="name UNIQUE", cls="ok")}
{table("product", ["product_id", "sku", "name", "category_id", "cost_price"], [["1", "CS-ANK-WHT", "Cotton Ankle Socks White", "1", "240"], ["8", "WS-THM-BLK", "Thermal Socks Black", "2", "540"], ["22", "ST-COT-WHT", "Cotton Sewing Thread White 40s", "5", "180"]], key=("product_id",), fk=("category_id",), note="sku UNIQUE", cls="ok")}
{table("supplier", ["supplier_id", "name", "gstin", "city"], [["1", "Tiruppur Knitwear Exports", "33AABCT4521K1Z8", "Tiruppur"], ["2", "Ludhiana Woollen Mills", "03AACFL7788M1ZQ", "Ludhiana"]], key=("supplier_id",), note="gstin UNIQUE", cls="ok")}
{table("product_supplier", ["product_id", "supplier_id", "supply_price", "lead_time_days"], [["8", "2", "540.00", "10"], ["8", "1", "572.40", "5"]], key=("product_id", "supplier_id"), cls="ok")}
</div>
<table class="sum"><tr><th>Anomaly</th><th>Fixed because…</th></tr>
<tr><td>Insertion</td><td>A new shop is just a row in <b>customer</b>; no order needed.</td></tr>
<tr><td>Update</td><td>A shop’s phone is stored once, in <b>customer</b>.</td></tr>
<tr><td>Deletion</td><td>Deleting an order removes rows from sales_order / so_item only; the shop survives.</td></tr></table>
<p class="foot">Added for operations (also BCNF): warehouse, stock, purchase_order, po_item, stock_movement → 12 tables in <b>sql/01_schema.sql</b>.</p>
</section>''')

CSS = """
*{box-sizing:border-box} body{margin:0;font:14px/1.45 Arial,Helvetica,sans-serif;color:#14213D;background:#fff}
.sheet{width:1500px;padding:36px 44px;page-break-after:always;background:#fff}
h1{font-size:30px;margin:0 0 24px} h2{font-size:24px;margin:0} h3{font-size:17px;margin:22px 0 8px}
.stephead{display:flex;gap:18px;align-items:center;margin-bottom:20px}.stephead p{margin:4px 0 0;color:#4A5568;font-size:15px}
.nf{background:#1F4E79;color:#fff;font-weight:700;font-size:22px;padding:10px 16px;border-radius:6px;min-width:84px;text-align:center}
.tbl{margin:0 0 18px;border:2px solid #1F4E79;border-radius:6px;overflow:hidden;background:#fff}
.tbl.ok{border-color:#2E8B57}.tbl.ok .tname{background:#2E8B57}
.tname{background:#1F4E79;color:#fff;font-weight:700;padding:6px 10px;font-size:15px}
table{border-collapse:collapse;width:100%} th,td{border:1px solid #c8cfd8;padding:5px 8px;text-align:left;vertical-align:top;font-size:13px}
th{background:#E8EDF4} th.pk{background:#FFE9A8;text-decoration:underline} th.fk{background:#E3D7F5;font-style:italic}
.key,.note{font-size:12px;padding:4px 10px;color:#4A5568;background:#F6F7F9}.note{color:#B3261E}
.rep{background:#FFE0E0;display:inline-block;padding:2px 4px;border:1px dashed #B3261E}
.dup{background:#E6E6E6;padding:0 3px}
.anoms{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px}.anom{border-left:6px solid #B3261E;background:#FDF1F0;padding:10px 12px}.anom b{display:block;margin-bottom:4px}
.svgwrap{overflow:hidden} .abox{fill:#fff;stroke:#1F4E79;stroke-width:1.5}.kbox{fill:#FFE9A8;stroke:#1F4E79;stroke-width:2}
.atxt{font:12px Arial;fill:#14213D}.ktxt{font:bold 12px Arial;fill:#14213D;text-decoration:underline}.fdl{font:bold 13px Arial;paint-order:stroke;stroke:#fff;stroke-width:5px}.cap{font:12px Arial;fill:#4A5568}
.sum{margin-top:18px}.sum th{background:#1F4E79;color:#fff}
.decomp{display:flex;gap:14px;align-items:flex-start;margin-bottom:10px}.from{min-width:150px;border:2px dashed #1F4E79;border-radius:6px;padding:14px;font-weight:700;text-align:center;margin-top:20px}
.bigarrow{font-size:40px;color:#1F4E79;margin-top:14px}.tgrid{display:grid;grid-template-columns:1fr 1fr;gap:14px;flex:1}.tgrid.three{grid-template-columns:1fr 1fr 1fr}
.flow{display:flex;align-items:stretch;gap:8px;margin-bottom:26px}.fstep{flex:1;border:2px solid #1F4E79;border-radius:8px;padding:14px;display:flex;flex-direction:column;gap:6px}
.fstep b{font-size:26px;color:#1F4E79}.fstep i{font-size:12px;color:#B85A17;font-style:normal;font-weight:700}.fstep.last{background:#1F4E79;color:#fff}.fstep.last b{color:#FFE600}.fstep.last i{color:#FFE600}
.arrow{font-size:34px;color:#1F4E79;align-self:center}.foot{margin-top:14px;font-size:15px}
.cover h1{font-size:40px}.fig img{width:100%;border:1px solid #ddd}.fig p{color:#4A5568}
"""

figs = f'''
<section class="sheet cover"><h1>StockSense – Diagrams</h1>
<p style="font-size:18px">ER diagram (Chen and crow’s-foot notation), relational schema diagram, functional dependency diagrams and normalization steps.</p>
<ol style="font-size:17px;line-height:1.9"><li>ER diagram – Chen notation</li><li>ER diagram – crow’s-foot notation</li><li>Relational schema diagram</li><li>Normalization at a glance</li><li>UNF – sales register and anomalies</li><li>Functional dependency diagrams</li><li>1NF</li><li>2NF</li><li>3NF and BCNF</li></ol></section>
<section class="sheet fig"><h2>1. ER diagram – Chen notation</h2>
<p>Rectangle = entity · double rectangle = weak entity · diamond = relationship · double diamond = identifying relationship · ellipse = attribute · <u>underlined</u> = key · dashed ellipse = derived attribute · double line = total participation · 1 / N / M = cardinality.</p>
<img src="01_er_diagram_chen.png" alt="ER diagram in Chen notation"></section>
<section class="sheet fig"><h2>2. ER diagram – crow’s-foot notation</h2>
<p>|| = exactly one · o| = zero or one · |{{ = one or many · o{{ = zero or many.</p>
<img src="02_er_diagram_crowsfoot.png" alt="ER diagram in crow's-foot notation"></section>
<section class="sheet fig"><h2>3. Relational schema diagram</h2>
<p>Generated from MySQL’s information_schema, so it matches the database exactly. Arrows go from each foreign key to the primary key it references, labelled with the ON DELETE rule.</p>
<img src="03_schema_diagram.png" alt="Relational schema diagram"></section>
'''

page = f"<!doctype html><html><head><meta charset='utf-8'><title>StockSense diagrams</title><style>{CSS}</style></head><body>{figs}{''.join(sections)}</body></html>"
(OUT / "all_diagrams.html").write_text(page, encoding="utf-8")
print("wrote", OUT / "all_diagrams.html")
