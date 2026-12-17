"""Execute a staged API Gateway event directly, or through SAM's local Docker runner."""
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "infrastructure/package"))
event = json.loads((root / "infrastructure/event.json").read_text(encoding="utf8"))
if "--sam" in sys.argv:
    run = subprocess.run(["sam","local","invoke","Application","--event","infrastructure/event.json",
                          "--template",".aws-sam/build/template.yaml","--region","ap-south-1"],
                         cwd=root, check=True, stdout=subprocess.PIPE, text=True)
    result = json.loads(run.stdout)
else:
    from backend.handlers.api import handler
    result = handler(event)
assert result["statusCode"] == 200, result
risk = json.loads(result["body"])
assert risk["margin"] == -15 and risk["risk"] == "High risk", risk
assert risk["options"][0]["margin"] == 30
print("Simulation event passed. Margin -15, first alternative +30.")
