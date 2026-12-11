import os
import logging
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("api_client")

DEFAULT_BASE_URL = "https://big-tech-prep.onrender.com"


def inspect_and_call_first_get(base_url: str = DEFAULT_BASE_URL) -> None:
    docs_url = f"{base_url.rstrip('/')}/v3/api-docs"
    logger.info(f"=== Inspeccionando OpenAPI en {docs_url} ===")

    try:
        resp = requests.get(docs_url, timeout=75)
        resp.raise_for_status()
        spec = resp.json()
    except requests.exceptions.RequestException as err:
        logger.error(f"Error de conexión al leer OpenAPI ({docs_url}): {err}")
        return
    except ValueError as err:
        logger.error(f"La respuesta de {docs_url} no es JSON válido: {err}")
        return

    paths = spec.get("paths", {})
    logger.info(f"Rutas descubiertas ({len(paths)}): {list(paths.keys())}")

    first_get_path = None
    for path, methods in paths.items():
        if "get" in {m.lower() for m in methods.keys()} and "{" not in path:
            first_get_path = path
            break

    if not first_get_path:
        logger.warning("No se encontró ningún endpoint GET sin parámetros de ruta.")
        return

    target_url = f"{base_url.rstrip('/')}{first_get_path}"
    logger.info(f"Llamando al primer endpoint GET descubierto: {target_url}")

    try:
        api_resp = requests.get(target_url, timeout=75)
        logger.info(f"GET {target_url} -> HTTP {api_resp.status_code}")

        try:
            payload = api_resp.json()
            if isinstance(payload, list):
                logger.info(f"Total elementos: {len(payload)} | Primeros elementos: {payload[:3]}")
            elif isinstance(payload, dict):
                first_items = dict(list(payload.items())[:3])
                logger.info(f"Respuesta objeto (primeras claves): {first_items}")
            else:
                logger.info(f"Respuesta JSON: {payload}")
        except ValueError:
            logger.info(f"Respuesta texto plano: {api_resp.text[:200]}")

    except requests.exceptions.RequestException as err:
        logger.error(f"Error de conexión al invocar {target_url}: {err}")


def run_task_crud_cycle(base_url: str = DEFAULT_BASE_URL) -> None:
    tasks_url = f"{base_url.rstrip('/')}/api/tasks"
    logger.info(f"=== Iniciando ciclo CRUD completo en {tasks_url} ===")

    new_task = {
        "title": "Smoke test CRUD desde Python client",
        "description": "Validacion automatica POST -> GET -> DELETE contra Render",
        "completed": False,
    }

    # 1. CREATE (POST /api/tasks)
    try:
        post_resp = requests.post(tasks_url, json=new_task, timeout=75)
        logger.info(f"[1/3] POST {tasks_url} -> HTTP {post_resp.status_code}")
        post_resp.raise_for_status()
        created = post_resp.json()
        task_id = created.get("id")
        logger.info(f"Tarea creada con ID={task_id}: {created}")
    except requests.exceptions.RequestException as err:
        logger.error(f"Error de conexión/HTTP en POST {tasks_url}: {err}")
        if getattr(err, "response", None) is not None:
            logger.error(f"Detalle del servidor: {err.response.text}")
        return
    except ValueError as err:
        logger.error(f"Respuesta no JSON en POST {tasks_url}: {err}")
        return

    if task_id is None:
        logger.error("La respuesta del POST no incluyó un campo 'id'; abortando GET y DELETE.")
        return

    item_url = f"{tasks_url}/{task_id}"

    # 2. READ BY ID (GET /api/tasks/{id})
    try:
        get_resp = requests.get(item_url, timeout=75)
        logger.info(f"[2/3] GET {item_url} -> HTTP {get_resp.status_code}")
        get_resp.raise_for_status()
        fetched = get_resp.json()
        logger.info(f"Tarea leída por ID={task_id}: {fetched}")
    except requests.exceptions.RequestException as err:
        logger.error(f"Error de conexión/HTTP en GET {item_url}: {err}")
        return
    except ValueError as err:
        logger.error(f"Respuesta no JSON en GET {item_url}: {err}")
        return

    # 3. DELETE BY ID (DELETE /api/tasks/{id})
    try:
        del_resp = requests.delete(item_url, timeout=75)
        logger.info(f"[3/3] DELETE {item_url} -> HTTP {del_resp.status_code}")
        del_resp.raise_for_status()
        logger.info(f"Tarea ID={task_id} eliminada correctamente. Ciclo CRUD completado.")
    except requests.exceptions.RequestException as err:
        logger.error(f"Error de conexión/HTTP en DELETE {item_url}: {err}")


if __name__ == "__main__":
    base = os.getenv("BASE_URL", DEFAULT_BASE_URL)
    inspect_and_call_first_get(base)
    run_task_crud_cycle(base)
