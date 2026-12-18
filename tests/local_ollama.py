"""Loopback-only transport shared by the model-assisted test suites."""
import ipaddress
import json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen2.5:7b"


def ollama_endpoint(value):
    parsed = urlsplit(value)
    if (
        parsed.scheme != "http"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.path not in ("", "/")
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("Ollama URL must be a plain HTTP loopback origin.")
    hostname = parsed.hostname.casefold()
    try:
        loopback = hostname == "localhost" or ipaddress.ip_address(hostname).is_loopback
    except ValueError:
        loopback = False
    if not loopback:
        raise ValueError("Ollama URL must resolve to localhost or a loopback address.")
    try:
        port = parsed.port
    except ValueError as error:
        raise ValueError(f"Invalid Ollama port in {value!r}.") from error
    if port == 0:
        raise ValueError(f"Invalid Ollama port in {value!r}.")
    if hostname == "localhost":
        hostname = "127.0.0.1"
    host = f"[{hostname}]" if ":" in hostname else hostname
    return f"http://{host}:{port or 11434}/api/chat"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Refusing redirect from local Ollama")


def ask_ollama(url, body, timeout):
    request = Request(ollama_endpoint(url), data=json.dumps(body).encode(),
                      headers={"Content-Type": "application/json"})
    with build_opener(ProxyHandler({}), NoRedirect()).open(request, timeout=timeout) as stream:
        response = json.load(stream)
    if not isinstance(response, dict):
        raise ValueError("Invalid Ollama response")
    return response


def chat_body(messages, model, context):
    return {
        "model": model, "stream": False, "format": "json",
        "options": {"temperature": 0, "num_ctx": context, "num_predict": 512},
        "messages": messages,
    }


def result_json(response):
    if response.get("error"):
        raise ValueError(response["error"])
    if not response.get("done") or response.get("done_reason") == "length":
        raise ValueError("Incomplete model response")
    return json.loads(response["message"]["content"])
