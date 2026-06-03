# =============================================================================
# MÓDULO 3 — TEORÍA DE GRAFOS
# =============================================================================
#
# Modela la red vial de Cartagena como un grafo ponderado no dirigido.
#
# Contenido:
#   - Construcción del grafo (lista de adyacencia + matriz de adyacencia)
#   - Dijkstra: camino mínimo entre dos barrios
#   - Detección de ciclos (DFS)
#   - Coloreado del grafo (algoritmo greedy)
#   - Verificación de conectividad (BFS)
#   - Grado de nodos, nodos hoja y hub principal
# =============================================================================

import heapq
from src.datos import BARRIOS, ARISTAS, BARRIO_ID

SEP      = "=" * 64
SEP_FINO = "-" * 64
INF      = float('inf')


class GrafoTransporte:
    """Grafo ponderado no dirigido que representa la red vial de Cartagena."""

    def __init__(self):
        self.nodos     = list(BARRIOS)
        self.adyacencia = {nodo: {} for nodo in self.nodos}
        self.aristas    = []

        for (origen, destino, peso) in ARISTAS:
            self.adyacencia[origen][destino] = peso
            self.adyacencia[destino][origen] = peso
            self.aristas.append((origen, destino, peso))

    # ------------------------------------------------------------------
    # INFORMACIÓN BÁSICA DEL GRAFO
    # ------------------------------------------------------------------

    def grado(self, nodo):
        return len(self.adyacencia[nodo])

    def vecinos(self, nodo):
        return list(self.adyacencia[nodo].keys())

    def hub_principal(self):
        """Retorna el nodo con mayor grado."""
        return max(self.nodos, key=lambda n: self.grado(n))

    def nodos_hoja(self):
        """Nodos con grado 1."""
        return [n for n in self.nodos if self.grado(n) == 1]

    # ------------------------------------------------------------------
    # DIJKSTRA — CAMINO MÍNIMO
    # ------------------------------------------------------------------

    def dijkstra(self, origen):
        """
        Algoritmo de Dijkstra desde un nodo origen.
        Retorna:
            distancias : dict nodo → distancia mínima desde origen
            previo     : dict nodo → nodo anterior en el camino mínimo
        """
        distancias = {n: INF for n in self.nodos}  # distancia mínima conocida a cada nodo
        previo     = {n: None for n in self.nodos}  # nodo anterior en el camino óptimo
        distancias[origen] = 0

        cola = [(0, origen)]   # min-heap: (distancia_acumulada, nodo)
        visitados = set()

        while cola:
            dist_actual, nodo_actual = heapq.heappop(cola)

            # Si ya fue procesado con una distancia menor, ignorar esta entrada
            if nodo_actual in visitados:
                continue
            visitados.add(nodo_actual)

            for vecino, peso in self.adyacencia[nodo_actual].items():
                nueva_dist = dist_actual + peso
                # Relajación: actualizar solo si encontramos un camino más corto
                if nueva_dist < distancias[vecino]:
                    distancias[vecino] = nueva_dist
                    previo[vecino]     = nodo_actual
                    heapq.heappush(cola, (nueva_dist, vecino))

        return distancias, previo

    def camino_minimo(self, origen, destino):
        """Retorna (camino, distancia_total) entre origen y destino."""
        distancias, previo = self.dijkstra(origen)

        if distancias[destino] == INF:
            return [], INF

        camino = []
        actual = destino
        while actual is not None:
            camino.append(actual)
            actual = previo[actual]
        camino.reverse()

        return camino, distancias[destino]

    # ------------------------------------------------------------------
    # DETECCIÓN DE CICLOS (DFS)
    # ------------------------------------------------------------------

    def tiene_ciclo(self):
        """
        Detecta si el grafo contiene al menos un ciclo.
        Usa DFS. En un grafo no dirigido, un ciclo existe si durante
        el DFS se visita un vecino ya visitado que no es el padre.
        """
        visitados = set()

        def dfs(nodo, padre):
            visitados.add(nodo)
            for vecino in self.adyacencia[nodo]:
                if vecino not in visitados:
                    if dfs(vecino, nodo):
                        return True
                elif vecino != padre:
                    # Vecino ya visitado que no es el padre directo → ciclo detectado
                    return True
            return False

        for nodo in self.nodos:
            if nodo not in visitados:
                if dfs(nodo, None):
                    return True
        return False

    def encontrar_ciclos(self):
        """Retorna una lista de ciclos encontrados (máximo 3)."""
        ciclos    = []
        visitados = set()

        def dfs(nodo, padre, camino):
            visitados.add(nodo)
            for vecino in self.adyacencia[nodo]:
                if vecino not in visitados:
                    dfs(vecino, nodo, camino + [vecino])
                elif vecino != padre and vecino in camino:
                    idx = camino.index(vecino)
                    ciclo = camino[idx:] + [vecino]
                    if len(ciclos) < 3:
                        ciclos.append(ciclo)

        for nodo in self.nodos:
            if nodo not in visitados:
                dfs(nodo, None, [nodo])

        return ciclos

    # ------------------------------------------------------------------
    # COLOREADO GREEDY
    # ------------------------------------------------------------------

    def colorear(self):
        """
        Asigna colores a los nodos de forma que nodos adyacentes
        tengan colores distintos (algoritmo greedy).
        Retorna dict nodo → color (entero).
        """
        colores = {}
        for nodo in self.nodos:
            # Reúne los colores ya usados por los vecinos ya coloreados
            colores_vecinos = {colores[v] for v in self.adyacencia[nodo] if v in colores}
            # Asigna el número entero más pequeño que no esté en uso
            color = 0
            while color in colores_vecinos:
                color += 1
            colores[nodo] = color
        return colores

    def numero_cromatico_aprox(self):
        """Número cromático aproximado (resultado del greedy)."""
        colores = self.colorear()
        return max(colores.values()) + 1

    # ------------------------------------------------------------------
    # CONECTIVIDAD (BFS)
    # ------------------------------------------------------------------

    def es_conexo(self):
        """Verifica que todos los nodos sean alcanzables desde el primero."""
        visitados = set()
        cola      = [self.nodos[0]]
        while cola:
            nodo = cola.pop(0)
            if nodo not in visitados:
                visitados.add(nodo)
                cola.extend(v for v in self.adyacencia[nodo] if v not in visitados)
        return len(visitados) == len(self.nodos)

    # ------------------------------------------------------------------
    # MATRIZ DE ADYACENCIA
    # ------------------------------------------------------------------

    def matriz_adyacencia(self):
        n  = len(self.nodos)
        M  = [[0.0] * n for _ in range(n)]
        idx = {nodo: i for i, nodo in enumerate(self.nodos)}
        for (o, d, w) in self.aristas:
            M[idx[o]][idx[d]] = w
            M[idx[d]][idx[o]] = w
        return M

    # ------------------------------------------------------------------
    # VISUALIZACIÓN
    # ------------------------------------------------------------------

    def mostrar_info_basica(self):
        print(f"\n{SEP}")
        print("  GRAFO — Red Vial de Cartagena")
        print(SEP)
        print(f"  Nodos (barrios)  : {len(self.nodos)}")
        print(f"  Aristas (vías)   : {len(self.aristas)}")
        print(f"  Grafo conexo     : {'Sí ✓' if self.es_conexo() else 'No ✗'}")
        print(f"  Contiene ciclos  : {'Sí' if self.tiene_ciclo() else 'No'}")
        print(f"  Núm. cromático ≈ : {self.numero_cromatico_aprox()} colores")
        print()
        hub = self.hub_principal()
        print(f"  Hub principal    : {hub} (grado {self.grado(hub)})")
        hojas = self.nodos_hoja()
        print(f"  Nodos hoja       : {hojas}")
        print()
        print(f"  {'Barrio':<22} {'Grado':>6}  Vecinos")
        print(f"  {SEP_FINO}")
        for nodo in self.nodos:
            vecs = ", ".join(self.vecinos(nodo))
            print(f"  {nodo:<22} {self.grado(nodo):>6}  {vecs}")
        print(SEP)

    def mostrar_matriz(self):
        print(f"\n{SEP}")
        print("  MATRIZ DE ADYACENCIA (km)")
        print(SEP)
        M    = self.matriz_adyacencia()
        abr  = [n[:6] for n in self.nodos]
        enc  = "  " + " " * 8 + "  ".join(f"{a:>6}" for a in abr)
        print(enc)
        print(f"  {SEP_FINO}")
        for i, fila in enumerate(M):
            vals = "  ".join(f"{v:>6.1f}" if v > 0 else f"{'—':>6}" for v in fila)
            print(f"  {abr[i]:>6}  {vals}")
        print(SEP)

    def mostrar_dijkstra(self, origen, destino):
        print(f"\n{SEP}")
        print(f"  DIJKSTRA — Camino mínimo")
        print(f"  Origen  : {origen}")
        print(f"  Destino : {destino}")
        print(SEP)

        distancias, previo = self.dijkstra(origen)
        camino, total      = self.camino_minimo(origen, destino)

        print(f"\n  Distancias desde '{origen}':")
        print(f"  {'Barrio':<22} {'Dist (km)':>10}")
        print(f"  {SEP_FINO}")
        for nodo in self.nodos:
            d = distancias[nodo]
            marca = " ← DESTINO" if nodo == destino else ""
            print(f"  {nodo:<22} {d:>10.1f}{marca}")

        print(f"\n  Camino mínimo encontrado:")
        print(f"  {' → '.join(camino)}")
        print(f"  Distancia total: {total:.1f} km")
        print(SEP)

    def mostrar_dijkstra_todos(self, origen):
        print(f"\n{SEP}")
        print(f"  DIJKSTRA — Todas las rutas desde '{origen}'")
        print(SEP)
        distancias, previo = self.dijkstra(origen)
        for destino in self.nodos:
            if destino == origen:
                continue
            camino, total = self.camino_minimo(origen, destino)
            ruta = " → ".join(camino)
            print(f"  → {destino:<22} {total:>5.1f} km  |  {ruta}")
        print(SEP)

    def mostrar_ciclos(self):
        print(f"\n{SEP}")
        print("  CICLOS EN EL GRAFO")
        print(SEP)
        ciclos = self.encontrar_ciclos()
        if ciclos:
            for i, ciclo in enumerate(ciclos, 1):
                print(f"  Ciclo {i}: {' → '.join(ciclo)}")
        else:
            print("  No se detectaron ciclos.")
        print(SEP)

    def mostrar_coloreado(self):
        print(f"\n{SEP}")
        print("  COLOREADO DEL GRAFO (greedy)")
        print(f"  Nodos adyacentes no comparten color.")
        print(SEP)
        NOMBRES_COLORES = ["Rojo", "Azul", "Verde", "Amarillo", "Naranja"]
        colores = self.colorear()
        for nodo, color in colores.items():
            nombre_color = NOMBRES_COLORES[color] if color < len(NOMBRES_COLORES) else str(color)
            print(f"  {nodo:<22} → Color {color} ({nombre_color})")
        print(f"\n  Colores usados: {max(colores.values()) + 1}")
        print(SEP)

    def mostrar_todo(self):
        self.mostrar_info_basica()
        self.mostrar_matriz()
        self.mostrar_dijkstra("Centro Histórico", "El Campestre")
        self.mostrar_dijkstra_todos("Centro Histórico")
        self.mostrar_ciclos()
        self.mostrar_coloreado()


# =============================================================================
# PRUEBA DIRECTA
# =============================================================================
if __name__ == '__main__':
    g = GrafoTransporte()
    g.mostrar_todo()
