"""TRANG KHÁCH: cửa hàng, giỏ hàng, đặt hàng, thanh toán, tra cứu."""
import json, re, secrets
from flask import Blueprint, render_template, request, session, redirect, flash, jsonify, abort, url_for
from database.db import get_db, setting
from services.pricing_service import price_parts
from services.order_service import create_order
from integrations.bank.vietqr import qr_url
import rules_data
bp = Blueprint("customer", __name__, template_folder="templates")
def _cart(): return session.setdefault("cart", {})
def _lines():
    db, rate, out = get_db(), setting("cny_rate"), []
    for pid, q in _cart().items():
        p = db.execute("SELECT * FROM products WHERE id=? AND active=1", (pid,)).fetchone()
        if p: out.append({"p": p, "qty": q, "unit": price_parts(p["cost_cny"], rate, p["weight_kg"])["price"]})
    return out
@bp.app_context_processor
def inject(): return {"cart_count": sum(_cart().values()), "rules": rules_data}
@bp.route("/")
def shop():
    db, cat, rate = get_db(), request.args.get("cat", ""), setting("cny_rate")
    cats = [r[0] for r in db.execute("SELECT DISTINCT category FROM products WHERE active=1 ORDER BY category")]
    q = "SELECT * FROM products WHERE active=1" + (" AND category=?" if cat else "")
    prods = [{"p": p, "price": price_parts(p["cost_cny"], rate, p["weight_kg"])["price"]} for p in db.execute(q, (cat,) if cat else ())]
    return render_template("customer/shop.html", prods=prods, cats=cats, cat=cat)
@bp.post("/cart/add")
def cart_add():
    pid, qty = request.form.get("pid", ""), max(1, min(99, request.form.get("qty", 1, type=int)))
    _cart()[pid] = _cart().get(pid, 0) + qty; session.modified = True
    flash("Đã thêm vào giỏ hàng 💗")
    return redirect(request.referrer or url_for("customer.shop"))      # ở lại trang, KHÔNG nhảy sang giỏ
@bp.route("/cart", methods=["GET", "POST"])
def cart():
    if request.method == "POST":
        for k, v in request.form.items():
            if k.startswith("q_"):
                n = int(v) if v.isdigit() else 0
                (_cart().__setitem__(k[2:], min(n, 99)) if n > 0 else _cart().pop(k[2:], None))
        session.modified = True; return redirect(url_for("customer.cart"))
    ls = _lines(); return render_template("customer/cart.html", lines=ls, total=sum(l["unit"] * l["qty"] for l in ls))
@bp.post("/checkout/review")
def review():
    f = {k: request.form.get(k, "").strip()[:300] for k in ("name", "phone", "address", "ship_address", "note")}
    if not f["name"] or not re.fullmatch(r"0\d{9}", f["phone"]) or not f["address"]:
        flash("Nhập đủ họ tên, SĐT 10 số, địa chỉ nha!"); return redirect(url_for("customer.cart"))
    session["form"] = f; session["token"] = session.get("token") or secrets.token_hex(8)
    ls = _lines(); return render_template("customer/review.html", f=f, lines=ls, total=sum(l["unit"] * l["qty"] for l in ls))
@bp.post("/checkout/place")
def place():
    if "form" not in session or not _cart(): return redirect(url_for("customer.shop"))
    try: oid = create_order({int(k): v for k, v in _cart().items()}, session["form"], session["token"])
    except ValueError as e: flash(str(e)); return redirect(url_for("customer.cart"))
    session["cart"] = {}; session.pop("token", None); session["mine"] = session.get("mine", []) + [oid]
    return redirect(url_for("customer.pay", oid=oid))
def _own(oid):
    o = get_db().execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    if not o or oid not in session.get("mine", []): abort(404)
    return o
@bp.route("/pay/<oid>")
def pay(oid):
    o = _own(oid); qr = qr_url(setting("bank_bin"), setting("bank_acc"), setting("bank_name"), o["total"], o["id"])
    return render_template("customer/pay.html", o=o, qr=qr, s=setting)
@bp.route("/pay/<oid>/status")
def pay_status(oid): return jsonify(paid=_own(oid)["pay_status"] == "paid")   # chỉ webhook ngân hàng mới đổi được
@bp.route("/track", methods=["GET", "POST"])
def track():
    o = ev = None; items = []
    if request.method == "POST":
        code, phone = request.form.get("code", "").strip().upper(), request.form.get("phone", "").strip()
        o = get_db().execute("SELECT * FROM orders WHERE (id=? OR (tracking!='' AND UPPER(tracking)=?)) AND phone=?", (code, code, phone)).fetchone()
        if o: items = json.loads(o["items"]); ev = get_db().execute("SELECT * FROM order_events WHERE order_id=? ORDER BY id", (o["id"],)).fetchall()
        else: flash("Không tìm thấy đơn (kiểm tra mã & SĐT nha)")
    return render_template("customer/track.html", o=o, items=items, ev=ev)
