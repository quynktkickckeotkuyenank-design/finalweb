# Kết nối SPX
Cần tài khoản/API đối tác SPX (liên hệ SPX Express để xin quyền). Khi có: đặt `SPX_APP_ID`, `SPX_SECRET` ở biến môi trường, rồi viết `create_shipment()` trong `integrations/shipping/spx.py` theo tài liệu SPX (payload mẫu có sẵn ở `build_payload`). Trả về mã vận đơn → lưu vào cột `orders.tracking`. Trước đó: nhập mã tay ở trang Đơn hàng.
