"""Runtime-only optional secrets. The desktop launcher clears both selectors."""
import os
import time

_parameters = {}


def secret(name, parameter):
    address = os.getenv(parameter)
    if not address:
        return os.getenv(name)
    when, value = _parameters.get(address, (0, None))
    if value and time.monotonic() - when < 300:
        return value
    try:
        import boto3
        from botocore.config import Config
        ssm = boto3.client("ssm", config=Config(connect_timeout=1, read_timeout=2,
                                                retries={"max_attempts": 0}))
        result = ssm.get_parameter(Name=address, WithDecryption=True)["Parameter"]
        if result["Type"] != "SecureString":
            return None
        value = result["Value"]
    except Exception:
        return None
    _parameters[address] = time.monotonic(), value
    return value
