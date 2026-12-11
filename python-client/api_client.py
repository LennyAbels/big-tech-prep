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


if __name__ == "__main__":
    base = os.getenv("BASE_URL", DEFAULT_BASE_URL)
    inspect_and_call_first_get(base)
