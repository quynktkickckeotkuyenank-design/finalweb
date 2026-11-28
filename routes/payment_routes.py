"""WEBHOOK NGÂN HÀNG (SePay). Xác thực API key + chống xử lý lặp."""
from flask import Blueprint, request, jsonify
from integrations.bank import sepay
from services.payment_service import apply_transaction
bp = Blueprint("payment", __name__)
@bp.post("/webhook/sepay")
def sepay_hook():
    if not sepay.authorized(request.headers): return jsonify(success=False), 401
    d = request.get_json(silent=True) or {}
    if d.get("transferType") != "in": return jsonify(success=True)
    r = apply_transaction(d.get("id"), d.get("content") or d.get("description"), d.get("transferAmount", 0))
    return jsonify(success=True, result=r)
