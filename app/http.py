import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ServiceError(RuntimeError):
    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def request_json(method: str, url: str, payload: dict | None = None) -> dict:
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    request = Request(url, data=body, method=method, headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=120) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = getattr(exc, "reason", exc)
        raise ServiceError(f"Falha HTTP em {url}: {detail}", exc.code) from exc
    except (URLError, TimeoutError) as exc:
        detail = getattr(exc, "reason", exc)
        raise ServiceError(f"Falha HTTP em {url}: {detail}") from exc
