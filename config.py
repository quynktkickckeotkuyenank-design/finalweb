"""CẤU HÌNH – bí mật lấy từ biến môi trường (KHÔNG ghi trực tiếp vào code / GitHub)."""
import os
BASE = os.path.dirname(os.path.abspath(__file__))
SECRET_KEY = os.environ.get("SECRET_KEY", "")          # bắt buộc đặt trên PythonAnywhere
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")  # trống = khóa đăng nhập admin
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE, "database", "noopishop.db"))
SEPAY_API_KEY = os.environ.get("SEPAY_API_KEY", "")    # chưa có = "Chưa kết nối"
SPX_APP_ID = os.environ.get("SPX_APP_ID", "")
SPX_SECRET = os.environ.get("SPX_SECRET", "")
# Giá trị mặc định (admin sửa được trong /admin/settings, lưu vào DB)
DEFAULTS = {"cny_rate": "4000", "bank_bin": "BIDV", "bank_acc": "8800067380",
            "bank_name": "LE NGOC QUYNH ANH", "bank_branch": "BIDV - PGD Văn Thánh"}
BASE_FEE = 4000      # phí cân mặc định / sản phẩm
KG_FEE = 33000       # đ / kg
SOCIAL = {"Facebook": "https://www.facebook.com/share/1LLTvYyDj4/?mibextid=wwXIfr",
          "Instagram": "https://www.instagram.com/winenieeeee_?knvt=MXRsZ204dms5Z3RoZw%3D%3D&utm_source=qr",
          "Threads": "https://www.threads.com/@winenieeeee_?igshid=NTc4MTIwNjQ2YQ==",
          "Zalo": "https://zalo.me/0359934079"}  # thêm TikTok: thêm 1 dòng ở đây
