# Modelo de datos — LIMD

PostgreSQL 16. El esquema se define en `app/models/` (SQLAlchemy 2) y se crea y versiona con
**Alembic** (`migrations/`). Así se cumple el protocolo (sección 14): hay un mecanismo reproducible
para crear y configurar la base sin tocarla a mano (CA-08).

## Diagrama entidad-relación

```mermaid
erDiagram
  users ||--o{ groups : "imparte (teacher_id)"
  users ||--o{ group_students : "inscrito"
  groups ||--o{ group_students : "tiene"
  subjects ||--o{ groups : ""
  periods ||--o{ groups : ""
  users ||--o{ practices : "crea"
  practices ||--|{ activities : "contiene"
  practices ||--o{ practice_assignments : "se asigna"
  groups ||--o{ practice_assignments : "recibe"
  periods ||--o{ practice_assignments : ""
  practice_assignments ||--o{ attempts : ""
  activities ||--o{ attempts : ""
  users ||--o{ attempts : "realiza"
  attempts ||--o{ events : "genera"
  users ||--o{ events : ""
  users ||--o{ assistances : ""
  attempts ||--o{ assistances : ""
  events ||--o{ assistances : "origina (source_event_id)"
  users ||--o{ system_settings : "modifica (updated_by)"
```

## Tablas

| Tabla | Qué guarda | Requisito |
|---|---|---|
| `users` | Cuentas de los tres roles. `is_active` sirve para la baja lógica. | RF-01, RF-02 |
| `subjects` | Asignaturas (`code` único). | RF-03 |
| `periods` | Años y periodos (`name` único, `start_date ≤ end_date`). | RF-03 |
| `groups` | Grupo = asignatura + periodo + cuatrimestre + docente. | RF-03, RF-04 |
| `group_students` | Inscripción de estudiantes a grupos (N:M). | RF-04 |
| `practices` | Práctica creada por un docente. | RF-05 |
| `activities` | Actividades de una práctica, cada una ligada a un laboratorio (`lab_key`). | RF-05, RF-10 |
| `practice_assignments` | Práctica asignada a un grupo en un periodo, con fecha límite e intentos máximos. | RF-05 |
| `attempts` | Cada intento de un estudiante sobre una actividad, con puntaje, errores, tiempo y evidencia (`result`). | RF-06 |
| `events` | Eventos de interacción con usuario, fecha y hora. | RF-07, sección 8 |
| `assistances` | Respuestas del modelo ONNX local, separadas del resultado matemático. | RF-11, ONNX-04, ONNX-05 |
| `system_settings` | Configuración general (una sola fila, `id = 1`): porcentaje para aprobar. | RF-01, sección 5 |
| `alembic_version` | Versión del esquema aplicada (la administra Alembic). | — |

## Columnas principales

### `attempts`

| Columna | Tipo | Notas |
|---|---|---|
| `assignment_id`, `activity_id`, `student_id` | int FK | |
| `attempt_number` | int | ≥ 1. Único por (asignación, actividad, estudiante). |
| `status` | varchar(30) | `en_progreso` o `enviado` (CHECK). |
| `score`, `max_score` | numeric(7,2) | `0 ≤ score ≤ max_score`; `max_score > 0`. El servidor calcula `score` al calificar la respuesta. |
| `success` | bool | Lo calcula el servidor: `score ≥ PASS_RATIO × max_score`. |
| `errors` | int | ≥ 0. Lo cuenta el servidor: comprobaciones fallidas + respuesta final incorrecta. |
| `duration_seconds` | int | ≥ 0. Lo calcula el servidor al enviar. |
| `result` | jsonb | Evidencia de la calificación: reto, respuesta, veredicto y `checker` (máx. 10 KB). |
| `task_key` | varchar(60), nulo | Reto asignado por el servidor (ver `docs/RETOS.md`). Migración `0002`. |

### `events`

| Columna | Tipo | Notas |
|---|---|---|
| `user_id` | int FK | Siempre el usuario autenticado. |
| `attempt_id` | int FK, nulo | Debe ser un intento del mismo usuario. |
| `lab_key` | varchar(30), nulo | CHECK con los 9 laboratorios. |
| `event_type` | varchar(30) | CHECK con los 10 tipos. |
| `payload` | jsonb | Máx. 10 KB. |
| `occurred_at` | timestamptz, nulo | Hora del cliente. |
| `created_at` | timestamptz | Hora del servidor. |

### `assistances`

| Columna | Tipo | Notas |
|---|---|---|
| `feature` | varchar(30) | Una de las 8 funcionalidades del protocolo, sección 9.1 (CHECK). |
| `context` | jsonb | Datos verificables del motor matemático. |
| `prompt` | text, nulo | Lo que se envió al modelo. |
| `generated_text` | text | Solo el texto generado por el modelo. |
| `source_event_id` | int FK, nulo | Evento que originó la consulta. |
| `model_name`, `model_version`, `latency_ms` | | Trazabilidad del modelo (ONNX-07). |

## Integridad en la base de datos

Estas reglas también las valida la API, pero las restricciones de la base aseguran que se cumplan
aunque alguien escriba directo en ella o lleguen dos peticiones a la vez.

- **Enums como `varchar(30)` con CHECK** (`ck_users_role`, `ck_events_eventtype`, `ck_activities_labkey`,
  etc.). Para agregar un valor basta una migración que cambie el CHECK; no hace falta `ALTER TYPE`.
- **CHECK de reglas**: `ck_periods_dates`, `ck_groups_cuatrimestre`, `ck_activities_max_score`,
  `ck_practice_assignments_max_attempts`, `ck_attempts_score`, `ck_attempts_errors`,
  `ck_attempts_duration`, `ck_attempts_number`, `ck_assistances_latency`.
- **Únicos**: `users.email`, `subjects.code`, `periods.name`, `groups(name, subject_id, period_id)`,
  `practice_assignments(practice_id, group_id)` y `attempts(assignment_id, activity_id, student_id, attempt_number)`.
- **Índice único parcial `uq_attempts_one_open`**: a lo más un intento `en_progreso` por estudiante y actividad.
- **Sin borrados físicos** desde la API: las bajas son lógicas (`is_active`), así el historial y las
  métricas no pierden datos.

## Índices

Además de las PK y FK: `ix_group_students_student_id` ("grupos de este estudiante"),
`ix_attempts_student_assignment`, `ix_attempts_activity_id`, `ix_events_user_type` (conteo de accesos),
`ix_events_created_at`, `ix_events_event_type`, `ix_events_attempt_id` e índices por `user_id`,
`attempt_id`, `feature` y `created_at` en `assistances`.

## Nombres de restricciones

`app/core/database.py` define una convención de nombres (`pk_`, `fk_`, `uq_`, `ck_`, `ix_`) para que Alembic
pueda modificar o borrar cualquier restricción en migraciones futuras.

## Cambiar el esquema

```bash
# 1. edita app/models/
alembic revision --autogenerate -m "describe el cambio"
# 2. revisa el archivo nuevo en migrations/versions/
alembic upgrade head
```

Para ver el SQL sin aplicarlo: `alembic upgrade head --sql > esquema.sql`.
