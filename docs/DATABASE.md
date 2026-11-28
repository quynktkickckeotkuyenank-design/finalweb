# Database (SQLite: database/noopishop.db – không đưa lên GitHub)
products(giá nhập ¥, cân kg, tồn, trạng thái, ảnh) • orders(items JSON, total, pay_status, status, tracking, actual_kg, token chống trùng) • order_events(lịch sử) • payments(txn_id UNIQUE chống xử lý lặp) • settings(tỉ giá, ngân hàng).
Giá bán KHÔNG lưu ở products, luôn tính từ giá nhập + tỉ giá + cân. Giá chốt lưu trong orders.items lúc đặt.
