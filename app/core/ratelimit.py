"""Límite de intentos de login fallidos (protección contra fuerza bruta).

Cuenta los fallos por correo y por IP dentro de una ventana de tiempo. Al llegar al máximo,
`/auth/login` responde 429 con `Retry-After` hasta que la ventana expire. Un login correcto
limpia los fallos de ese correo.

Se guarda en memoria del proceso: suficiente para una sola instancia de la API. Con varias
instancias, habría que moverlo a Redis o a la base de datos.
"""
import threading
import time
from collections import defaultdict, deque


class LoginLimiter:
    def __init__(self, max_failures: int, window_seconds: int):
        self.max_failures = max_failures
        self.window = window_seconds
        self._fails: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def _prune(self, key: str, now: float) -> deque:
        q = self._fails[key]
        while q and now - q[0] >= self.window:
            q.popleft()
        if not q:
            self._fails.pop(key, None)
        return q

    def retry_after(self, *keys: str) -> int:
        """Segundos que faltan para poder reintentar (0 si no está bloqueado)."""
        now = time.monotonic()
        wait = 0
        with self._lock:
            for k in keys:
                q = self._prune(k, now)
                if len(q) >= self.max_failures:
                    wait = max(wait, int(self.window - (now - q[0])) + 1)
        return wait

    def fail(self, *keys: str) -> None:
        now = time.monotonic()
        with self._lock:
            for k in keys:
                self._prune(k, now)
                self._fails[k].append(now)

    def success(self, key: str) -> None:
        with self._lock:
            self._fails.pop(key, None)

    def reset(self) -> None:
        with self._lock:
            self._fails.clear()
