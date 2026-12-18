"""Small, reproducible local measurement. Excludes TCP, AWS and provider I/O."""
import json
import math
import statistics
from pathlib import Path
from time import perf_counter_ns
from backend.handlers.api import handler

event = json.loads(Path("infrastructure/event.json").read_text(encoding="utf8"))
for _ in range(5):
    handler(event)
times = []
for _ in range(100):
    start = perf_counter_ns()
    response = handler(event)
    times.append((perf_counter_ns() - start) / 1_000_000)
    assert response["statusCode"] == 200 and json.loads(response["body"])["margin"] == -15
p95 = sorted(times)[math.ceil(len(times) * 0.95) - 1]
print(f"100 warm simulation calls | median {statistics.median(times):.2f} ms | p95 {p95:.2f} ms")
