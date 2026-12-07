"""Grafos: árboles, ciclos, Euler, camino mínimo y retos."""
from __future__ import annotations

import heapq
import re

from ..base import MAX_SET_INPUT, Grader, GradingError, Task, Verdict
from ..parsing import parse_set

_EDGE_RE = re.compile(r"^([^\s-]+)\s*-\s*([^:\s]+)(?::\s*(-?\d+(?:\.\d+)?))?$")


def parse_graph(answer: dict):
    V = parse_set(answer.get("vertices"))
    directed, weighted = bool(answer.get("directed")), bool(answer.get("weighted"))
    text = str(answer.get("edges") or "")
    if len(text) > MAX_SET_INPUT:
        raise GradingError(f"Las aristas admiten hasta {MAX_SET_INPUT} caracteres.")
    edges, seen = [], set()
    for raw in (x.strip() for x in text.split(",")):
        if not raw:
            continue
        m = _EDGE_RE.match(raw)
        if not m:
            raise GradingError(f"Arista no válida: {raw}. Usa A-B o A-B:3.")
        a, b = m.group(1), m.group(2)
        if a not in V or b not in V:
            raise GradingError(f"Los extremos de {raw} deben estar en la lista de vértices.")
        w = float(m.group(3)) if (weighted and m.group(3) is not None) else 1.0
        if w < 0:
            raise GradingError("Los pesos deben ser no negativos.")
        key = (a, b) if directed else tuple(sorted((a, b)))
        if key in seen:
            raise GradingError(f"La arista {a}-{b} está repetida.")
        seen.add(key)
        edges.append((a, b, w))
    return V, edges, directed


def _adjacency(V, edges, directed):
    adj = {v: [] for v in V}
    for a, b, w in edges:
        adj[a].append((b, w))
        if not directed and a != b:
            adj[b].append((a, w))
    return adj


def _connected(V, adj) -> bool:
    if not V:
        return False
    seen, stack = {V[0]}, [V[0]]
    while stack:
        for u, _ in adj[stack.pop()]:
            if u not in seen:
                seen.add(u)
                stack.append(u)
    return len(seen) == len(V)


def _shortest(adj, src, dst):
    dist, heap = {src: 0.0}, [(0.0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if u == dst:
            return d
        if d > dist.get(u, float("inf")):
            continue
        for v, w in adj[u]:
            if d + w < dist.get(v, float("inf")):
                dist[v] = d + w
                heapq.heappush(heap, (d + w, v))
    return None


GRAPH_TASKS = [
    Task("grafos.arbol_5", "Construye un grafo no dirigido y conexo con 5 vértices y exactamente 4 aristas.",
         {"kind": "tree", "n": 5}),
    Task("grafos.ciclo_4", "Construye un grafo no dirigido con 4 vértices en el que todos tengan grado 2 y sea conexo (un ciclo).",
         {"kind": "cycle", "n": 4}),
    Task("grafos.camino_5", "Con los vértices A, B, C y D, construye un grafo no dirigido ponderado, sin arista directa A-D, en el que el camino más corto de A a D cueste exactamente 5.",
         {"kind": "shortest", "V": ["A", "B", "C", "D"], "src": "A", "dst": "D", "cost": 5}),
    Task("grafos.euler", "Construye un grafo no dirigido y conexo con 4 vértices que tenga un camino de Euler pero no un circuito de Euler.",
         {"kind": "euler", "n": 4}),
]


def check_graphs(task: Task, answer: dict) -> Verdict:
    try:
        V, E, directed = parse_graph(answer)
    except GradingError as e:
        return Verdict(False, 0, str(e))
    sp = task.spec
    if directed:
        return Verdict(False, 0, "El grafo debe ser no dirigido: desactiva la opción «dirigido».")
    adj = _adjacency(V, E, directed)
    deg = {v: sum(2 if (a == b == v) else (1 if v in (a, b) else 0) for a, b, _ in E) for v in V}
    info = {"vertices": len(V), "aristas": len(E), "conexo": _connected(V, adj)}
    kind = sp["kind"]
    if kind == "tree":
        ok = len(V) == sp["n"] and len(E) == sp["n"] - 1 and info["conexo"]
    elif kind == "cycle":
        ok = len(V) == sp["n"] and info["conexo"] and all(d == 2 for d in deg.values())
    elif kind == "euler":
        odd = sum(1 for d in deg.values() if d % 2)
        info["impares"] = odd
        ok = len(V) == sp["n"] and info["conexo"] and odd == 2
    else:  # shortest
        if sorted(V) != sorted(sp["V"]):
            return Verdict(False, 0, "Usa exactamente los vértices " + ", ".join(sp["V"]) + ".")
        if any({a, b} == {sp["src"], sp["dst"]} for a, b, _ in E):
            return Verdict(False, 0, f"No puede haber arista directa {sp['src']}-{sp['dst']}.")
        cost = _shortest(adj, sp["src"], sp["dst"])
        info["costo"] = cost
        ok = cost is not None and abs(cost - sp["cost"]) < 1e-9
    if not ok:
        return Verdict(False, 0, "Aún no cumple. Tu grafo: " + ", ".join(f"{k}={v}" for k, v in info.items()) + ".", info)
    return Verdict(True, 1, "¡Correcto! El grafo cumple lo pedido.", info)


GRADER = Grader(GRAPH_TASKS, check_graphs)
