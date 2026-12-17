"""Explicit network smoke test. Never substitute fixtures or require a paid key."""
from backend.providers.feeds import weather

first = weather("HWH")
assert first["status"] == "fresh", first["status"]
second = weather("HWH")
assert second["status"] == "cached" and first["observed"] == second["observed"]
print("Open-Meteo model time",first["observed"],"IST. Second call served from cache.")
