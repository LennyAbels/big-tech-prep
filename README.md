# Big Tech Prep — Task Management REST API & Engineering Portfolio

[![Backend CI](https://github.com/LennyAbels/big-tech-prep/actions/workflows/ci.yml/badge.svg)](https://github.com/LennyAbels/big-tech-prep/actions/workflows/ci.yml)


Backend engineering portfolio built with **Java 25**, **Spring Boot**, **PostgreSQL**, **OpenAPI/Swagger**, **MockMvc** integration testing, and a resilient **Python** HTTP client.

## Live Production URLs (Render)

* **Base API Endpoint:** `https://big-tech-prep.onrender.com/api/tasks`
* **Interactive Swagger UI:** https://big-tech-prep.onrender.com/swagger-ui.html
* **OpenAPI 3 Specification (JSON):** https://big-tech-prep.onrender.com/v3/api-docs

---

## REST API Endpoints

| Método | Ruta | Parámetros / Request Body | Códigos HTTP | Descripción |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/tasks` | Query params opcionales: `title` (filtro parcial *case-insensitive*), `page` (default `0`), `size` (default `10`), `sort` (`id`, `title`, `completed` + `asc`/`desc`) | `200 OK`, `400 Bad Request` | Lista tareas paginadas, ordenadas y filtradas por título. |
| `GET` | `/api/tasks/{id}` | Path param: `id` (`Long`) | `200 OK`, `404 Not Found` | Obtiene el detalle de una tarea específica por su ID. |
| `POST` | `/api/tasks` | JSON Body: `{"title": "string (no vacío)", "completed": boolean}` | `201 Created`, `400 Bad Request` | Crea una nueva tarea validando que `title` no esté en blanco. |
| `PUT` | `/api/tasks/{id}` | Path param: `id` (`Long`) + JSON Body: `{"title": "string", "completed": boolean}` | `200 OK`, `400 Bad Request`, `404 Not Found` | Actualiza el título y estado de completado de una tarea existente. |
| `DELETE` | `/api/tasks/{id}` | Path param: `id` (`Long`) | `204 No Content`, `404 Not Found` | Elimina una tarea existente por su ID. |
| `GET` | `/v3/api-docs` | Ninguno | `200 OK` | Devuelve el contrato OpenAPI 3 en formato JSON. |
| `GET` | `/swagger-ui.html` | Ninguno | `200 OK` | Interfaz web interactiva para probar todos los endpoints. |

---

## Repository Structure

* `backend-api/`: Spring Boot REST API with validation, global exception handling, pagination/sorting/filtering, OpenAPI docs, and `MockMvc` integration tests.
* `python-client/`: Python HTTP client (`api_client.py`) with logging, `400`/`404` error handling, and dynamic OpenAPI endpoint discovery.
* `leetcode/`: Data structures and algorithms solutions in Java (Arrays, Two Pointers, Stacks, Linked Lists, Binary Trees, BST, BFS/DFS).

## Health Check (Spring Boot Actuator)

- **Production Health Endpoint:** https://big-tech-prep.onrender.com/actuator/health
- **Expected Response:** `{"status":"UP"}`
