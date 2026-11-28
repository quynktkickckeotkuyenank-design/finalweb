"""Sao lưu DB: python backup.py  (đặt lịch hằng ngày ở tab Tasks của PythonAnywhere). Giữ 14 bản gần nhất."""
import os, shutil, glob, datetime, config
d = os.path.join(config.BASE, "database", "backups"); os.makedirs(d, exist_ok=True)
if os.path.exists(config.DB_PATH):
    shutil.copy2(config.DB_PATH, os.path.join(d, "noopishop_%s.db" % datetime.datetime.now().strftime("%Y%m%d_%H%M")))
for f in sorted(glob.glob(os.path.join(d, "*.db")))[:-14]: os.remove(f)
