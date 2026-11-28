"""KẾT NỐI DATABASE (SQLite) + TẠO BẢNG. Dùng CREATE IF NOT EXISTS nên deploy lại KHÔNG mất dữ liệu."""
import os, sqlite3
from flask import g
import config
SCHEMA = """
CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL,
 cost_cny REAL NOT NULL, weight_kg REAL NOT NULL, stock INTEGER NOT NULL DEFAULT 0, description TEXT DEFAULT '',
 status TEXT NOT NULL DEFAULT 'instock', images TEXT DEFAULT '', active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY, token TEXT UNIQUE, name TEXT, phone TEXT, address TEXT,
 ship_address TEXT, note TEXT, items TEXT, total INTEGER, pay_status TEXT DEFAULT 'pending',
 status TEXT DEFAULT 'Chờ xác nhận', tracking TEXT DEFAULT '', actual_kg REAL, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS order_events(id INTEGER PRIMARY KEY, order_id TEXT, text TEXT, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS payments(txn_id TEXT PRIMARY KEY, order_id TEXT, amount INTEGER, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
"""
def get_db():
    if "db" not in g:
        os.makedirs(os.path.dirname(config.DB_PATH), exist_ok=True)
        g.db = sqlite3.connect(config.DB_PATH); g.db.row_factory = sqlite3.Row
    return g.db
def init_app(app):
    app.teardown_appcontext(lambda e=None: (g.pop("db", None) or _Noop()).close())
    with app.app_context():
        get_db().executescript(SCHEMA); get_db().commit()
class _Noop:
    def close(self): pass
def setting(k):
    r = get_db().execute("SELECT value FROM settings WHERE key=?", (k,)).fetchone()
    return r["value"] if r else config.DEFAULTS.get(k, "")
def set_setting(k, v):
    db = get_db(); db.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, str(v))); db.commit()
