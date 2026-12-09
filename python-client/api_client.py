import logging
import os
from urllib.parse import urlsplit, urlunsplit
import requests

BASE_URL = os.getenv("API_URL", "http://localhost:8080/api/tasks")
LOG_FILE = os.path.join(os.path.dirname(__file__), "respuestas.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("api_client")


def _get_openapi_docs_url() -> str:
    parts = urlsplit(BASE_URL)
    return urlunsplit((parts.scheme, parts.netloc, "/v3/api-docs", "", ""))


def _log_http_error(method: str, url: str, err: requests.exceptions.HTTPError):
    status = err.response.status_code
    try:
        error_json = err.response.json()
        mensaje = error_json.get("error", err.response.text)
        detalles = error_json.get("details", "")
        logger.warning("%s %s -> HTTP %s | Mensaje: %s %s", method, url, status, mensaje, detalles)
    except ValueError:
        logger.warning("%s %s -> HTTP %s | Respuesta: %s", method, url, status, err.response.text)


def inspect_openapi_endpoints():
    docs_url = _get_openapi_docs_url()
    try:
        response = requests.get(docs_url, timeout=120)
        response.raise_for_status()
        spec = response.json()

        paths = spec.get("paths", {})
        logger.info("GET %s -> %s | Endpoints descubiertos (%s rutas):", docs_url, response.status_code, len(paths))
        for path, methods_dict in paths.items():
            methods = [m.upper() for m in methods_dict.keys() if m.lower() in {"get", "post", "put", "delete", "patch"}]
            logger.info("  -> %-20s | Métodos: %s", path, ", ".join(methods))
        return paths
    except requests.exceptions.HTTPError as e:
        _log_http_error("GET", docs_url, e)
    except requests.exceptions.RequestException as e:
        logger.error("GET %s -> ERROR DE CONEXIÓN | %s", docs_url, e)
    except ValueError as e:
        logger.error("GET %s -> JSON INVÁLIDO | %s", docs_url, e)
    return None


def create_task(title: str, completed: bool = False):
    payload = {"title": title, "completed": completed}
    try:
        response = requests.post(BASE_URL, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        logger.info("POST %s -> %s | Tarea creada: %s", BASE_URL, response.status_code, data)
        return data
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 400:
            try:
                error_data = e.response.json()
                logger.warning(
                    "POST %s -> 400 Bad Request (Validación rechazada) | Error: %s | Detalles: %s",
                    BASE_URL,
                    error_data.get("error", "Bad Request"),
                    error_data.get("details", error_data)
                )
            except ValueError:
                logger.warning("POST %s -> 400 Bad Request | Respuesta: %s", BASE_URL, e.response.text)
        else:
            _log_http_error("POST", BASE_URL, e)
    except requests.exceptions.RequestException as e:
        logger.error("POST %s -> ERROR DE CONEXIÓN | %s", BASE_URL, e)
    return None


def get_tasks_by_title(title: str, page: int = 0, size: int = 10, sort: str = "id,asc"):
    params = {
        "title": title,
        "page": page,
        "size": size,
        "sort": sort
    }
    try:
        response = requests.get(BASE_URL, params=params, timeout=120)
        response.raise_for_status()
        data = response.json()

        items = data["content"] if isinstance(data, dict) and "content" in data else data
        titulos = [f"[{t['id']}] {t['title']}" for t in items]

        logger.info(
            "GET %s (title='%s', sort='%s') -> %s | Coincidencias (%s): %s",
            BASE_URL, title, sort, response.status_code, len(items), titulos
        )
        return items
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            logger.warning("GET %s (title='%s') -> 404 Not Found", BASE_URL, title)
        else:
            _log_http_error("GET", BASE_URL, e)
    except requests.exceptions.RequestException as e:
        logger.error("GET %s -> ERROR DE CONEXIÓN | %s", BASE_URL, e)
    return None


def get_task_by_id(task_id: int):
    url = f"{BASE_URL}/{task_id}"
    try:
        response = requests.get(url, timeout=120)
        response.raise_for_status()
        data = response.json()
        logger.info("GET %s -> %s | %s", url, response.status_code, data)
        return data
    except requests.exceptions.HTTPError as e:
        _log_http_error("GET", url, e)
    except requests.exceptions.RequestException as e:
        logger.error("GET %s -> ERROR DE CONEXIÓN | %s", url, e)
    return None


if __name__ == "__main__":
    logger.info("=== Inspección de OpenAPI /v3/api-docs desde %s ===", BASE_URL)
    inspect_openapi_endpoints()
