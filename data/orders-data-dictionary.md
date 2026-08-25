# Orders Data Dictionary

Customer-facing fields are deliberately separated from internal operational fields by `orders.py`. The support agent must never expose email, address, risk score, warehouse notes, or internal tags.

`status` is authoritative. ETA/carrier/tracking fields may be stale for cancelled or returned orders and are therefore filtered by the lookup tool.
