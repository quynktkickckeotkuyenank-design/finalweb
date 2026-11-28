"""Chạy: python -m pytest tests  (hoặc python tests/test_flow.py)"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.update(DB_PATH=os.path.join(tempfile.mkdtemp(), "t.db"), SECRET_KEY="x", ADMIN_PASSWORD="pw", SEPAY_API_KEY="k")
from services.pricing_service import weight_fee, price_parts
def test_weight():
    for kg, fee in [(0, 0), (0.5, 17000), (1, 33000), (1.2, 40000), (1.5, 50000), (2, 66000)]: assert weight_fee(kg) == fee
    assert price_parts(25, 4000, 0.5)["price"] == 100000 + 4000 + 17000
def test_flow():
    import re
    from app import app
    c = app.test_client()
    def tok(path="/"): return re.search(r'name="csrf" value="(\w+)"', c.get(path).get_data(True)).group(1)
    t = tok("/admin/login"); c.post("/admin/login", data={"pw": "pw", "csrf": t})
    t = tok("/admin/products"); c.post("/admin/products/save", data={"name": "Bánh", "category": "Squishy", "cost_cny": "25", "weight_kg": "0.5", "stock": "3", "status": "instock", "csrf": t})
    c.get("/admin/logout"); t = tok("/")
    assert c.post("/cart/add", data={"pid": "1", "qty": "2", "csrf": t}, headers={"Referer": "/"}).headers["Location"] == "/"
    t = tok("/cart"); c.post("/checkout/review", data={"name": "A", "phone": "0359934079", "address": "HCM", "csrf": t})
    t = tok("/cart"); r1 = c.post("/checkout/place", data={"csrf": t}); r2 = c.post("/checkout/place", data={"csrf": t})
    oid = r1.headers["Location"].split("/")[-1]; assert "NP" in oid
    assert c.get(f"/pay/{oid}/status").json == {"paid": False}
    assert c.post("/webhook/sepay", json={}).status_code == 401
    h = {"Authorization": "Apikey k"}; body = {"id": 1, "transferType": "in", "content": f"CK {oid}", "transferAmount": 242000}
    assert c.post("/webhook/sepay", json=body, headers=h).json["result"] == "ok"
    assert c.post("/webhook/sepay", json=body, headers=h).json["result"] == "duplicate"
    assert c.get(f"/pay/{oid}/status").json == {"paid": True}
if __name__ == "__main__": test_weight(); test_flow(); print("ALL OK")
