# Contrato de la API — LIMD

Versión 0.3.0 · Base URL local: `http://localhost:8000`

Este documento es el contrato entre el backend, la aplicación web y la aplicación de escritorio
(protocolo, sección 12 y RF-12). Las dos aplicaciones usan **los mismos endpoints, el mismo token y
las mismas reglas de rol**.

- Contrato formal (OpenAPI 3.1): [`docs/openapi.json`](openapi.json). Se regenera con
  `python scripts/export_openapi.py`.
- Documentación interactiva con la API levantada: `http://localhost:8000/docs` (Swagger) y
  `http://localhost:8000/redoc`.

---

## 1. Convenciones

| Tema | Regla |
|---|---|
| Formato | JSON en UTF-8. Cabecera `Content-Type: application/json` en peticiones con cuerpo. |
| Autenticación | `Authorization: Bearer <access_token>` en todo excepto `POST /auth/login` y `GET /health`. |
| Fechas | ISO 8601. Las de tipo *datetime* se guardan con zona horaria (UTC si no se indica). Las de tipo *date* son `AAAA-MM-DD`. |
| IDs | Enteros. |
| Paginación | Los listados largos aceptan `limit` (por defecto 100, máximo 500) y `offset` (por defecto 0). Orden: más recientes primero en intentos, eventos y asistencias. |
| Baja lógica | `DELETE` en usuarios, asignaturas, periodos y grupos **no borra**: pone `is_active = false` y conserva el historial. |
| Filtro `active` | En asignaturas, periodos, grupos y prácticas, `active=true` es el valor por defecto. Usa `active=false` para ver los dados de baja. |
| Puntajes | Números con hasta 2 decimales (se redondean al guardar). |

### Errores

Todas las respuestas de error tienen la forma:

```json
{ "detail": "Mensaje en español" }
```

Los errores de validación (422 generados por FastAPI) traen `detail` como lista:

```json
{ "detail": [ { "loc": ["body", "email"], "msg": "value is not a valid email address", "type": "value_error" } ] }
```

| Código | Cuándo |
|---|---|
| 401 | Sin token, token inválido o expirado, o usuario dado de baja. Incluye `WWW-Authenticate: Bearer`. |
| 403 | El rol no tiene permiso, o el recurso es de otro docente o estudiante. |
| 404 | No existe, o el estudiante no tiene acceso a él (para no revelar que existe). |
| 409 | Conflicto con el estado: duplicado, intento ya enviado, intentos agotados, fecha límite vencida, práctica o grupo inactivo. |
| 422 | Datos inválidos (tipos, longitudes, rangos, enums), o se envió `score` a una actividad que califica el servidor. |
| 429 | Demasiados logins fallidos. Incluye `Retry-After` con los segundos de espera. |

### Roles

| Rol | Valor | Alcance |
|---|---|---|
| Administrador | `admin` | Todo. |
| Docente | `docente` | Sus grupos, sus prácticas y los estudiantes de sus grupos. |
| Estudiante | `estudiante` | Sus grupos, sus asignaciones, sus intentos, eventos, asistencias y métricas. |

El rol se lee de la base de datos en cada petición. Por eso una baja lógica o un cambio de rol
surten efecto de inmediato, aunque el token siga vigente.

### Enumeraciones

| Enum | Valores |
|---|---|
| `role` | `admin`, `docente`, `estudiante` |
| `lab_key` | `logica`, `conjuntos`, `relaciones`, `funciones`, `grafos`, `arboles`, `conteo`, `recurrencias`, `booleana` |
| `status` (intento) | `en_progreso`, `enviado` |
| `event_type` | `acceso`, `sesion_inicio`, `sesion_fin`, `practica_inicio`, `practica_fin`, `ejecucion`, `operacion`, `envio`, `error`, `asistencia` |
| `feature` (asistencia ONNX) | `explicacion_error`, `pista`, `reformulacion`, `interpretacion`, `identificacion_concepto`, `ejemplos`, `consulta`, `resumen` |

La base de datos también valida estos valores con restricciones CHECK.

---

## 2. Autenticación (RF-01)

### `POST /auth/login` — público

```json
{ "email": "docente@limd.edu.mx", "password": "Limd2026!" }
```

**200**

```json
{
  "access_token": "eyJhbGciOi...",
  "token_type": "bearer",
  "user": { "id": 2, "email": "docente@limd.edu.mx", "full_name": "Elena Rodríguez",
            "role": "docente", "is_active": true, "created_at": "2026-12-02T20:00:00Z" }
}
```

**401** `Credenciales inválidas` (el mismo mensaje si el correo no existe, si la contraseña está mal o si
la cuenta está dada de baja). Cada login exitoso registra un evento `acceso`.

**429** después de 5 fallos del mismo correo, o de 50 fallos desde la misma IP, en 5 minutos
(`LOGIN_MAX_FAILURES`, `LOGIN_MAX_FAILURES_IP`, `LOGIN_WINDOW_SECONDS`). La respuesta trae `Retry-After`.
Un login correcto limpia los fallos de ese correo. El límite por IP es más alto porque un salón
suele compartir la misma IP.

El token dura `ACCESS_TOKEN_MINUTES` (480 por defecto). Al expirar, la API responde 401 y el cliente
debe volver a iniciar sesión.

### `GET /auth/me` — cualquier rol

Devuelve el `User` del token (mismo objeto que `user` en el login).

---

## 3. Usuarios (RF-02) — solo `admin`

Objeto **User**: `id`, `email`, `full_name`, `role`, `is_active`, `created_at`.

| Método y ruta | Cuerpo / parámetros | Respuesta |
|---|---|---|
| `POST /users` | `email`, `full_name` (2–200), `password` (8–72 bytes), `role` | **201** User · 409 correo repetido |
| `GET /users` | `?role=&active=&q=&limit=&offset=` (`q` busca en correo y nombre) | **200** User[] |
| `GET /users/{id}` | — | **200** User · 404 |
| `PATCH /users/{id}` | Cualquiera de: `full_name`, `password`, `role`, `is_active` | **200** User · 409 si el admin intenta desactivarse o quitarse el rol |
| `DELETE /users/{id}` | — | **204** (baja lógica) · 409 si es él mismo |

El correo se guarda en minúsculas.

---

## 4. Estructura académica (RF-03, RF-04)

### Asignaturas — escribe `admin`; leen `admin` y `docente`

**Subject**: `id`, `code`, `name`, `is_active`.

| Método y ruta | Cuerpo / parámetros | Respuesta |
|---|---|---|
| `POST /subjects` | `code` (1–30, único), `name` | **201** · 409 código repetido |
| `GET /subjects` | `?active=` | **200** Subject[] |
| `PATCH /subjects/{id}` | `name`, `is_active` | **200** |
| `DELETE /subjects/{id}` | — | **204** baja lógica |

### Periodos — escribe `admin`; leen `admin` y `docente`

**Period**: `id`, `name` (único), `year`, `start_date`, `end_date`, `is_active`.

| Método y ruta | Cuerpo / parámetros | Respuesta |
|---|---|---|
| `POST /periods` | `name`, `year` (2000–2100), `start_date`, `end_date` (≥ `start_date`) | **201** · 409 nombre repetido |
| `GET /periods` | `?active=` | **200** Period[] |
| `PATCH /periods/{id}` | `name`, `start_date`, `end_date`, `is_active` | **200** · 422 fechas invertidas |
| `DELETE /periods/{id}` | — | **204** baja lógica |

### Grupos

**Group**: `id`, `name`, `subject_id`, `period_id`, `cuatrimestre` (1–12), `teacher_id`, `is_active`.
La combinación `name` + `subject_id` + `period_id` es única.

| Método y ruta | Roles | Cuerpo / parámetros | Respuesta |
|---|---|---|---|
| `POST /groups` | admin | `name`, `subject_id`, `period_id`, `cuatrimestre`, `teacher_id` (docente activo) | **201** · 409 duplicado · 422 docente inválido |
| `GET /groups` | todos | `?active=&period_id=` | **200** Group[]: admin ve todos, docente los suyos, estudiante aquellos en los que está inscrito |
| `GET /groups/{id}` | todos | — | **200** · 403 sin acceso |
| `PATCH /groups/{id}` | admin | `name`, `cuatrimestre`, `teacher_id`, `is_active` | **200** |
| `DELETE /groups/{id}` | admin | — | **204** baja lógica |
| `GET /groups/{id}/students` | admin, docente del grupo | — | **200** User[] |
| `POST /groups/{id}/students` | admin | `{ "student_ids": [5, 6] }` (1–500, estudiantes activos) | **200** User[] (lista completa del grupo) · 422 IDs inválidos |
| `DELETE /groups/{id}/students/{student_id}` | admin | — | **204** |

---

## 5. Prácticas y asignaciones (RF-05)

**Activity**: `id`, `title`, `lab_key`, `max_score` (> 0, por defecto 10), `position`.

**Practice**: `id`, `title`, `description`, `created_by`, `is_active`, `created_at`, `activities: Activity[]`.

**Assignment**: `id`, `practice_id`, `group_id`, `period_id` (lo toma del grupo), `due_date`,
`max_attempts` (1–20, por defecto 3), `practice: Practice`.

| Método y ruta | Roles | Cuerpo / parámetros | Respuesta |
|---|---|---|---|
| `POST /practices` | admin, docente | `title`, `description?`, `activities: [{title, lab_key, max_score?}]` (1–50) | **201** Practice |
| `GET /practices` | todos | `?active=` | **200** Practice[]: el docente ve las que creó; el estudiante, las asignadas a sus grupos |
| `GET /practices/{id}` | todos | — | **200** · 403 docente ajeno · 404 estudiante sin asignación |
| `PATCH /practices/{id}` | autor o admin | `title`, `description`, `is_active` | **200** · 403 |
| `POST /practices/{id}/assignments` | autor o admin, y con acceso al grupo | `group_id`, `due_date?`, `max_attempts?` | **201** Assignment · 409 ya asignada, práctica o grupo inactivos |
| `GET /assignments` | todos | `?group_id=` | **200** Assignment[] según el alcance del rol |
| `GET /assignments/{id}` | todos | — | **200** · 403 · 404 |

Las actividades de una práctica no se editan después de crearla, porque los intentos apuntan a ellas.

---

## 6. Intentos, retos y calificación (RF-06)

**Attempt**: `id`, `assignment_id`, `activity_id`, `student_id`, `attempt_number`, `status`,
`started_at`, `finished_at`, `score`, `max_score`, `success`, `errors`, `duration_seconds`, `result`,
`task_key`, `task_text`.

**El servidor califica.** Cada intento recibe un reto del catálogo de `app/grading/`. El cliente
manda la **respuesta** (lo que el estudiante escribió en el laboratorio) y el servidor decide si es
correcta, cuántos puntos vale y cuántos errores lleva. El cliente nunca manda el puntaje.

### `POST /attempts/start` — `estudiante`

```json
{ "assignment_id": 1, "activity_id": 3 }
```

- **201**: crea el intento (`status: en_progreso`), le asigna un reto (`task_key`, `task_text`) y
  registra el evento `practica_inicio`. El reto rota con cada intento: `(attempt_number − 1 + activity_id) mod n`.
- **200**: ya había un intento abierto para esa actividad y se **reanuda** (mismo intento, mismo reto).
- **404**: la asignación no existe o no es de sus grupos. **422**: la actividad no pertenece a la práctica.
- **409**: fecha límite vencida, intentos agotados (`max_attempts`) o práctica o grupo inactivos.

La base de datos garantiza que haya **a lo más un intento abierto** por estudiante y actividad, aunque
lleguen dos peticiones al mismo tiempo.

### Formato de `answer` por laboratorio

Son los mismos campos que el estudiante llena en cada laboratorio, como texto.

| `lab_key` | `answer` | Ejemplo |
|---|---|---|
| `logica`, `booleana` | `expression` | `{"expression": "¬P ∨ Q"}` (acepta `! ~ & * \| + -> => <-> <=>`) |
| `conjuntos` | `A`, `B` | `{"A": "1, 2, 3, 4", "B": "3, 4, 5"}` |
| `relaciones` | `elements`, `pairs` | `{"elements": "1, 2, 3", "pairs": "(1,2),(2,1)"}` |
| `funciones` | `domain`, `codomain`, `map` | `{"domain": "1, 2, 3", "codomain": "a, b, c", "map": "1:b, 2:c, 3:a"}` |
| `grafos` | `vertices`, `edges`, `directed`, `weighted` | `{"vertices": "A, B, C, D", "edges": "A-B:2, B-D:3", "directed": false, "weighted": true}` |
| `arboles` | `values`, `mode` | `{"values": "4, 2, 6, 1, 3, 5, 7", "mode": "ABB"}` |
| `conteo` | `kind`, `n`, `r` | `{"kind": "Combinación", "n": "8", "r": "3"}` |
| `recurrencias` | `kind`, `a`, `b`, `c`, `d`, `terms` | `{"kind": "Lineal", "a": "1", "c": "2", "d": "1", "terms": "10"}` |

Tamaño máximo de `answer`: 10 KB. Una expresión lógica admite hasta 300 caracteres y 8 variables.

### `POST /attempts/{id}/check` — `estudiante` dueño del intento abierto

Comprueba una respuesta **sin cerrar el intento**. Sirve para el botón «Comprobar».

```json
{ "answer": { "expression": "¬P ∨ Q" } }
```

**200**

```json
{ "ok": false, "message": "La expresión no es equivalente a P → Q.", "errors": 1 }
```

- Cada comprobación fallida suma 1 a `errors` del intento (lo cuenta el servidor).
- Registra el evento `ejecucion` (correcta) o `error` (incorrecta) con la respuesta en el `payload`.
- **409** si el intento ya se envió. **422** si la actividad no tiene reto. **404** si no es suyo.

### `POST /attempts/{id}/submit` — `estudiante` dueño del intento

Actividad con reto (los 9 laboratorios):

```json
{ "answer": { "expression": "¬P ∨ Q" } }
```

- El servidor califica: `score = ratio × max_score`. `ratio` vale 1 si la respuesta es correcta, 0 si no,
  y en algunos retos hay crédito parcial (por ejemplo 0.4 si la expresión es equivalente pero usa un
  símbolo prohibido, o 0.5 si n y r son correctos pero el tipo de conteo no).
- `errors` = comprobaciones fallidas + 1 si la respuesta final es incorrecta.
- `result` guarda la evidencia: `task_key`, `task`, `answer`, `verified`, `message`, `detail` y
  `checker: "server-v1"`.
- Mandar `score` a una actividad con reto responde **422**.

Actividad sin reto (por si se agrega un laboratorio sin calificador): `{ "score": 8.5, "errors": 1, "result": {...} }`.

En ambos casos:

- **200**: el intento pasa a `enviado`. El servidor calcula `success = score >= PASS_RATIO × max_score`
  (0.6 por defecto) y `duration_seconds`, y registra los eventos `envio` y `practica_fin`.
- **409**: el intento ya se había enviado. **404**: no existe o no es suyo.

### Consultas

| Método y ruta | Roles | Parámetros | Alcance |
|---|---|---|---|
| `GET /attempts` | todos | `?group_id=&student_id=&assignment_id=&status=&limit=&offset=` | el estudiante ve los suyos; el docente, los de sus grupos |
| `GET /attempts/{id}` | todos | — | 404 si no tiene acceso |

---

## 7. Eventos de interacción (RF-07)

**Event**: `id`, `user_id`, `attempt_id`, `lab_key`, `event_type`, `payload`, `occurred_at`, `created_at`.

- `user_id` siempre es el usuario del token (no se puede enviar a nombre de otro).
- `created_at` lo pone el servidor. `occurred_at` es opcional y es la hora del cliente, útil cuando la
  aplicación de escritorio envía eventos acumulados.
- Si se manda `attempt_id`, el intento debe pertenecer al usuario (si no, **403**).

| Método y ruta | Cuerpo / parámetros | Respuesta |
|---|---|---|
| `POST /events` | `{event_type, lab_key?, attempt_id?, payload?, occurred_at?}` | **201** Event |
| `POST /events/batch` | `{ "events": [ ...1–500 ] }`: se guardan todos o ninguno | **201** Event[] |
| `GET /events` | `?student_id=&attempt_id=&event_type=&lab_key=&since=&until=&limit=&offset=` | **200** Event[] (estudiante: propios; docente: estudiantes de sus grupos) |

### Quién genera cada evento

| Evento | Lo genera | Payload sugerido |
|---|---|---|
| `acceso` | API (login) | — |
| `practica_inicio` | API (`/attempts/start`) | `assignment_id`, `activity_id`, `attempt_number` |
| `envio`, `practica_fin` | API (`/submit`) | `score`, `max_score`, `errors`, `success` / `duration_seconds` |
| `ejecucion`, `error` con `op: "comprobar"` | API (`/check`) | `ok`, `message`, `answer` |
| `asistencia` | API (`POST /assistances`) | `assistance_id`, `feature`, `source_event_id` |
| `sesion_inicio`, `sesion_fin` | cliente | `origen: "web" \| "escritorio"`, `modo: "practica" \| "libre"` (en `libre` no hay `attempt_id`) |
| `operacion` | cliente | operación hecha en el laboratorio, p. ej. `{ "op": "union", "A": [...], "B": [...] }` |
| `ejecucion` | cliente | algoritmo ejecutado, p. ej. `{ "op": "dijkstra", "origen": "A" }` |
| `error` | cliente | `{ "op": "...", "message": "..." }` |

La web junta sus eventos y los manda con `POST /events/batch` cada 4 segundos, y también antes de enviar un intento o cerrar sesión.

El `payload` admite hasta 10 KB.

---

## 8. Asistencia local ONNX (RF-11, ONNX-04 y ONNX-05)

El modelo se ejecuta **en el cliente** con ONNX Runtime. La API no llama a ningún modelo: solo
registra qué se le pidió, qué respondió y de qué intento o evento salió la consulta.

**Assistance**: `id`, `user_id`, `attempt_id`, `source_event_id`, `lab_key`, `feature`, `context`,
`prompt`, `generated_text`, `model_name`, `model_version`, `latency_ms`, `occurred_at`, `created_at`.

- `context`: datos **verificables** del motor matemático (operación, resultado esperado y obtenido, concepto).
- `generated_text`: **solo** el texto que redactó el modelo. Así se cumple ONNX-05: el resultado
  matemático y el texto generado nunca se mezclan.
- `source_event_id`: el evento (por ejemplo, un `error`) que originó la consulta (ONNX-04).

### `POST /assistances` — cualquier rol autenticado

```json
{
  "feature": "explicacion_error",
  "lab_key": "logica",
  "attempt_id": 12,
  "source_event_id": 340,
  "context": { "operacion": "evaluar", "esperado": "expresión válida", "obtenido": "(p AND q" },
  "prompt": "Explica brevemente el error...",
  "generated_text": "Falta cerrar un paréntesis después de q.",
  "model_name": "limd-tutor",
  "model_version": "1.0-int8",
  "latency_ms": 180
}
```

- **201** Assistance. También registra un evento `asistencia`.
- **403**: el intento o evento no es del usuario. **422**: el evento de origen pertenece a otro intento,
  o `feature` no es válido.

### `GET /assistances`

Parámetros: `?student_id=&attempt_id=&feature=&lab_key=&since=&limit=&offset=`. Alcance igual que en eventos.

---

## 9. Métricas (RF-08, RF-09)

Todas se calculan **solo con intentos y eventos guardados** (protocolo, sección 8).

**AttemptStats**: `attempts_total`, `submitted`, `in_progress`, `avg_score_pct`, `success_rate_pct`,
`total_errors`, `total_time_seconds`, `avg_time_seconds`. Los porcentajes van de 0 a 100 y son `null`
si no hay datos.

### `GET /metrics/students/{id}` — admin, docente del estudiante, o el propio estudiante

Parámetros: `?group_id=&period_id=`.

```json
{
  "student_id": 5, "full_name": "Ana Martínez",
  "stats": { "attempts_total": 2, "submitted": 2, "in_progress": 0, "avg_score_pct": 60.0,
             "success_rate_pct": 50.0, "total_errors": 4, "total_time_seconds": 540, "avg_time_seconds": 270.0 },
  "progress_pct": 50.0, "activities_completed": 1, "activities_expected": 2,
  "accesos": 7, "sessions": 3, "session_time_seconds": 2710,
  "last_activity_at": "2026-12-02T21:14:03Z",
  "events_by_type": { "practica_inicio": 2, "envio": 2, "operacion": 15 },
  "interactions": 31,
  "by_lab": [ { "lab_key": "logica", "attempts": 2, "submitted": 2, "avg_score_pct": 60.0 } ]
}
```

- `progress_pct`: actividades con al menos un envío ÷ actividades asignadas.
- `sessions` y `session_time_seconds`: cada `sesion_inicio` se empareja con el siguiente `sesion_fin`.
  Las sesiones sin cierre no suman tiempo.
- `events_by_type`: eventos ligados a los intentos de las asignaciones consultadas.
- `interactions`: operaciones, ejecuciones y errores del estudiante en los laboratorios, **con o sin
  práctica** (los eventos sin `attempt_id` son la exploración libre).
- 403: estudiante ajeno o docente que no le da clase.

### `GET /metrics/groups/{id}` — admin y docente del grupo

Devuelve `group_id`, `group_name`, `students_count`, `stats`, `avg_attempts_per_student`,
`progress_pct`, `students[]` (`student_id`, `full_name`, `stats`, `progress_pct`), `by_lab[]` y
`by_assignment[]` (`assignment_id`, `practice_title`, `due_date`, `completion_pct`, `avg_score_pct`).

### `GET /metrics/periods/{id}` — admin (todos los grupos) y docente (solo los suyos)

Devuelve `period_id`, `period_name`, `groups_count`, `students_count`, `stats`, `progress_pct`,
`groups[]` (`group_id`, `group_name`, `teacher_id`, `students_count`, `stats`, `progress_pct`) y `by_lab[]`.
404 si el periodo no existe.

---

## 10. Sistema y configuración

`GET /health` → `{ "status": "ok" }` (público, sin base de datos).

### `GET /settings` — solo `admin`

Devuelve `pass_ratio` (fracción del puntaje máximo para considerar un intento exitoso; `0.6` = 60 %),
`default_pass_ratio` (el `PASS_RATIO` del `.env`, que se usa mientras nadie lo cambie) y `updated_at`
(nulo si nunca se ha modificado).

### `PATCH /settings` — solo `admin`

Cuerpo: `{ "pass_ratio": 0.7 }`, mayor que 0 y hasta 1 (422 en otro caso). Aplica a los intentos que se
envíen **a partir de ese momento**; los intentos ya enviados conservan su resultado.

---

## 11. Flujo típico de una práctica (web y escritorio)

1. `POST /auth/login` → guardar `access_token`.
2. `POST /events` con `sesion_inicio`.
3. `GET /assignments` → elegir asignación y actividad.
4. `POST /attempts/start` → `attempt.id`.
5. Mientras se trabaja: `POST /events/batch` con `operacion` (cambios en el laboratorio), todos con `attempt_id`.
   «Comprobar»: `POST /attempts/{id}/check` con `answer`. Si se pide ayuda al modelo: `POST /assistances`
   con `source_event_id` del error.
6. `POST /attempts/{id}/submit` con `answer`. El servidor califica y devuelve el intento con `score`.
7. `POST /events` con `sesion_fin`.
