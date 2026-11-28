# Kết nối SePay
1. Đăng ký sepay.vn, liên kết tài khoản BIDV 8800067380.
2. Tạo Webhook: URL `https://TÊN.pythonanywhere.com/webhook/sepay`, kiểu xác thực **API Key** (tự đặt 1 chuỗi bí mật).
3. Thêm dòng `os.environ['SEPAY_API_KEY'] = 'chuỗi đó'` vào file WSGI (xem DEPLOYMENT.md) → Reload.
4. Admin → Kết nối thanh toán sẽ báo "Đã kết nối". Chuyển thử số tiền nhỏ để test.
Lưu ý: kiểm tra lại định dạng payload & cách xác thực trong tài liệu SePay mới nhất (my.sepay.vn / docs).
