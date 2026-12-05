import logging
import os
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


def _log_http_error(method: str, url: str, err: requests.exceptions.HTTPError):
    status = err.response.status_code
    try:
        error_json = err.response.json()
        mensaje = error_json.get("error", err.response.text)
        detalles = error_json.get("details", "")
        logger.warning("%s %s -> HTTP %s | Mensaje: %s %s", method, url, status, mensaje, detalles)
    except ValueError:
        logger.warning("%s %s -> HTTP %s | Respuesta: %s", method, url, status, err.response.text)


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


def create_task(title: str, completed: bool = False):
    payload = {"title": title, "completed": completed}
    try:
        response = requests.post(BASE_URL, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        logger.info("POST %s -> %s | %s", BASE_URL, response.status_code, data)
        return data
    except requests.exceptions.HTTPError as e:
        _log_http_error("POST", BASE_URL, e)
    except requests.exceptions.RequestException as e:
        logger.error("POST %s -> ERROR DE CONEXIÓN | %s", BASE_URL, e)
    return None


if __name__ == "__main__":
    logger.info("=== Prueba de filtrado por título en %s ===", BASE_URL)

    # 1. Creamos tareas variadas para probar la búsqueda
    for titulo in ["Estudiar AWS IAM", "Estudiar AWS S3", "Resolver LeetCode 104"]:
        create_task(titulo, completed=False)

    # 2. Filtramos por "aws" (case-insensitive) ordenado por título descendente
    get_tasks_by_title(title="aws", page=0, size=5, sort="title,desc")

    # 3. Filtramos por "leetcode"
    get_tasks_by_title(title="leetcode", page=0, size=5, sort="id,asc")

    # 4. Búsqueda sin coincidencias (devuelve lista vacía [])
    get_tasks_by_title(title="inexistente")

    # 5. Verificamos manejo de 404 en recurso inexistente
    get_task_by_id(9999)
