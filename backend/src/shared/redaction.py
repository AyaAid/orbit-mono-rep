import re


_URL_CREDENTIALS = re.compile(r"(?P<scheme>[a-zA-Z][a-zA-Z0-9+.-]*://)[^/\s@]+@")


def redact_secrets(text: str) -> str:
    return _URL_CREDENTIALS.sub(r"\g<scheme>***@", text)
