"""TẠO QR VIETQR ĐỘNG (số tiền + nội dung = mã đơn)."""
from urllib.parse import quote
def qr_url(bin_, acc, name, amount, code):
    return f"https://img.vietqr.io/image/{bin_}-{acc}-compact2.png?amount={int(amount)}&addInfo={quote(code)}&accountName={quote(name)}"
