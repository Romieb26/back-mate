# LIMD — Backend (FastAPI + PostgreSQL)

API del Laboratorio Interactivo de Matemáticas Discretas: autenticación por rol, estructura académica,
prácticas, **calificación en el servidor de los retos de los 9 laboratorios**, eventos de interacción,
registro de la asistencia ONNX y métricas por estudiante, grupo y periodo.

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/API.md`](docs/API.md) | **Contrato de la API**: endpoints, roles, cuerpos, respuestas, errores y flujo web/escritorio. |
| [`docs/openapi.json`](docs/openapi.json) | El mismo contrato en formato OpenAPI 3.1 (se puede importar en Postman o Insomnia). |
| [`docs/MODELO_DATOS.md`](docs/MODELO_DATOS.md) | Modelo de datos: diagrama ER, tablas, restricciones e índices. |
| [`docs/RETOS.md`](docs/RETOS.md) | Catálogo de los 34 retos de los 9 laboratorios (se regenera con `python scripts/export_retos.py`). |
| `http://localhost:8000/docs` | Swagger interactivo (con la API levantada). También está `/redoc`. |

## Estructura del proyecto

El código está organizado **por capas**: la configuración y la infraestructura (`core/`), los datos
(`models/`, `schemas/`), la regla de negocio de calificación (`grading/`) y la capa HTTP (`api/`).

```text
limd-backend/
├── app/
│   ├── main.py                 Crea la aplicación FastAPI (CORS, routers, /health)
│   ├── init_db.py              Comando: migraciones + administrador (+ datos demo)  →  python -m app.init_db
│   ├── core/                   Infraestructura transversal (no depende de models)
│   │   ├── config.py           Variables del .env (DATABASE_URL, JWT_SECRET, …)
│   │   ├── database.py         Engine, sesión (get_db) y Base de SQLAlchemy
│   │   ├── security.py         Contraseñas (bcrypt) y tokens JWT
│   │   ├── ratelimit.py        Límite de logins fallidos
│   │   └── timeutil.py         utcnow / as_utc
│   ├── models/                 Tablas SQLAlchemy, una por dominio (se reexportan en __init__)
│   │   ├── enums.py            Role, LabKey, AttemptStatus, EventType, AssistFeature
│   │   ├── base.py             Tipo de enum, JSON portable, puntajes
│   │   ├── users.py            User
│   │   ├── academic.py         Subject, Period, Group, inscripciones
│   │   ├── practices.py        Practice, Activity, PracticeAssignment
│   │   ├── attempts.py         Attempt
│   │   ├── events.py           Event, Assistance (ONNX)
│   │   └── settings.py         SystemSettings (configuración general)
│   ├── schemas/                Esquemas Pydantic (entrada/salida), mismo reparto por dominio
│   │   └── auth, users, academic, practices, attempts, events, assistances, metrics, settings
│   ├── services/               Reglas reutilizables por los routers (hoy: configuración)
│   ├── grading/                Calificación en el servidor
│   │   ├── base.py             Task, Verdict, Grader, GradingError, límites
│   │   ├── parsing.py          Lectura de entradas comunes
│   │   ├── labs/               Un módulo por laboratorio (catálogo de retos + check)
│   │   └── registry.py         Qué laboratorio usa qué catálogo; asignar y calificar retos
│   └── api/
│       ├── deps.py             Usuario actual, roles y acceso a grupos
│       ├── router.py           Une todos los routers
│       └── routers/            auth, users, academic, practices, attempts, events, assistances, metrics, settings
├── migrations/                 Alembic (env.py + versions/)
├── scripts/                    export_openapi.py, export_retos.py
├── tests/                      pytest (SQLite en memoria o PostgreSQL)
├── docs/                       API.md, MODELO_DATOS.md, RETOS.md, openapi.json
├── Dockerfile, docker-compose*.yml, alembic.ini, pytest.ini, requirements*.txt
```

**Dónde poner código nuevo:**

| Quiero… | Lo hago en… |
|---|---|
| Agregar una tabla o columna | `app/models/<dominio>.py` (y exportarla en `models/__init__.py`), luego `alembic revision --autogenerate` |
| Cambiar lo que recibe o devuelve un endpoint | `app/schemas/<dominio>.py` |
| Agregar un endpoint | `app/api/routers/<dominio>.py` (si es un router nuevo, registrarlo en `api/router.py`) |
| Agregar o cambiar un reto | `app/grading/labs/<laboratorio>.py`, luego `python scripts/export_retos.py` |
| Cambiar permisos de acceso | `app/api/deps.py` |

## Conexión a la base de datos

| Archivo | Qué hace |
|---|---|
| `.env` | Aquí va la cadena de conexión: `DATABASE_URL=postgresql+psycopg://usuario:pass@host:5432/limd`. Se crea copiando `.env.example` y **no se sube al repositorio**. |
| `app/core/config.py` | Lee `DATABASE_URL` y el resto de variables del `.env`. |
| `app/core/database.py` | Crea el *engine* y la sesión de SQLAlchemy con esa URL (`get_db` abre una sesión por petición). |
| `alembic.ini` + `migrations/env.py` | Las migraciones usan la misma `DATABASE_URL` de `app/core/config.py`. |
| `docker-compose.yml` | Levanta PostgreSQL 16 con `POSTGRES_USER`, `POSTGRES_PASSWORD` y `POSTGRES_DB` del mismo `.env`. |

## Puesta en marcha

```bash
cp .env.example .env            # edita TODOS los valores (JWT_SECRET, contraseñas)
docker compose up -d db         # PostgreSQL 16 (solo en 127.0.0.1)
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m app.init_db           # aplica migraciones (alembic upgrade head) + crea el administrador
uvicorn app.main:app --reload   # http://localhost:8000/docs
```

- `init_db` equivale a `alembic upgrade head` más la creación del administrador
  (`ADMIN_EMAIL`/`ADMIN_PASSWORD`). Se puede correr varias veces sin duplicar nada.
- **Sin datos precargados:** `init_db` deja la base vacía salvo el administrador de `ADMIN_EMAIL`. El resto
  (docentes, estudiantes, asignaturas, periodos, grupos, prácticas) se registra desde la aplicación.
- `--demo` es opcional y solo para desarrollo o pruebas automáticas (e2e): crea `docente@limd.edu.mx` y
  `estudiante@limd.edu.mx` (la contraseña se cambia con `--demo-password`; por defecto es `Limd2026!`),
  un grupo y una práctica. **No lo uses en la versión que se entrega o se despliega.**
- `JWT_SECRET` debe tener al menos 32 caracteres; la app no arranca si no se define.

### Si ya tenías una base creada con la versión anterior (`create_all`)

Esa base no tiene las restricciones nuevas ni la tabla `assistances`. En desarrollo, lo más simple es
recrearla:

```bash
docker compose down -v && docker compose up -d db
python -m app.init_db
```

## Despliegue completo (Docker)

`docker-compose.full.yml` levanta **base de datos + API + web**. Nginx sirve el front y reenvía `/api`
a la API, así que todo queda en una sola dirección y la API y la base no se publican fuera de Docker.

```
proyecto/
  limd-backend/   <- aquí: docker-compose.full.yml y .env
  limd-react/     <- Dockerfile y nginx.conf del front
```

```bash
cd limd-backend
cp .env.example .env     # define POSTGRES_*, JWT_SECRET, ADMIN_EMAIL, ADMIN_PASSWORD, WEB_PORT, PUBLIC_URL
docker compose -f docker-compose.full.yml up -d --build
# abre http://localhost:8080
```

Al arrancar, el contenedor de la API aplica las migraciones y crea el administrador (`init_db`).
El despliegue arranca sin datos de demostración. Solo para pruebas, se pueden cargar con
`docker compose -f docker-compose.full.yml exec api python -m app.init_db --demo`.

Para publicarlo en un servidor (CA-10): copia las dos carpetas a una máquina con Docker, ajusta
`PUBLIC_URL` y `WEB_PORT`, y pon HTTPS delante (por ejemplo, Caddy o el proxy del proveedor).

## Calificación en el servidor

`app/grading/` tiene, por laboratorio, un catálogo de retos y la función que revisa cada respuesta
(`app/grading/labs/<laboratorio>.py`); `registry.py` los une y asigna el reto de cada intento.
El front manda lo que el estudiante escribió (`answer`); la API decide si es correcto, el puntaje y
los errores. Detalle del formato en [`docs/API.md`](docs/API.md#6-intentos-retos-y-calificación-rf-06).

## Migraciones (Alembic)

```bash
alembic upgrade head                                  # aplicar
alembic revision --autogenerate -m "agrega columna X" # después de editar app/models/
alembic downgrade -1                                  # revertir la última
alembic upgrade head --sql > esquema.sql              # ver el SQL sin aplicarlo
```

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest                                                 # SQLite en memoria
TEST_DATABASE_URL=postgresql+psycopg://limd:pass@localhost:5432/limd_test pytest   # PostgreSQL real
```

> `TEST_DATABASE_URL` **borra las tablas** de esa base. Usa una base exclusiva para pruebas.

86 pruebas. Cubren:

- **Permisos:** roles y permisos, y baja lógica.
- **Flujo:** práctica → intento → comprobación → envío calificado por el servidor → métricas.
- **Calificación:** los 34 retos, cada uno con su respuesta correcta e incorrecta, más crédito parcial y entradas inválidas.
- **Login y ONNX:** el límite de logins fallidos y la asistencia ONNX ligada a un evento.
- **Base de datos:** las restricciones (intento abierto duplicado, `score > max_score`).
- **Métricas:** de sesión y por periodo.
- **Exploración libre:** eventos sin intento que cuentan en sesiones, tiempo e interacciones.
- **Configuración:** permisos de `/settings`, validación y efecto del porcentaje para aprobar.

La prueba de integración con el navegador (web + API + BD, los 9 laboratorios) está en
`limd-react/e2e/`.

## Resumen de endpoints

| Área | Endpoints | Roles |
|---|---|---|
| Auth (RF-01) | `POST /auth/login`, `GET /auth/me` | todos |
| Usuarios (RF-02) | `POST/GET/PATCH/DELETE /users` (DELETE = baja lógica) | admin |
| Estructura (RF-03/04) | `/subjects`, `/periods`, `/groups`, `/groups/{id}/students` | admin escribe; docente lee sus grupos |
| Prácticas (RF-05) | `POST/GET/PATCH /practices`, `POST /practices/{id}/assignments`, `GET /assignments` | docente/admin; estudiante lee las suyas |
| Intentos (RF-06) | `POST /attempts/start`, `POST /attempts/{id}/check`, `POST /attempts/{id}/submit`, `GET /attempts` | estudiante ejecuta; docente consulta |
| Eventos (RF-07) | `POST /events`, `POST /events/batch`, `GET /events` | autenticados (solo propios; docente ve sus grupos) |
| Asistencia ONNX (RF-11) | `POST /assistances`, `GET /assistances` | autenticados (solo propias; docente ve sus grupos) |
| Configuración | `GET/PATCH /settings` (porcentaje para aprobar) | admin |
| Métricas (RF-08/09) | `GET /metrics/students/{id}`, `/metrics/groups/{id}`, `/metrics/periods/{id}` | docente/admin (estudiante: solo las suyas) |

El detalle completo está en [`docs/API.md`](docs/API.md).

## Reglas de negocio

- Un intento queda "en progreso" hasta enviarse; iniciar de nuevo lo reanuda. La base garantiza que
  solo haya uno abierto por estudiante y actividad.
- `max_attempts` y `due_date` se validan en el servidor. `0 ≤ score ≤ max_score` (también como CHECK en la BD).
- El puntaje y los errores los calcula el servidor a partir de la respuesta; el cliente no los envía.
- Login: 5 fallos por correo o 50 por IP en 5 minutos bloquean temporalmente (429).
- Éxito = `score ≥ pass_ratio × max_score`. El administrador lo cambia en `/settings`; si nunca lo cambia vale `PASS_RATIO` del `.env` (0.6 por defecto).
- El docente solo accede a sus grupos, sus prácticas y a los estudiantes de sus grupos.
- Las métricas salen **solo de intentos y eventos reales** guardados por la API (protocolo, sección 8).

## Pendiente / limitaciones conocidas

- El modelo ONNX y la aplicación de escritorio (la API ya tiene `/assistances` y el contrato para ambos).
- El límite de logins vive en memoria: sirve con una instancia de la API; con varias habría que pasarlo a Redis o a la BD.
- Publicar el despliegue en un servidor con HTTPS.
