"""SEPAY WEBHOOK. Chưa có SEPAY_API_KEY → 'Chưa kết nối'. SePay xác thực bằng header 'Authorization: Apikey <key>'."""
import hmac
import config
def connected(): return bool(config.SEPAY_API_KEY)
def authorized(headers):
    if not connected(): return False
    return hmac.compare_digest(headers.get("Authorization", ""), "Apikey " + config.SEPAY_API_KEY)
