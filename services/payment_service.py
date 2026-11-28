"""GHI NHẬN GIAO DỊCH TỪ NGÂN HÀNG (chỉ webhook mới được đánh dấu đã thanh toán)."""
import re
from database.db import get_db
from services.order_service import log
def apply_transaction(txn_id, content, amount):
    db = get_db()
    m = re.search(r"NP[0-9A-F]{6}", (content or "").upper())
    if not m: return "no_order"
    oid = m.group(0)
    if db.execute("SELECT 1 FROM payments WHERE txn_id=?", (str(txn_id),)).fetchone(): return "duplicate"  # chống xử lý lặp
    o = db.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    if not o: return "no_order"
    db.execute("INSERT INTO payments(txn_id,order_id,amount) VALUES(?,?,?)", (str(txn_id), oid, int(amount)))
    paid = db.execute("SELECT SUM(amount) s FROM payments WHERE order_id=?", (oid,)).fetchone()["s"]
    if paid >= o["total"]:
        db.execute("UPDATE orders SET pay_status='paid' WHERE id=?", (oid,)); log(oid, f"Đã nhận thanh toán {paid}đ")
    db.commit(); return "ok"
