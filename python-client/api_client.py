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


def get_tasks_paginated(page: int = 0, size: int = 5):
    params = {"page": page, "size": size}
    try:
        response = requests.get(BASE_URL, params=params, timeout=120)
        response.raise_for_status()
        data = response.json()

        # Compatibilidad por si se consulta un entorno sin paginación o con Page<Task>
        if isinstance(data, dict) and "content" in data:
            items = data["content"]
            total_elements = data.get("totalElements", len(items))
            total_pages = data.get("totalPages", 1)
            logger.info(
                "GET %s (page=%s, size=%s) -> %s | Elementos en página: %s (Total: %s en %s páginas)",
                BASE_URL, page, size, response.status_code, len(items), total_elements, total_pages
            )
        else:
            items = data if isinstance(data, list) else []
            logger.info("GET %s -> %s | Elementos: %s", BASE_URL, response.status_code, len(items))

        return data
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            logger.warning("GET %s (page=%s, size=%s) -> 404 Not Found", BASE_URL, page, size)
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
    logger.info("=== Prueba de paginación en %s ===", BASE_URL)

    # Creamos 5 tareas de prueba para tener varias páginas
    for i in range(1, 6):
        create_task(f"Tarea paginada #{i}", completed=(i % 2 == 0))

    # Pedimos páginas de tamaño 2 (deberían salir 2, 2 y 1 elementos)
    get_tasks_paginated(page=0, size=2)
    get_tasks_paginated(page=1, size=2)
    get_tasks_paginated(page=2, size=2)

    # Verificamos que el manejo de 404 sigue intacto
    get_task_by_id(9999)
