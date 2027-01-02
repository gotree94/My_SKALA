# generated_order_service.py (AI 코딩 보조 생성 산출물)
from __future__ import annotations

ALLOWED_TRANSITIONS = {
    "created": {"paid", "cancelled"},
    "paid": {"shipped", "cancelled"},
    "shipped": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}
DISCOUNT_RATES = {"silver": 0.05, "gold": 0.1, "platinum": 0.2}


def create_order(payload: dict) -> dict:
    items = payload.get("items") or []
    customer_id = payload.get("customer_id")
    if not customer_id:
        return {"status": "error", "reason": "missing_customer"}
    if not items:
        return {"status": "error", "reason": "empty_items"}
    total = 0
    for it in items:
        qty = int(it.get("qty", 0))
        price = float(it.get("price", 0))
        if qty <= 0 or price < 0:
            return {"status": "error", "reason": "invalid_item"}
        total += qty * price
    return {"status": "ok", "total": total, "item_count": len(items)}


def transition_status(payload: dict) -> dict:
    current = payload.get("current")
    nxt = payload.get("next")
    allowed = ALLOWED_TRANSITIONS.get(current)
    if allowed is None:
        return {"status": "error", "reason": "unknown_status"}
    if nxt not in allowed:
        return {"status": "error", "reason": "invalid_transition"}
    return {"status": "ok", "next": nxt}


def apply_discount(payload: dict) -> dict:
    amount = payload.get("amount")
    tier = payload.get("tier")
    if amount is None or float(amount) < 0:
        return {"status": "error", "reason": "invalid_amount"}
    if tier not in DISCOUNT_RATES:
        return {"status": "error", "reason": "unknown_tier"}
    rate = DISCOUNT_RATES[tier]
    discounted = float(amount) * (1 - rate)
    if rate > 0.3:
        rate = 0.3
        discounted = float(amount) * 0.7
    return {"status": "ok", "discounted": discounted, "rate": rate}
