# Quy trình
1. Khách chọn số lượng → "Thêm giỏ" (ở lại trang) → bấm Giỏ hàng khi muốn → nhập thông tin → xem lại → Đặt hàng (bấm nhiều lần vẫn 1 đơn).
2. Hệ thống tạo Order ID (NPxxxxxx) + QR đúng số tiền, nội dung CK = mã đơn.
3. Ngân hàng báo về `/webhook/sepay` → đơn thành "Đã thanh toán" → trang khách tự hiện dấu tích xanh. **Không có webhook = không bao giờ hiện thành công.**
4. Admin xem Đơn hàng → đổi trạng thái → nhập cân thực tế → "Xuất đơn SPX" (chưa kết nối thì nhập mã vận đơn tay).
5. Khách tra cứu bằng mã đơn/mã vận đơn + SĐT.
