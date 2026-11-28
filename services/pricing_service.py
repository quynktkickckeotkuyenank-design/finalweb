"""⭐ CÔNG THỨC GIÁ – muốn đổi công thức/phí cân chỉ sửa file này (và config.py)."""
import math
from decimal import Decimal
import config
def weight_fee(kg):
    """Tiền cân = làm tròn LÊN 1.000đ của (kg × 33.000). 0kg → 0đ."""
    kg = Decimal(str(kg or 0))
    if kg <= 0: return 0
    return int(math.ceil(kg * config.KG_FEE / 1000) * 1000)
def price_parts(cny, rate, kg):
    """Giá bán = ¥ × tỉ giá + 4.000đ + tiền cân. Tính MỚI mỗi lần từ dữ liệu gốc → không bị cộng phí 2 lần."""
    base = int(round(float(cny) * int(rate)))
    wf = weight_fee(kg)
    return {"base": base, "fixed": config.BASE_FEE, "weight_fee": wf, "price": base + config.BASE_FEE + wf}
