"""Rehearse the fictional transfer with the staged handler or local SAM containers."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ("Normal", 0, "Standard", 0, "Comfortable", 135, 180),
    ("Delay", 150, "Standard", 0, "High risk", -15, 30),
    ("Wheelchair", 150, "Wheelchair", 0, "High risk", -35, 10),
    ("Outage", 150, "Wheelchair", 35, "Uncertain", -35, None),
    ("Restored", 150, "Wheelchair", 0, "High risk", -35, 10),
]


def invoke(event, use_sam):
    if not use_sam:
        from backend.handlers.api import handler
        return handler(event)
    with TemporaryDirectory() as folder:
        fixture = Path(folder) / "transfer.json"
        fixture.write_text(json.dumps(event), encoding="utf8")
        run = subprocess.run(
            [shutil.which("sam") or "sam", "local", "invoke", "Application",
             "--event", str(fixture), "--template", ".aws-sam/build/template.yaml",
             "--region", "ap-south-1"],
            cwd=ROOT, check=True, stdout=subprocess.PIPE, text=True, timeout=180)
        return json.loads(run.stdout)


def rehearse(use_sam, sequence):
    if not use_sam:
        sys.path.insert(0, str(ROOT / "infrastructure/package"))
    event = json.loads((ROOT / "infrastructure/event.json").read_text(encoding="utf8"))
    trip = json.loads(event["body"])
    for label, delay, pace, age, expected, margin, option in (CASES if sequence else CASES[1:2]):
        event["body"] = json.dumps(dict(trip, delay=delay, pace=pace, age=age))
        result = invoke(event, use_sam)
        assert result["statusCode"] == 200, result
        risk = json.loads(result["body"])
        assert risk["margin"] == margin and risk["risk"] == expected, risk
        if option is None:
            assert not risk["options"] and risk["catches"] is None
            detail = "estimates withheld"
        else:
            assert risk["options"][0]["margin"] == option, risk
            detail = f"margin {margin:+} min | first alternative {option:+} min"
        print(f"{label:11} | {risk['risk']:11} | {detail}", flush=True)

    if sequence:
        event["path"] = "/api/connections"
        event["body"] = json.dumps(dict(catalog="tag", boardDate="2026-12-19", source="BBS", dest="PNBE"))
        result = invoke(event, use_sam)
        assert result["statusCode"] == 200, result
        row = json.loads(result["body"])["connections"][0]
        assert (row["first"], row["via"], row["second"], row["available"]) == ("12074","HWH","12023",85)
        print("Timetable   | 12074 to 12023 at HWH | 85 min scheduled", flush=True)
        plan = {k:row[k] for k in ("source","via","dest","first","second","arrival","departure","boardDate","catalog")}
        event["path"] = "/api/risk/calculate"
        event["body"] = json.dumps(dict(trip, **plan, mode="Timetable", age=None, delay=0, onward=0))
        result = invoke(event, use_sam)
        assert result["statusCode"] == 200, result
        risk = json.loads(result["body"])
        assert risk["catches"] is None and risk["margin"] == 55
        assert risk["options"][0]["name"].startswith("13005")
        print("Scheduled   | +55 min | first later train 13005", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sam", action="store_true", help="Run SAM local invoke in Docker")
    parser.add_argument("--sequence", action="store_true", help="Run demo and published timetable events")
    args = parser.parse_args()
    rehearse(args.sam, args.sequence)
