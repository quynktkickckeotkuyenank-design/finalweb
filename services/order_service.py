"""TẠO ĐƠN, TRẠNG THÁI, LỊCH SỬ."""
import json, secrets
from database.db import get_db, setting
from services.pricing_service import price_parts
STATUSES = ["Chờ xác nhận", "Đã xác nhận", "Chờ lấy hàng", "Đã lấy hàng", "Đang vận chuyển", "Đang giao",
            "Giao thành công", "Giao thất bại", "Đã hoàn hàng", "Đã hủy"]
def log(order_id, text):
    get_db().execute("INSERT INTO order_events(order_id,text) VALUES(?,?)", (order_id, text))
def create_order(cart, form, token):
    db = get_db()
    old = db.execute("SELECT id FROM orders WHERE token=?", (token,)).fetchone()
    if old: return old["id"]                      # bấm nhiều lần → không tạo đơn trùng
    rate, items, total = setting("cny_rate"), [], 0
    for pid, qty in cart.items():
        p = db.execute("SELECT * FROM products WHERE id=? AND active=1", (pid,)).fetchone()
        if not p or qty < 1: continue
        if p["status"] == "instock" and p["stock"] < qty: raise ValueError(f"{p['name']} chỉ còn {p['stock']} cái")
        pp = price_parts(p["cost_cny"], rate, p["weight_kg"])
        items.append({"id": p["id"], "name": p["name"], "qty": qty, "price": pp["price"], "cost": pp["base"],
                      "weight_fee": pp["weight_fee"], "kg": p["weight_kg"]})
        total += pp["price"] * qty
        if p["status"] == "instock": db.execute("UPDATE products SET stock=stock-? WHERE id=?", (qty, pid))
    if not items: raise ValueError("Giỏ hàng trống")
    oid = "NP" + secrets.token_hex(3).upper()
    db.execute("INSERT INTO orders(id,token,name,phone,address,ship_address,note,items,total) VALUES(?,?,?,?,?,?,?,?,?)",
               (oid, token, form["name"], form["phone"], form["address"], form.get("ship_address", ""), form.get("note", ""), json.dumps(items, ensure_ascii=False), total))
    log(oid, "Khách đặt đơn – Chờ xác nhận"); db.commit()
    return oid
