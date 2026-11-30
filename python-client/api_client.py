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


def get_tasks():
    try:
        response = requests.get(BASE_URL, timeout=120)
        response.raise_for_status()
        data = response.json()
        logger.info("GET %s -> %s | %s", BASE_URL, response.status_code, data)
        return data
    except requests.exceptions.HTTPError as e:
        logger.error("GET %s -> %s | %s", BASE_URL, e.response.status_code, e.response.text)
    except requests.exceptions.RequestException as e:
        logger.error("GET %s -> CONNECTION/TIMEOUT ERROR | %s", BASE_URL, e)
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
        logger.error("GET %s -> %s | %s", url, e.response.status_code, e.response.text)
    except requests.exceptions.RequestException as e:
        logger.error("GET %s -> CONNECTION/TIMEOUT ERROR | %s", url, e)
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
        logger.error("POST %s -> %s | %s", BASE_URL, e.response.status_code, e.response.text)
    except requests.exceptions.RequestException as e:
        logger.error("POST %s -> CONNECTION/TIMEOUT ERROR | %s", BASE_URL, e)
    return None


def update_task(task_id: int, title: str, completed: bool):
    url = f"{BASE_URL}/{task_id}"
    payload = {"title": title, "completed": completed}
    try:
        response = requests.put(url, json=payload, timeout=120)
        response.raise_for_status()
        data = response.json()
        logger.info("PUT %s -> %s | %s", url, response.status_code, data)
        return data
    except requests.exceptions.HTTPError as e:
        logger.error("PUT %s -> %s | %s", url, e.response.status_code, e.response.text)
    except requests.exceptions.RequestException as e:
        logger.error("PUT %s -> CONNECTION/TIMEOUT ERROR | %s", url, e)
    return None


def delete_task(task_id: int):
    url = f"{BASE_URL}/{task_id}"
    try:
        response = requests.delete(url, timeout=120)
        response.raise_for_status()
        logger.info("DELETE %s -> %s | Deleted successfully", url, response.status_code)
        return True
    except requests.exceptions.HTTPError as e:
        logger.error("DELETE %s -> %s | %s", url, e.response.status_code, e.response.text)
    except requests.exceptions.RequestException as e:
        logger.error("DELETE %s -> CONNECTION/TIMEOUT ERROR | %s", url, e)
    return False


if __name__ == "__main__":
    logger.info("=== Iniciando prueba CRUD contra %s ===", BASE_URL)

    nueva = create_task("Validar logging y 404 en Render", False)
    get_tasks()

    if nueva and "id" in nueva:
        tid = nueva["id"]
        update_task(tid, nueva["title"], True)
        delete_task(tid)

    # Prueba intencional de 404 para verificar @ControllerAdvice
    get_task_by_id(9999)
