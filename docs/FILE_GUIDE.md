# 🗺️ BẢNG DẪN: muốn sửa gì → mở file nào
**Web khách** = thư mục `shop/` (routes.py + templates/). **Trang admin** = thư mục `admin_panel/` (routes.py + templates/admin/). Hai bên không dùng chung giao diện; dùng chung `database/`, `services/`, `integrations/`, `config.py`, `static/css/style.css`.
| Muốn sửa | File | Ghi chú |
|---|---|---|
| Màu, font, bo tròn, bong bóng | [static/css/style.css](../static/css/style.css) | đổi màu ở khối `:root` |
| Khung chung web khách (menu, footer) | [templates/base.html](../shop/templates/base.html) | |
| Trang chủ + danh mục + chọn số lượng | [templates/customer/shop.html](../shop/templates/customer/shop.html) | logic: [routes/customer_routes.py](../shop/routes.py) |
| Nội dung thông báo & rule mua hàng | [rules_data.py](../rules_data.py) | 2 dòng đầu = NOTICES |
| Giỏ hàng / xác nhận / thanh toán / tra cứu | `shop/templates/customer/*.html` | |
| **Công thức giá, tiền cân** | [services/pricing_service.py](../services/pricing_service.py) | phí 4.000đ & 33.000đ/kg ở [config.py](../config.py) |
| Tỉ giá CNY, tài khoản ngân hàng | admin → Cài đặt (lưu DB) | mặc định ở [config.py](../config.py) |
| Tạo đơn, danh sách trạng thái | [services/order_service.py](../services/order_service.py) | |
| Xác nhận tiền vào (webhook) | [services/payment_service.py](../services/payment_service.py), [integrations/bank/sepay.py](../integrations/bank/sepay.py) | |
| Thêm cổng/phương thức thanh toán | thêm file trong `integrations/bank/` + route ở [routes/payment_routes.py](../routes/payment_routes.py) | |
| QR VietQR | [integrations/bank/vietqr.py](../integrations/bank/vietqr.py) | |
| **Đổi/ thêm đơn vị vận chuyển** | [integrations/shipping/spx.py](../integrations/shipping/spx.py) | copy file làm đơn vị mới |
| Dashboard KPI, lợi nhuận, báo cáo cân | [routes/admin_routes.py](../admin_panel/routes.py) hàm `dashboard`, [templates/admin/dashboard.html](../admin_panel/templates/admin/dashboard.html) | |
| Thêm danh mục | không cần: nhập "Phân loại" khi thêm sản phẩm → tự thành nút danh mục | |
| Link Facebook/IG/Threads/Zalo, thêm TikTok | [config.py](../config.py) `SOCIAL` | |
| Cấu trúc bảng dữ liệu | [database/db.py](../database/db.py) | xem [DATABASE.md](DATABASE.md) |
| Sao lưu | [backup.py](../backup.py) | |
| Khung & menu trang admin | [admin_panel/templates/admin/base.html](../admin_panel/templates/admin/base.html), [_nav.html](../admin_panel/templates/admin/_nav.html) | |
| Webhook ngân hàng | [routes/payment_routes.py](../routes/payment_routes.py) | |
