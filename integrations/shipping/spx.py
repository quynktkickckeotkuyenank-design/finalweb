"""SPX SHIPPING – module chờ tích hợp. KHÔNG giả mã vận đơn. Khi có API: viết create_shipment() ở đây."""
import config
class NotConnected(Exception): pass
def connected(): return bool(config.SPX_APP_ID and config.SPX_SECRET)
def build_payload(o, items):
    return {"receiver_name": o["name"], "phone": o["phone"], "address": o["ship_address"] or o["address"],
            "items": [{"name": i["name"], "qty": i["qty"]} for i in items], "weight_kg": o["actual_kg"],
            "cod": 0, "note": o["note"]}
def create_shipment(o, items):
    if not connected(): raise NotConnected("Chưa kết nối SPX – hãy nhập mã vận đơn thủ công.")
    raise NotImplementedError("Điền gọi API SPX tại đây theo tài liệu SPX (docs/SPX_SETUP.md).")
