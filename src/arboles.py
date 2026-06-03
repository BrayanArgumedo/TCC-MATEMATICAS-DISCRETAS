# =============================================================================
# MÓDULO 4 — ÁRBOLES Y ESTRUCTURAS JERÁRQUICAS
# =============================================================================
#
# Aplica estructuras de árbol al problema de transporte en Cartagena.
#
# Contenido:
#   - Árbol Binario de Búsqueda (ABB) — inserción, búsqueda, recorridos
#   - Árbol de Expansión Mínima (MST) — algoritmo de Kruskal con Union-Find
#   - Visualización ASCII de ambas estructuras
# =============================================================================

from src.datos import BARRIOS, ARISTAS, BARRIO_ID, ID_BARRIO

SEP      = "=" * 64
SEP_FINO = "-" * 64


# =============================================================================
# ÁRBOL BINARIO DE BÚSQUEDA
# =============================================================================

class _Nodo:
    def __init__(self, clave, barrio):
        self.clave   = clave    # ID numérico del barrio
        self.barrio  = barrio   # nombre del barrio
        self.izq     = None
        self.der     = None


class ArbolBinarioBusqueda:
    """
    ABB donde la clave es el ID del barrio (1–10).
    Permite búsqueda eficiente O(log n) promedio.
    """

    def __init__(self):
        self.raiz = None

    def insertar(self, clave, barrio):
        self.raiz = self._insertar(self.raiz, clave, barrio)

    def _insertar(self, nodo, clave, barrio):
        if nodo is None:
            return _Nodo(clave, barrio)  # posición encontrada, crear hoja
        if clave < nodo.clave:
            nodo.izq = self._insertar(nodo.izq, clave, barrio)  # bajar a la izquierda
        elif clave > nodo.clave:
            nodo.der = self._insertar(nodo.der, clave, barrio)  # bajar a la derecha
        return nodo

    def buscar(self, clave):
        """Retorna el barrio si existe, None si no."""
        return self._buscar(self.raiz, clave)

    def _buscar(self, nodo, clave):
        if nodo is None:
            return None
        if clave == nodo.clave:
            return nodo.barrio
        if clave < nodo.clave:
            return self._buscar(nodo.izq, clave)
        return self._buscar(nodo.der, clave)

    def altura(self):
        return self._altura(self.raiz)

    def _altura(self, nodo):
        if nodo is None:
            return 0
        return 1 + max(self._altura(nodo.izq), self._altura(nodo.der))

    # Recorridos
    def inorden(self):
        resultado = []
        self._inorden(self.raiz, resultado)
        return resultado

    def _inorden(self, nodo, res):
        if nodo:
            self._inorden(nodo.izq, res)
            res.append((nodo.clave, nodo.barrio))
            self._inorden(nodo.der, res)

    def preorden(self):
        resultado = []
        self._preorden(self.raiz, resultado)
        return resultado

    def _preorden(self, nodo, res):
        if nodo:
            res.append((nodo.clave, nodo.barrio))
            self._preorden(nodo.izq, res)
            self._preorden(nodo.der, res)

    def postorden(self):
        resultado = []
        self._postorden(self.raiz, resultado)
        return resultado

    def _postorden(self, nodo, res):
        if nodo:
            self._postorden(nodo.izq, res)
            self._postorden(nodo.der, res)
            res.append((nodo.clave, nodo.barrio))

    def _imprimir_ascii(self, nodo, prefijo="", es_izquierdo=True):
        """Genera representación ASCII del árbol."""
        lineas = []
        if nodo is not None:
            conector = "└── " if es_izquierdo else "┌── "
            lineas.append(prefijo + conector + f"[{nodo.clave}] {nodo.barrio}")
            extension = "    " if es_izquierdo else "│   "
            if nodo.izq or nodo.der:
                if nodo.der:
                    lineas += self._imprimir_ascii(nodo.der, prefijo + extension, False)
                if nodo.izq:
                    lineas += self._imprimir_ascii(nodo.izq, prefijo + extension, True)
        return lineas

    def mostrar(self):
        print(f"\n{SEP}")
        print("  ÁRBOL BINARIO DE BÚSQUEDA — Barrios de Cartagena")
        print(f"  Altura: {self.altura()}  |  Nodos: {len(self.inorden())}")
        print(SEP)

        if self.raiz:
            print(f"  Raíz: [{self.raiz.clave}] {self.raiz.barrio}\n")
            lineas = self._imprimir_ascii(self.raiz, "  ", True)
            for linea in lineas:
                print(linea)

        print()
        inord = self.inorden()
        print(f"  Recorrido INORDEN   (ordenado): {[b for _, b in inord]}")
        pre   = self.preorden()
        print(f"  Recorrido PREORDEN  (raíz 1°) : {[b for _, b in pre]}")
        post  = self.postorden()
        print(f"  Recorrido POSTORDEN (raíz últ.): {[b for _, b in post]}")
        print(SEP)

    def mostrar_busqueda(self, clave):
        print(f"\n  Búsqueda de clave {clave}: ", end="")
        resultado = self.buscar(clave)
        if resultado:
            print(f"Encontrado → '{resultado}' ✓")
        else:
            print(f"No encontrado ✗")


# =============================================================================
# ÁRBOL DE EXPANSIÓN MÍNIMA — KRUSKAL
# =============================================================================

class _UnionFind:
    """Estructura Union-Find (Disjoint Set Union) para Kruskal."""

    def __init__(self, elementos):
        self.padre = {e: e for e in elementos}
        self.rango = {e: 0 for e in elementos}

    def encontrar(self, x):
        if self.padre[x] != x:
            # Compresión de camino: aplana el árbol para futuras búsquedas más rápidas
            self.padre[x] = self.encontrar(self.padre[x])
        return self.padre[x]

    def unir(self, x, y):
        rx, ry = self.encontrar(x), self.encontrar(y)
        if rx == ry:
            return False    # misma componente → agregar esta arista crearía ciclo
        # Unión por rango: el árbol más bajo se cuelga del más alto
        if self.rango[rx] < self.rango[ry]:
            rx, ry = ry, rx
        self.padre[ry] = rx
        if self.rango[rx] == self.rango[ry]:
            self.rango[rx] += 1
        return True


class KruskalMST:
    """
    Algoritmo de Kruskal para árbol de expansión mínima.
    En el contexto del proyecto: red de infraestructura mínima que
    conecta todos los barrios de Cartagena con el menor costo total.
    """

    def __init__(self, nodos, aristas):
        self.nodos   = nodos
        self.aristas = aristas   # lista de (origen, destino, peso)

    def ejecutar(self):
        """Retorna (aristas_mst, costo_total, pasos) con el detalle de cada decisión."""
        # Kruskal procesa siempre la arista de menor peso disponible
        aristas_ordenadas = sorted(self.aristas, key=lambda a: a[2])
        uf     = _UnionFind(self.nodos)
        mst    = []
        pasos  = []
        costo  = 0.0

        for (origen, destino, peso) in aristas_ordenadas:
            aceptada = uf.unir(origen, destino)
            pasos.append({
                "origen":   origen,
                "destino":  destino,
                "peso":     peso,
                "accion":   "AGREGAR" if aceptada else "IGNORAR (ciclo)",
            })
            if aceptada:
                mst.append((origen, destino, peso))
                costo += peso

        return mst, costo, pasos

    def mostrar(self):
        print(f"\n{SEP}")
        print("  ÁRBOL DE EXPANSIÓN MÍNIMA — Kruskal")
        print(f"  Red mínima que conecta todos los barrios de Cartagena")
        print(SEP)

        mst, costo, pasos = self.ejecutar()

        print(f"\n  Proceso de Kruskal (aristas ordenadas por peso):")
        print(f"  {'#':>3}  {'Origen':<22} {'Destino':<22} {'km':>5}  Decisión")
        print(f"  {SEP_FINO}")
        for i, p in enumerate(pasos, 1):
            print(f"  {i:>3}  {p['origen']:<22} {p['destino']:<22} "
                  f"{p['peso']:>5.1f}  {p['accion']}")

        print(f"\n  Árbol de Expansión Mínima resultante:")
        print(f"  {'Arista':<48} {'km':>5}")
        print(f"  {SEP_FINO}")
        for (o, d, w) in mst:
            print(f"  {o} — {d:<{46 - len(o)}} {w:>5.1f}")
        print(f"  {SEP_FINO}")
        print(f"  Costo total del MST : {costo:.1f} km")
        print(f"  Aristas en el MST   : {len(mst)} (= nodos - 1 = {len(self.nodos) - 1})")
        print()
        print(f"  Interpretación: para conectar los {len(self.nodos)} barrios con")
        print(f"  infraestructura mínima se necesitan {costo:.1f} km de vías.")
        print(SEP)


# =============================================================================
# FUNCIÓN DE CONSTRUCCIÓN — usada por el simulador
# =============================================================================

def construir_abb():
    """Construye el ABB con los barrios de Cartagena.
    Orden de inserción balanceado para evitar el árbol degenerado (lista enlazada)
    que resultaría de insertar claves 1..10 en orden ascendente.
    """
    abb = ArbolBinarioBusqueda()
    orden_balanceado = [5, 3, 8, 2, 4, 6, 9, 1, 7, 10]
    for clave in orden_balanceado:
        abb.insertar(clave, ID_BARRIO[clave])
    return abb

def construir_kruskal():
    return KruskalMST(BARRIOS, ARISTAS)


# =============================================================================
# PRUEBA DIRECTA
# =============================================================================
if __name__ == '__main__':
    abb = construir_abb()
    abb.mostrar()
    abb.mostrar_busqueda(5)
    abb.mostrar_busqueda(11)

    kruskal = construir_kruskal()
    kruskal.mostrar()
