#!/usr/bin/env python3
import heapq
import math
import random
from typing import List, Tuple, Set, Optional

Pos = Tuple[int, int]


class Cuadricula:
    def __init__(self, filas: int, columnas: int, ocupadas: Optional[Set[Pos]] = None):
        self.filas = filas
        self.columnas = columnas
        self.ocupadas = set(ocupadas) if ocupadas else set()

    def dentro_limites(self, p: Pos) -> bool:
        r, c = p
        return 0 <= r < self.filas and 0 <= c < self.columnas

    def esta_libre(self, p: Pos) -> bool:
        return self.dentro_limites(p) and (p not in self.ocupadas)

    def vecinos(self, p: Pos) -> List[Pos]:
        r, c = p
        resultados: List[Pos] = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            q = (r + dr, c + dc)
            if self.esta_libre(q):
                resultados.append(q)

        for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
            q = (r + dr, c + dc)
            ort1 = (r + dr, c)
            ort2 = (r, c + dc)
            if self.esta_libre(q) and self.esta_libre(ort1) and self.esta_libre(ort2):
                resultados.append(q)

        return resultados

    def heuristica(self, a: Pos, b: Pos) -> float:
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

    def costo(self, a: Pos, b: Pos) -> float:
        if a[0] != b[0] and a[1] != b[1]:
            return math.sqrt(2)
        return 1.0

    def encontrar_camino(self, inicio: Pos, objetivo: Pos) -> Optional[List[Pos]]:
        if not self.esta_libre(inicio) or not self.esta_libre(objetivo):
            return None
        if inicio == objetivo:
            return [inicio]

        frontier = []
        heapq.heappush(frontier, (0, inicio))
        vino_de = {inicio: None}
        costo_hasta = {inicio: 0.0}

        while frontier:
            _, actual = heapq.heappop(frontier)
            if actual == objetivo:
                break

            for sig in self.vecinos(actual):
                nuevo_costo = costo_hasta[actual] + self.costo(actual, sig)
                if sig not in costo_hasta or nuevo_costo < costo_hasta[sig]:
                    costo_hasta[sig] = nuevo_costo
                    prioridad = nuevo_costo + self.heuristica(sig, objetivo)
                    heapq.heappush(frontier, (prioridad, sig))
                    vino_de[sig] = actual

        if objetivo not in vino_de:
            return None

        camino: List[Pos] = []
        cur = objetivo
        while cur is not None:
            camino.append(cur)
            cur = vino_de[cur]
        camino.reverse()
        return camino


def render_ascii(filas: int, columnas: int, ocupadas: Set[Pos], inicio: Pos, objetivo: Pos, camino: Optional[List[Pos]] = None) -> str:
    path_set = set(camino) if camino else set()
    lineas = []
    for r in range(filas):
        row = []
        for c in range(columnas):
            p = (r, c)
            if p == inicio:
                row.append('S')
            elif p == objetivo:
                row.append('G')
            elif p in path_set and p != inicio and p != objetivo:
                row.append('*')
            elif p in ocupadas:
                row.append('#')
            else:
                row.append('.')
        lineas.append(''.join(row))
    return '\n'.join(lineas)


def generar_obstaculos(filas: int, columnas: int, n: int, excluidos: Set[Pos], semilla: Optional[int] = None) -> Set[Pos]:
    if semilla is not None:
        random.seed(semilla)
    todas = [(r, c) for r in range(filas) for c in range(columnas) if (r, c) not in excluidos]
    n = min(n, len(todas))
    return set(random.sample(todas, n))
