from __future__ import annotations
import json, re
from pathlib import Path

ORDER_RE = re.compile(r"\bORD[- ]?\d{4}\b", re.I)
SAFE_STATUSES = {"pending", "processing", "shipped", "delivered", "delayed", "exception", "cancelled", "returned"}

class OrderLookup:
    def __init__(self, path="data/orders.json"):
        p = Path(path)
        if not p.exists() and not p.is_absolute():
            p = Path(__file__).resolve().parent / path
        data=json.loads(p.read_text(encoding="utf-8"))
        self.orders={o["order_id"]:o for o in data["orders"]}

    @staticmethod
    def extract_id(text):
        m=ORDER_RE.search(text or "")
        return m.group(0).upper().replace(" ", "-") if m else None

    def lookup(self, order_id):
        if not order_id:
            return {"found": False, "reason": "missing_order_id"}
        oid=order_id.strip().upper().replace(" ", "-")
        if not re.fullmatch(r"ORD-\d{4}", oid):
            return {"found": False, "reason": "malformed_order_id"}
        o=self.orders.get(oid)
        if not o:
            return {"found": False, "reason": "not_found", "order_id": oid}
        result={
            "found": True,
            "order_id": oid,
            "status": o["status"],
            "customer_safe_message": o["customer_safe_message"],
            "items":[{"name":x["name"],"quantity":x["quantity"]} for x in o["items"]],
        }
        if o["status"] not in {"cancelled", "returned"}:
            if o.get("carrier"): result["carrier"]=o["carrier"]
            if o.get("tracking_number"): result["tracking_number"]=o["tracking_number"]
            if o.get("estimated_delivery"): result["estimated_delivery"]=o["estimated_delivery"]
        return result
