"""TRANG ADMIN: đăng nhập, dashboard KPI/lợi nhuận, sản phẩm, đơn hàng, cài đặt, kết nối."""
import hmac, json, os, secrets
from functools import wraps
from flask import Blueprint, render_template, request, session, redirect, flash, url_for
from werkzeug.utils import secure_filename
import config
from database.db import get_db, setting, set_setting
from services.pricing_service import price_parts, weight_fee
from services.order_service import STATUSES, log
from integrations.bank import sepay
from integrations.shipping import spx
bp = Blueprint("admin", __name__, url_prefix="/admin", template_folder="templates")
def admin_only(f):
    @wraps(f)
    def w(*a, **k): return f(*a, **k) if session.get("admin") else redirect(url_for("admin.login"))
    return w
@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if config.ADMIN_PASSWORD and hmac.compare_digest(request.form.get("pw", ""), config.ADMIN_PASSWORD):
            session["admin"] = True; return redirect(url_for("admin.dashboard"))
        flash("Sai mật khẩu (hoặc chưa đặt ADMIN_PASSWORD)")
    return render_template("admin/login.html")
@bp.route("/logout")
def logout(): session.pop("admin", None); return redirect(url_for("customer.shop"))
@bp.route("/")
@admin_only
def dashboard():
    db, d1, d2 = get_db(), request.args.get("from", ""), request.args.get("to", "")
    rows = db.execute("SELECT * FROM orders WHERE (?='' OR date(created)>=?) AND (?='' OR date(created)<=?)", (d1, d1, d2, d2)).fetchall()
    ok = [o for o in rows if o["status"] != "Đã hủy"]; paid = [o for o in ok if o["pay_status"] == "paid"]
    k = {"total": len(rows), "new": sum(o["status"] == "Chờ xác nhận" for o in rows), "paid": len(paid),
         "shipping": sum(o["status"] in ("Đang vận chuyển", "Đang giao") for o in rows),
         "done": sum(o["status"] == "Giao thành công" for o in rows), "cancel": sum(o["status"] == "Đã hủy" for o in rows)}
    rev = cost = wf = qty = kg = actual = 0; no_w = 0
    for o in paid:
        for i in json.loads(o["items"]):
            rev += i["price"] * i["qty"]; cost += i["cost"] * i["qty"]; wf += i["weight_fee"] * i["qty"]; qty += i["qty"]
        if o["actual_kg"]: kg += o["actual_kg"]; actual += weight_fee(o["actual_kg"])
        else: no_w += 1
    fixed = qty * config.BASE_FEE
    rep = {"rev": rev, "cost": cost, "wf": wf, "fixed": fixed, "gross": rev - cost, "net": rev - cost - wf - fixed,
           "qty": qty, "kg": kg, "actual": actual, "diff": actual - wf, "no_w": no_w}
    return render_template("admin/dashboard.html", k=k, r=rep, d1=d1, d2=d2)
@bp.route("/products")
@admin_only
def products():
    rate = setting("cny_rate"); eid = request.args.get("edit", type=int)
    ps = [{"p": p, "pp": price_parts(p["cost_cny"], rate, p["weight_kg"])} for p in get_db().execute("SELECT * FROM products ORDER BY id DESC")]
    edit = get_db().execute("SELECT * FROM products WHERE id=?", (eid,)).fetchone() if eid else None
    return render_template("admin/products.html", ps=ps, edit=edit, rate=rate)
@bp.post("/products/save")
@admin_only
def product_save():
    f, db = request.form, get_db()
    try:
        v = (f["name"].strip(), f["category"].strip(), float(f["cost_cny"]), float(f["weight_kg"]), int(f["stock"]), f.get("description", ""), f["status"])
        assert v[0] and v[1] and v[2] >= 0 and v[3] >= 0 and v[4] >= 0 and v[6] in ("preorder", "instock")
    except Exception: flash("Điền đủ & đúng các trường bắt buộc (cân nặng nhập 0 nếu không cân)"); return redirect(url_for("admin.products"))
    imgs = []
    for fl in request.files.getlist("images"):
        if fl and fl.filename and fl.filename.rsplit(".", 1)[-1].lower() in ("jpg", "jpeg", "png", "webp", "gif"):
            n = secrets.token_hex(4) + "_" + secure_filename(fl.filename); fl.save(os.path.join(config.BASE, "static", "uploads", n)); imgs.append(n)
    pid = f.get("id", type=int)
    if pid:   # sửa: chỉ ghi dữ liệu gốc, giá luôn tính lại → không cộng phí cân 2 lần
        old = db.execute("SELECT images FROM products WHERE id=?", (pid,)).fetchone()["images"]
        db.execute("UPDATE products SET name=?,category=?,cost_cny=?,weight_kg=?,stock=?,description=?,status=?,images=? WHERE id=?", v + (",".join(filter(None, [old] + imgs)), pid))
    else: db.execute("INSERT INTO products(name,category,cost_cny,weight_kg,stock,description,status,images) VALUES(?,?,?,?,?,?,?,?)", v + (",".join(imgs),))
    db.commit(); flash("Đã lưu sản phẩm"); return redirect(url_for("admin.products"))
@bp.post("/products/<int:pid>/toggle")
@admin_only
def product_toggle(pid): get_db().execute("UPDATE products SET active=1-active WHERE id=?", (pid,)); get_db().commit(); return redirect(url_for("admin.products"))
@bp.route("/orders")
@admin_only
def orders():
    os_ = [{"o": o, "items": json.loads(o["items"])} for o in get_db().execute("SELECT * FROM orders ORDER BY created DESC")]
    return render_template("admin/orders.html", os=os_, statuses=STATUSES)
@bp.post("/orders/<oid>/update")
@admin_only
def order_update(oid):
    f, db = request.form, get_db(); st = f.get("status")
    kg = f.get("actual_kg", type=float)
    if st in STATUSES:
        old = db.execute("SELECT status FROM orders WHERE id=?", (oid,)).fetchone()
        if old and old["status"] != st: log(oid, "Cập nhật trạng thái: " + st)
        db.execute("UPDATE orders SET status=?, tracking=?, actual_kg=? WHERE id=?", (st, f.get("tracking", "").strip(), kg, oid)); db.commit()
    flash("Đã cập nhật " + oid); return redirect(url_for("admin.orders"))
@bp.post("/orders/<oid>/spx")
@admin_only
def order_spx(oid):
    o = get_db().execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    try:
        spx.create_shipment(o, json.loads(o["items"]))
    except spx.NotConnected as e: flash(str(e))
    except NotImplementedError as e: flash(str(e))
    return redirect(url_for("admin.orders"))
@bp.route("/settings", methods=["GET", "POST"])
@admin_only
def settings():
    if request.method == "POST":
        for k in ("cny_rate", "bank_bin", "bank_acc", "bank_name", "bank_branch"): set_setting(k, request.form.get(k, "").strip())
        flash("Đã lưu cài đặt")
    return render_template("admin/settings.html", s=setting)
@bp.route("/connect/<kind>")
@admin_only
def connect(kind):
    return render_template("admin/connect.html", kind=kind, ok=sepay.connected() if kind == "payment" else spx.connected())
