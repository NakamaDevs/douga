"""A small ElevenLabs client. It reads the key from the environment only.

The key goes in one request header. It is never printed, written to a file,
or put in a command line. One call makes one request: no automatic retry.
"""
import json
import os
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit

KEY = "ELEVENLABS_API_KEY"
BASE = "ELEVENLABS_BASE_URL"


class ApiError(Exception):
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


class MissingKey(ApiError):
    pass


class RateLimited(ApiError):
    def __init__(self, message, retry_after=None):
        super().__init__(message, 429)
        self.retry_after = retry_after


def _post(path, body, content_type, query=None):
    key = os.environ.get(KEY, "").strip()
    if not key:
        raise MissingKey(f"{KEY} is not set. Set it in your shell. Do not put it in a file or in a command.")
    base = os.environ.get(BASE, "https://api.elevenlabs.io").rstrip("/")
    parts = urlsplit(base)
    if parts.scheme != "https" and parts.hostname not in ("127.0.0.1", "localhost"):
        raise ApiError(f"{BASE} must use https. The key is not sent to {parts.hostname}.")
    url = base + path + ("?" + urlencode(query) if query else "")
    request = urllib.request.Request(url, data=body, method="POST", headers={"xi-api-key": key, "Content-Type": content_type})
    try:
        with urllib.request.urlopen(request, timeout=600) as reply:
            return reply.read(), dict(reply.headers.items())
    except urllib.error.HTTPError as error:
        with error:
            text = error.read().decode("utf-8", "replace")[:600].replace(key, "[key]")
        try:
            detail = json.loads(text).get("detail", text)
            text = detail if isinstance(detail, str) else json.dumps(detail)[:600]
        except (ValueError, AttributeError):
            pass
        if error.code == 429:
            wait = error.headers.get("Retry-After", "")
            raise RateLimited(f"ElevenLabs rate limit (429). Wait{' ' + wait + ' s' if wait else ''}, then run again. {text}",
                              int(wait) if wait.isdigit() else None) from None
        raise ApiError(f"ElevenLabs replied {error.code}: {text}", error.code) from None
    except urllib.error.URLError as error:
        raise ApiError(f"No connection to {parts.hostname}: {error.reason}") from None


def compose(plan, model, seed, output_format=None):
    """POST /v1/music. This call spends credits. Return (audio bytes, headers)."""
    body = dict(composition_plan=plan, model_id=model, seed=seed)
    return _post("/v1/music", json.dumps(body).encode(), "application/json", dict(output_format=output_format) if output_format else None)


def speak(text, voice, model, seed, output_format="mp3_44100_128"):
    """POST /v1/text-to-speech/{voice}. This call spends credits. Return (audio bytes, headers)."""
    body = dict(text=text, model_id=model, seed=seed)
    return _post(f"/v1/text-to-speech/{quote(voice, safe='')}", json.dumps(body).encode(), "application/json", dict(output_format=output_format))


def forced_alignment(audio, text):
    """POST /v1/forced-alignment. Return the reply: words with start and end, and a loss value."""
    mark = uuid.uuid4().hex
    name = Path(audio).name.replace('"', "")
    body = (f'--{mark}\r\nContent-Disposition: form-data; name="text"\r\n\r\n{text}\r\n'
            f'--{mark}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode()
    body += Path(audio).read_bytes() + f"\r\n--{mark}--\r\n".encode()
    data, _ = _post("/v1/forced-alignment", body, f"multipart/form-data; boundary={mark}")
    return json.loads(data)
