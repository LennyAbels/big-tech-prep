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
    logger.info("=== Prueba de POST con validación 400 en %s ===", BASE_URL)

    # 1. POST válido -> debe devolver 201 Created
    create_task("Dominar pruebas MockMvc y manejo de errores HTTP", completed=True)

    # 2. POST inválido (título vacío) -> debe capturar el 400, imprimir detalle y NO tronar
    create_task("", completed=False)

    # 3. POST inválido (solo espacios) -> también debe capturar el 400 sin detener el script
    create_task("   ", completed=False)

    # 4. Comprobamos que el script sigue vivo consultando la tarea recién creada
    get_tasks_by_title(title="MockMvc", page=0, size=5, sort="id,desc")
