# Deploy
**Máy bạn → GitHub** (repo finalweb):
```
git init
git add .
git commit -m "noopishop flask"
git branch -M main
git remote add origin https://github.com/quynktkickckeotkuyenank-design/finalweb.git
git push -u origin main
```
**PythonAnywhere:** Bash console: `git clone https://github.com/quynktkickckeotkuyenank-design/finalweb.git` (hoặc `git pull` khi cập nhật) → `pip install --user -r requirements.txt`.
Tab Web: Source code = `/home/TÊN/finalweb`. Mở file WSGI (link trong tab Web), xoá hết, dán:
```
import sys, os
sys.path.insert(0, '/home/TÊN/finalweb')
os.environ['SECRET_KEY'] = 'chuoi-ngau-nhien-dai'
os.environ['ADMIN_PASSWORD'] = 'mat-khau-admin'
# sau này: os.environ['SEPAY_API_KEY'] = '...'
from app import app as application
```
(File WSGI nằm ngoài GitHub nên key không bị lộ. Bấm Reload sau mỗi lần sửa.)
Static files: URL `/static/` → `/home/TÊN/finalweb/static`.
Dữ liệu (DB, ảnh upload) đã .gitignore nên `git pull` không ghi đè/mất. Đặt Task hằng ngày: `python /home/TÊN/finalweb/backup.py`.
**Nếu bạn đã có website Flask cũ:** KHÔNG chạy `git push --force`; backup rồi gửi code cũ để ghép.
