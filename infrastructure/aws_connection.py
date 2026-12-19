"""Verify Mumbai access without using a root profile or printing account identifiers."""
import argparse
import configparser
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from infrastructure.toolkit import REGION, check_profile, require

PROFILE = "railsaathi"
IDENTITY = re.compile(r"arn:aws:(?:iam|sts)::(\d{12}):(?:user/|assumed-role/|role/)[^\s]+")


def cli(env, *args, timeout=28):
    exe = shutil.which("aws.exe" if os.name == "nt" else "aws")
    if not exe and os.name == "nt":
        exe = Path(os.environ["LOCALAPPDATA"]) / "Programs/Amazon/AWSCLIV2/aws.exe"
    require(exe and Path(exe).is_file(), "Install AWS CLI v2 or run Setup-AWS.ps1 first.")
    result = subprocess.run([str(exe), *args, "--profile", PROFILE, "--region", REGION,
                             "--no-cli-pager", "--no-cli-auto-prompt"],
                            env=env, capture_output=True, text=True, errors="replace", timeout=timeout)
    if result.returncode:
        if "AccessDenied" in result.stderr:
            raise ValueError("Access denied. No permissions were changed.")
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


def connect(login=False):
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
        print("Select the RailSaathi developer IAM user in your browser. Never select Root. "
              "Enter credentials only on AWS. No deployment or IAM grants.", flush=True)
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
            require(profile(home) == previous, "The profile changed during sign-in. Please retry.")
            cli(env, "configure", "set", "region", REGION)
            cli(env, "configure", "set", "login_session", reference)
            require(profile(home) == reference, "Profile change could not be verified.")
    check_identity(env, profile(home), previous)
    print("Verified non-root AWS session in ap-south-1.")
    for service, operation, field in [("bedrock", "list-foundation-models", "modelSummaries"),
                                      ("bedrock", "list-inference-profiles", "inferenceProfileSummaries"),
                                      ("service-quotas", "list-services", "Services")]:
        try:
            count = cli(env, service, operation, "--query", f"length({field})", "--output", "json")
            print(operation, count if count.isdigit() else "response not verified")
        except (OSError, ValueError, subprocess.TimeoutExpired):
            print(operation, "unavailable. No permissions changed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--login", action="store_true")
    try:
        connect(parser.parse_args().login)
    except (ValueError, configparser.Error, OSError, subprocess.TimeoutExpired) as exc:
        print(str(exc) if type(exc) is ValueError else "AWS check stopped. Verify your network and profile access.")
        raise SystemExit(1)
