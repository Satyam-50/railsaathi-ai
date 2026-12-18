"""Interactive, local Codex setup. No IAM writes, deployments or workload calls."""
import configparser
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.request import urlopen

try:
    import tomllib
except ImportError:  # Project also supports Python 3.10
    try:
        import tomli as tomllib
    except ImportError:
        from pip._vendor import tomli as tomllib

REGION = "ap-south-1"
CATALOG = "us-east-1"
ROOT = Path(__file__).resolve().parents[1]
RULES = "https://raw.githubusercontent.com/aws/agent-toolkit-for-aws/refs/heads/main/rules/"
BEGIN = "<!-- BEGIN AWS Agent Toolkit rules -->"
END = "<!-- END AWS Agent Toolkit rules -->"
PROFILE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,62}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_profile(name, home):
    require(PROFILE.fullmatch(name) and name.lower() not in ("default", "root"),
            "Use a dedicated named profile with letters, digits, underscores or hyphens.")
    conf = configparser.RawConfigParser()
    creds = configparser.RawConfigParser()
    conf.read(home / ".aws/config", encoding="utf-8-sig")
    creds.read(home / ".aws/credentials", encoding="utf-8-sig")
    require(not creds.has_section(name), "Choose a new profile without shared credentials.")
    current = dict(conf["profile " + name]) if conf.has_section("profile " + name) else {}
    require(set(current) <= {"region", "output", "login_session", "cli_pager"},
            "Existing credential source or settings detected. Choose a fresh profile.")
    require(current.get("region", REGION) == REGION, "This profile already uses another region.")
    require(not current.get("login_session", "").endswith(":root"), "Root sign-in is not allowed.")
    return current


READ_TOOLS = ["aws___search_documentation", "aws___read_documentation", "aws___retrieve_skill",
              "aws___list_regions", "aws___get_regional_availability"]


def merge_mcp(original, profile):
    """Edit only a newly generated [mcp_servers.aws-mcp] table. Verify TOML semantics."""
    require(PROFILE.fullmatch(profile), "Invalid profile.")
    parsed = tomllib.loads(original)
    target = parsed.get("mcp_servers", {}).get("aws-mcp")
    require(isinstance(target, dict) and target.get("command") and target.get("args"),
            "No generated Codex aws-mcp command. See docs/aws-deployment.md.")
    require("env" not in target, "A generated env block already exists. Merge it manually.")
    env = {"AWS_MCP_PROXY_PROFILES": profile, "AWS_REGION": REGION, "AWS_DEFAULT_REGION": REGION}
    # Restrict the new server to read-only tools. Never expand a more restrictive configuration.
    tools = target.get("enabled_tools", READ_TOOLS)
    require(isinstance(tools, list), "Review the generated tool selection manually.")
    allowed = [tool for tool in READ_TOOLS if tool in tools]
    require(allowed, "No matching read-only MCP tools. Review the wizard output.")
    if "enabled_tools" in target:
        require(set(tools) <= set(READ_TOOLS), "Review the generated tool selection before using MCP.")
    else:
        header = re.compile(r'(?m)^\[mcp_servers\.(?:aws-mcp|"aws-mcp")\][ \t]*(?:#[^\r\n]*)?(?=\r?$)')
        require(len(header.findall(original)) == 1, "Review the generated server header manually.")
        newline = "\r\n" if "\r\n" in original else "\n"
        original = header.sub(lambda m: m.group(0) + newline + "enabled_tools = " + json.dumps(allowed), original)
        target["enabled_tools"] = allowed
    target["env"] = env
    addition = "\n[mcp_servers.aws-mcp.env]\n" + "".join(f'{k} = "{v}"\n' for k, v in env.items())
    result = original.rstrip("\r\n") + "\n" + addition
    require(tomllib.loads(result) == parsed, "Unexpected TOML change. No file saved.")
    return result


def merge_rules(original, new):
    require(BEGIN not in new and END not in new, "Unexpected rule delimiters.")
    block = BEGIN + "\n" + new.strip() + "\n" + END
    if BEGIN not in original and END not in original:
        return original.rstrip("\r\n") + "\n\n" + block + "\n"
    require(original.count(BEGIN) == original.count(END) == 1 and
            original.index(BEGIN) < original.index(END), "Check AGENTS.md markers manually.")
    return original.split(BEGIN)[0] + block + original.split(END)[1]


def update(path, old, new):
    require(path.is_file() and not path.is_symlink(), "Expected a regular file.")
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        tmp = Path(folder) / "edited"
        tmp.write_bytes(new.encode("utf8"))
        require(path.read_bytes().decode("utf8") == old, "File changed during setup. Review manually.")
        os.replace(tmp, path)


def confirm(question):
    require(input(question + " [y/N] ").strip().lower() == "y", "Stopped by user.")


def configure(profile=None):
    print("This helper uses browser login. Never enter keys, passwords or verification codes here.")
    name = profile or input("What profile name do you want to use for your AWS CLI credentials? (e.g. railsaathi) ").strip()
    starter = input("Did you sign up recently for AWS using a social provider like Google or GitHub, "
                    "and did you create a project? [y/n] ").strip().lower()
    require(starter in ("y", "n"), "Answer y or n to select the correct AWS guidance.")
    if starter == "y":
        confirm("Does AWS Settings > View all projects > Overview > Additional Info show ap-south-1?")
    print("Mumbai is used for RailSaathi. Only toolkit setup and its catalog use us-east-1.")
    print("AWS login sessions last up to 12 hours. The guide describes renewal for up to 90 days.")
    print("If AWS asks you to sign in again, follow the actual session expiry.")
    require(not any(v for k, v in os.environ.items() if k.startswith(("AWS_ENDPOINT_URL", "AWS_CONTAINER_"))
                    or k in {"AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
                             "AWS_SECURITY_TOKEN", "AWS_WEB_IDENTITY_TOKEN_FILE", "AWS_ROLE_ARN",
                             "AWS_SHARED_CREDENTIALS_FILE", "AWS_CONFIG_FILE", "AWS_LOGIN_CACHE_DIRECTORY"}),
            "Open a clean terminal without AWS credential or endpoint overrides.")
    home = Path.home()
    check_profile(name, home)
    config = Path(os.environ.get("CODEX_HOME") or home / ".codex") / "config.toml"
    if config.exists():
        servers = tomllib.loads(config.read_text(encoding="utf-8-sig")).get("mcp_servers", {})
        require("aws-mcp" not in servers, "Existing aws-mcp configuration. Decide how to merge before continuing.")
    program = shutil.which("aws")
    require(program, "AWS CLI v2 is required.")
    env = dict(os.environ, AWS_PAGER="", AWS_EC2_METADATA_DISABLED="true",
               AWS_IGNORE_CONFIGURED_ENDPOINT_URLS="true", AWS_DEFAULT_REGION=REGION, AWS_REGION=REGION)

    def aws(*args, region=None, capture=False):
        cmd = [program, *args, "--profile", name]
        if region:
            cmd += ["--region", region]
        process = subprocess.run(cmd, env=env, check=True, text=True,
                                 stdout=subprocess.PIPE if capture else None)
        return process.stdout.strip() if capture else None

    version = subprocess.check_output([program, "--version"], text=True)
    match = re.search(r"aws-cli/(\d+)\.(\d+)\.(\d+)", version)
    require(match and tuple(map(int, match.groups())) >= (2, 35, 0), "Update AWS CLI v2 to 2.35.0 or later.")
    confirm("Use an existing non-root, least-privilege identity? Stop if any permission grant is required.")
    print("Setting the named profile region locally and opening AWS browser sign-in.")
    aws("configure", "set", "region", REGION)
    aws("login", region=REGION)
    require(check_profile(name, home).get("login_session"), "Could not confirm a temporary browser login.")
    print("Verifying the session via read-only STS. Identity details stay private.")
    arn = aws("sts", "get-caller-identity", "--query", "Arn", "--output", "text", region=REGION, capture=True)
    require(arn.startswith("arn:aws:") and not arn.endswith(":root"), "Non-root identity required.")
    print("STS passed. Choose only Codex, AWS MCP and the default AWS skills. Decline any new permissions.")
    confirm("Open the interactive wizard and add the named profile to its new Codex server?")
    aws("configure", "agent-toolkit", "--no-auto-update", region=CATALOG)
    require(config.is_file(), "No Codex TOML found. Review the wizard output.")
    original = config.read_bytes().decode("utf8")
    update(config, original, merge_mcp(original, name))
    print("Checking the remote catalog. Catalog entries alone do not prove local installation.")
    total = aws("agent-toolkit", "list-available-skills", "--query", "length(skills)", "--output", "text",
                region=CATALOG, capture=True)
    require(total.isdigit() and int(total) > 0, "No skills returned. Review the toolkit catalog.")
    print("AWS skills catalog reachable.")
    rule_file = "aws-starter-rules.md" if starter == "y" else "aws-agent-rules.md"
    url = RULES + rule_file
    with urlopen(url, timeout=15) as response:
        require(response.url == url, "Unexpected redirect downloading AWS guidance.")
        rule = response.read(65537).decode("utf8")
    require(rule.startswith("# AWS Guidance") and len(rule) <= 65536 and
            not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", rule), "Review the AWS guidance manually.")
    print(url, "\n", rule)
    confirm("Append this reviewed AWS guidance to AGENTS.md? Existing project restrictions take priority.")
    agents = ROOT / "AGENTS.md"
    current = agents.read_bytes().decode("utf8")
    update(agents, current, merge_rules(current, rule))
    print("Restart Codex. Verify MCP using documentation search and check installed skills before use.")
    print("For another identity, sign in to its named profile and review AWS_MCP_PROXY_PROFILES first.")


if __name__ == "__main__":
    try:
        configure("railsaathi")
    except (ValueError, OSError, EOFError, subprocess.CalledProcessError, configparser.Error) as exc:
        sys.exit(str(exc) if type(exc) is ValueError else
                 "Setup stopped (" + type(exc).__name__ + "). See docs/aws-deployment.md. Do not paste credentials.")
