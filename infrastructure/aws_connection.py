"""Verify Mumbai access without using a root profile or printing account identifiers."""
import argparse
import configparser
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from infrastructure.toolkit import REGION, check_profile, require

PROFILE = "railsaathi"
DEVELOPER = "RailSaathi-Developer"
GLOBAL_REGION = "us-east-1"  # Free Tier API and IAM global CloudTrail event history
IDENTITY = re.compile(r"arn:aws:(?:iam|sts)::(\d{12}):(?:user/|assumed-role/|role/)[^\s]+")


class ReadDenied(ValueError):
    """A fixed diagnostic, never an upstream message or identity."""


def cli(env, *args, timeout=28, region=REGION):
    exe = shutil.which("aws.exe" if os.name == "nt" else "aws")
    if not exe and os.name == "nt":
        exe = Path(os.environ["LOCALAPPDATA"]) / "Programs/Amazon/AWSCLIV2/aws.exe"
    require(exe and Path(exe).is_file(), "Install AWS CLI v2 or run Setup-AWS.ps1 first.")
    result = subprocess.run([str(exe), *args, "--profile", PROFILE, "--region", region,
                             "--no-cli-pager", "--no-cli-auto-prompt"],
                            env=env, capture_output=True, text=True, errors="replace", timeout=timeout)
    if result.returncode:
        if "AccessDenied" in result.stderr or "not authorized" in result.stderr.lower():
            raise ReadDenied("Access denied. No permissions were changed.")
        if "expired" in result.stderr.lower():
            raise ValueError("Your temporary session expired. Run the connection launcher again.")
        raise ValueError("AWS did not complete " + args[0] + ". Check the browser and internet connection.")
    return result.stdout.strip()


def profile(home):
    config = configparser.RawConfigParser()
    config.read(home / ".aws/config", encoding="utf-8-sig")
    stored = config.get("profile " + PROFILE, "login_session", fallback="")
    if not stored.endswith(":root"):
        check_profile(PROFILE, home)
    else:
        # A root reference can be replaced after sign-in but never used for API calls.
        require(re.fullmatch(r"arn:aws:iam::\d{12}:root", stored), "Unexpected login reference.")
        creds = configparser.RawConfigParser()
        creds.read(home / ".aws/credentials", encoding="utf-8-sig")
        require(not creds.has_section(PROFILE) and
                set(config["profile " + PROFILE]) <= {"region", "output", "login_session", "cli_pager"},
                "Remove other credential sources from the dedicated profile first.")
    require(config.get("profile " + PROFILE, "region", fallback=REGION) == REGION,
            "The railsaathi profile must use ap-south-1.")
    return stored


def check_identity(env, reference, previous):
    require(IDENTITY.fullmatch(reference), "A non-root IAM browser login is required. No signed call was made.")
    if previous:
        require(reference.split(":")[4] == previous.split(":")[4], "AWS account changed. Profile left untouched.")
    actual = cli(env, "sts", "get-caller-identity", "--query", "Arn", "--output", "text")
    require(IDENTITY.fullmatch(actual) and reference.split(":")[4] == actual.split(":")[4]
            and (":user/" not in reference or reference == actual), "Unexpected identity. Profile left untouched.")


def read(env, label, service, action, query, *options, region=REGION):
    """A failed check must never look like a balance or count of zero."""
    try:
        raw = cli(env, service, action, *options, "--query", query, "--output", "json", region=region)
        value = json.loads(raw)
        if value is None:
            raise ValueError
        return value
    except ReadDenied:
        print(label, "read denied. No grants requested.")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        print(label, "unavailable. Check the current session and network.")
    return None


def amount(value):
    return type(value) in (float, int) and 0 <= value <= 1e18 and math.isfinite(value)


def template_reserved_concurrency(template=None):
    """Return dedicated Lambda concurrency requested by the deployment template."""
    path = Path(template) if template is not None else Path(__file__).resolve().parent / "template.yaml"
    text = path.read_text(encoding="utf-8-sig")
    values = re.findall(r"(?m)^\s*ReservedConcurrentExecutions:\s*(\d+)\s*$", text)
    return sum(int(value) for value in values)


def account_plan(env):
    result = read(env, "Free Tier", "freetier", "get-account-plan-state",
                  "{plan:accountPlanType,state:accountPlanStatus,credit:accountPlanRemainingCredits}",
                  region=GLOBAL_REGION)
    if result is None:
        return
    if (not isinstance(result, dict) or result.get("plan") not in ("FREE", "PAID")
            or result.get("state") not in ("NOT_STARTED", "ACTIVE", "EXPIRED")):
        print("Free Tier status unverified.")
        return
    print("Account plan", result["plan"], result["state"])
    if result["state"] != "ACTIVE" or result["plan"] != "FREE":
        print("Hold deployment. Confirm the plan with AWS Support.")
    credit = result.get("credit")
    if isinstance(credit, dict) and credit.get("unit") == "USD" and amount(credit.get("amount")):
        print(f"Remaining account credits USD {credit['amount']:.2f}")
    else:
        print("Remaining account credits unverified.")


def password_events(env):
    """Read only the developer's recent IAM password change history. No event payloads in output."""
    events = read(env, "CloudTrail password history", "cloudtrail", "lookup-events",
                  f"Events[?Username=='{DEVELOPER}'].CloudTrailEvent",
                  "--lookup-attributes", "AttributeKey=EventName,AttributeValue=ChangePassword",
                  "--max-items", "50", region=GLOBAL_REGION)
    if events is None:
        return
    for raw in events if isinstance(events, list) else []:
        try:
            event = json.loads(raw)
        except (TypeError, ValueError):
            continue
        if not isinstance(event, dict) or event.get("eventSource") != "iam.amazonaws.com" or (
                event.get("eventName") != "ChangePassword"):
            continue
        who = event.get("userIdentity")
        if not isinstance(who, dict) or who.get("userName") != DEVELOPER:
            continue
        code = event.get("errorCode")
        if code in ("PasswordPolicyViolation", "PasswordPolicyViolationException"):
            print("Latest developer ChangePassword failed the account password policy.")
        elif code in ("AccessDenied", "AccessDeniedException"):
            detail = str(event.get("errorMessage", "")).lower()
            cause = "permission source unconfirmed"
            if "explicit deny" in detail:
                cause = "explicit deny"
            elif "no identity-based policy allows" in detail:
                cause = "no identity-based allow"
            print("Latest developer iam:ChangePassword denied,", cause)
        elif "errorCode" not in event and "errorMessage" not in event:
            print("Latest recorded developer ChangePassword has no error. Verify browser login separately.")
        else:
            print("Latest developer ChangePassword failed. Cause unconfirmed.")
        return
    print("No matching password event in this history window. Cause unconfirmed.")


def inventory(env):
    account_plan(env)
    limits = read(env, "Lambda", "lambda", "get-account-settings",
                  "AccountLimit.[ConcurrentExecutions,UnreservedConcurrentExecutions]")
    try:
        required = template_reserved_concurrency()
    except (OSError, UnicodeDecodeError):
        print("Deployment template concurrency unverified.")
        required = None
    if isinstance(limits, list) and len(limits) == 2 and all(type(n) is int and n >= 0 for n in limits):
        total, free = limits
        print("Lambda regional concurrency limit", total, "unreserved", free)
        if free < 1:
            print("Hold first deployment. No shared Lambda concurrency available.")
        else:
            print("Shared Lambda concurrency available:", free,
                  "(account-shared pool, not dedicated capacity)")
            if required is not None:
                print("Deployment template dedicated Lambda concurrency:", required)
                if required:
                    if free < required:
                        print("Hold first deployment. Shared concurrency is below the template requirement.")
                    else:
                        print("Template reserved concurrency is within the available shared pool.")
                else:
                    print("Template uses shared Lambda concurrency; no reserved executions.")
    elif limits is not None:
        print("Lambda unreserved concurrency unverified.")
    for label, service, action, query, options in [
            ("Bedrock foundation models", "bedrock", "list-foundation-models",
             "length(modelSummaries)", ()),
            ("Bedrock profiles", "bedrock", "list-inference-profiles",
             "length(inferenceProfileSummaries)", ()),
            ("DynamoDB tables (first page)", "dynamodb", "list-tables",
             "length(TableNames)", ("--no-paginate",)),
            ("API Gateway REST APIs (first page)", "apigateway", "get-rest-apis",
             "length(items)", ("--no-paginate",))]:
        value = read(env, label, service, action, query, *options)
        if value is not None:
            print(label, value if type(value) is int and value >= 0 else "unverified")
    for service in ("lambda", "dynamodb", "apigateway", "bedrock"):
        label = service + " applied quotas"
        rows = read(env, label, "service-quotas", "list-service-quotas",
                    "Quotas[].[QuotaCode,Value]", "--service-code", service)
        if rows is None:
            continue
        checked = {r[0]: r[1] for r in (rows if isinstance(rows, list) else [])
                   if isinstance(r, list) and len(r) == 2 and isinstance(r[0], str)
                   and re.fullmatch(r"L-[A-Z0-9]{8,32}", r[0]) and amount(r[1])}
        print(label, len(checked) if checked else "no verified values")
        for code in sorted(checked)[:10]:
            print(" ", code, checked[code])
    print("Read-only checks finished. No invocation, deployment or permission changes.")


def connect(login=False, diagnose=False):
    home = Path.home()
    require(not any(value for k, value in os.environ.items()
                    if k.startswith(("AWS_ENDPOINT_URL", "AWS_CONTAINER_")) or k in {
                        "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "AWS_SECURITY_TOKEN",
                        "AWS_WEB_IDENTITY_TOKEN_FILE", "AWS_ROLE_ARN", "AWS_SHARED_CREDENTIALS_FILE",
                        "AWS_CONFIG_FILE", "AWS_LOGIN_CACHE_DIRECTORY", "AWS_CA_BUNDLE"}),
            "Remove AWS credential and endpoint overrides before connecting.")
    env = dict(os.environ, AWS_EC2_METADATA_DISABLED="true", AWS_MAX_ATTEMPTS="1",
               AWS_IGNORE_CONFIGURED_ENDPOINT_URLS="true", AWS_REGION=REGION, AWS_DEFAULT_REGION=REGION)
    previous = profile(home)
    if login:
        prompt = ("Select an existing non-root audit identity for this account." if diagnose else
                  "Select the RailSaathi developer IAM user in your browser.")
        print(prompt, "Never select Root. Enter credentials only on AWS. No deployment or IAM grants.", flush=True)
        # Isolate the sign-in from any previous login_session. AWS CLI owns the temporary token cache.
        with tempfile.TemporaryDirectory(prefix="railsaathi-login-") as directory:
            path = Path(directory) / "config"
            path.write_text(f"[profile {PROFILE}]\nregion = {REGION}\n", encoding="utf8")
            isolated = dict(env, AWS_CONFIG_FILE=str(path),
                            AWS_SHARED_CREDENTIALS_FILE=str(Path(directory) / "empty"))
            cli(isolated, "login", timeout=300)
            config = configparser.RawConfigParser()
            config.read(path, encoding="utf-8-sig")
            reference = config.get("profile " + PROFILE, "login_session", fallback="")
            check_identity(isolated, reference, previous)
            if diagnose:
                print("Verified non-root audit session. The project profile will not be changed.")
                account_plan(isolated)
                password_events(isolated)
                return
            require(profile(home) == previous, "The profile changed during sign-in. Please retry.")
            cli(env, "configure", "set", "region", REGION)
            cli(env, "configure", "set", "login_session", reference)
            require(profile(home) == reference, "Profile change could not be verified.")
    check_identity(env, profile(home), previous)
    print("Verified non-root AWS session in ap-south-1.")
    if diagnose:
        account_plan(env)
        password_events(env)
    else:
        inventory(env)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--login", action="store_true")
    parser.add_argument("--diagnose", action="store_true", help="Check activation and recent developer password events only")
    try:
        args = parser.parse_args()
        connect(args.login, args.diagnose)
    except subprocess.TimeoutExpired:
        print("Sign-in or identity verification timed out. Finish the developer password reset first.")
        raise SystemExit(1)
    except (ValueError, configparser.Error, OSError, subprocess.TimeoutExpired) as exc:
        print(str(exc) if type(exc) is ValueError else "AWS check stopped. Verify your network and profile access.")
        raise SystemExit(1)
