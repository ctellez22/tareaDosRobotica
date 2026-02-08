#!/usr/bin/env python3
"""Lógica para planificación de ruta en una cuadrícula discreta.

Incluye: generación de obstáculos, A* (con regla de diagonales), y render ASCII.
Ejecutar como script para una demo por consola.
"""
import heapq
import math
import random
from typing import List, Tuple, Set, Optional

Pos = Tuple[int, int]


class Cuadricula:
    """Representa una cuadrícula discreta con celdas ocupadas."""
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
        """Retorna vecinos 4-ortogonales y diagonales con la restricción indicada.

        Las diagonales se permiten sólo si la celda diagonal está libre y ambos
        ortogonales comunes también están libres.
        """
        r, c = p
        resultados: List[Pos] = []
        # 4 vecinos ortogonales
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            q = (r + dr, c + dc)
            if self.esta_libre(q):
                resultados.append(q)

        # diagonales con restricción
        for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
            q = (r + dr, c + dc)
            ort1 = (r + dr, c)
            ort2 = (r, c + dc)
            if self.esta_libre(q) and self.esta_libre(ort1) and self.esta_libre(ort2):
                resultados.append(q)

        return resultados

    def heuristica(self, a: Pos, b: Pos) -> float:
        # Chebyshev: admisible para 8-conectividad
        return max(abs(a[0] - b[0]), abs(a[1] - b[1]))

    def costo(self, a: Pos, b: Pos) -> float:
        # costo 1 para ortogonal, sqrt(2) para diagonal
        if a[0] != b[0] and a[1] != b[1]:
            return math.sqrt(2)
        return 1.0

    def encontrar_camino(self, inicio: Pos, objetivo: Pos) -> Optional[List[Pos]]:
        """A* que devuelve la lista de posiciones desde inicio hasta objetivo o None."""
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

        # reconstruir camino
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
    """Genera N posiciones ocupadas aleatorias (excluye posiciones en 'excluidos')."""
    if semilla is not None:
        random.seed(semilla)
    todas = [(r, c) for r in range(filas) for c in range(columnas) if (r, c) not in excluidos]
    n = min(n, len(todas))
    return set(random.sample(todas, n))


def demo():
    # demo por consola
    filas, columnas = 10, 15
    inicio = (0, 0)
    objetivo = (9, 14)
    n = 30
    ocupadas = generar_obstaculos(filas, columnas, n, {inicio, objetivo})
    cuad = Cuadricula(filas, columnas, ocupadas)
    print('Estado inicial:')
    print(render_ascii(filas, columnas, ocupadas, inicio, objetivo))
    camino = cuad.encontrar_camino(inicio, objetivo)
    if camino is None:
        print('\nNo existe solución')
    else:
        print('\nCamino ({}):'.format(len(camino)))
        print(camino)
        print('\nEstado final:')
        print(render_ascii(filas, columnas, ocupadas, inicio, objetivo, camino))


if __name__ == '__main__':
    demo()
