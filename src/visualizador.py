# =============================================================================
# MÓDULO 6 — VISUALIZADOR DE DIAGRAMAS
# =============================================================================
#
# Genera imágenes PNG de las estructuras del proyecto usando matplotlib
# y networkx. Los archivos se guardan en la carpeta /diagramas/.
#
# Diagramas generados:
#   1. grafo_red_vial.png     — Red completa, nodos coloreados por zona
#   2. grafo_dijkstra.png     — Ruta mínima resaltada sobre el grafo
#   3. arbol_mst_kruskal.png  — Árbol de expansión mínima (Kruskal)
#   4. arbol_abb.png          — Árbol Binario de Búsqueda
# =============================================================================

import os
import networkx as nx
import matplotlib
matplotlib.use('Agg')   # backend sin pantalla (genera archivos sin abrir ventana)
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from src.datos import BARRIOS, ARISTAS, ZONAS, BARRIO_ZONA
from src.teoria_grafos import GrafoTransporte
from src.arboles import construir_abb, construir_kruskal

# Carpeta de salida
CARPETA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "diagramas")

SEP = "=" * 64

# ---------------------------------------------------------------------------
# PALETA DE COLORES POR ZONA
# ---------------------------------------------------------------------------
COLOR_ZONA = {
    "Zona Histórica": "#E74C3C",   # rojo
    "Zona Norte":     "#2980B9",   # azul
    "Zona Centro":    "#8E44AD",   # morado
    "Zona Sur":       "#27AE60",   # verde
}

FONDO        = "#F8F9FA"
COLOR_ARISTA = "#7F8C8D"
COLOR_PESO   = "#2C3E50"

# Abreviaciones para etiquetas dentro de nodos del ABB
ABB_ABREV = {
    "Centro Histórico": "C.Histórico",
    "Bocagrande":       "Bocagrande",
    "Castillogrande":   "Castillogr.",
    "Manga":            "Manga",
    "Pie de la Popa":   "Pie Popa",
    "Crespo":           "Crespo",
    "El Bosque":        "Bosque",
    "Ternera":          "Ternera",
    "El Campestre":     "Campestre",
    "La Boquilla":      "La Boquilla",
}


def _preparar_carpeta():
    os.makedirs(CARPETA, exist_ok=True)


def _guardar(fig, nombre_archivo):
    ruta = os.path.join(CARPETA, nombre_archivo)
    fig.savefig(ruta, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  Guardado: diagramas/{nombre_archivo}")
    return ruta


# ---------------------------------------------------------------------------
# POSICIONES GEOGRÁFICAS APROXIMADAS DE LOS BARRIOS
# Coordenadas (x, y) calibradas para reflejar la disposición real de Cartagena
# ---------------------------------------------------------------------------
POSICIONES = {
    "Centro Histórico": (0.50, 0.55),
    "Bocagrande":       (0.28, 0.62),
    "Castillogrande":   (0.14, 0.62),
    "Manga":            (0.50, 0.72),
    "Pie de la Popa":   (0.62, 0.68),
    "Crespo":           (0.68, 0.55),
    "El Bosque":        (0.45, 0.34),
    "Ternera":          (0.62, 0.28),
    "El Campestre":     (0.55, 0.14),
    "La Boquilla":      (0.82, 0.55),
}


def _construir_nx_grafo():
    """Construye el grafo NetworkX con los datos reales."""
    G = nx.Graph()
    G.add_nodes_from(BARRIOS)
    for (o, d, w) in ARISTAS:
        G.add_edge(o, d, weight=w)
    return G


def _colores_nodos(G):
    return [COLOR_ZONA[BARRIO_ZONA[n]] for n in G.nodes()]


def _dibujar_etiquetas(ax, pos, G):
    """Dibuja los nombres de los barrios FUERA de los nodos (encima, con fondo blanco)."""
    for nodo in G.nodes():
        x, y = pos[nodo]
        ax.annotate(
            nodo,
            xy=(x, y),
            xytext=(0, 13),                 # 13 puntos por encima del centro del nodo
            textcoords='offset points',
            ha='center', va='bottom',
            fontsize=7.5, fontweight='bold', color='#1A1A2E',
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.88)
        )


# =============================================================================
# DIAGRAMA 1 — RED VIAL COMPLETA
# =============================================================================

def generar_grafo_red_vial():
    """Grafo completo con nodos coloreados por zona y pesos en aristas."""
    _preparar_carpeta()
    G   = _construir_nx_grafo()
    pos = POSICIONES

    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor(FONDO)
    ax.set_facecolor(FONDO)
    ax.axis("off")

    # Aristas
    nx.draw_networkx_edges(G, pos, ax=ax,
                           edge_color=COLOR_ARISTA, width=2.0, alpha=0.7)

    # Etiquetas de peso en aristas
    pesos = nx.get_edge_attributes(G, "weight")
    nx.draw_networkx_edge_labels(G, pos, edge_labels=pesos, ax=ax,
                                 font_size=8, font_color=COLOR_PESO,
                                 bbox=dict(boxstyle="round,pad=0.2",
                                           fc="white", ec="none", alpha=0.8))

    # Nodos
    nx.draw_networkx_nodes(G, pos, ax=ax,
                           node_color=_colores_nodos(G),
                           node_size=900, alpha=0.95)

    _dibujar_etiquetas(ax, pos, G)

    # Leyenda de zonas
    leyenda = [mpatches.Patch(color=c, label=z) for z, c in COLOR_ZONA.items()]
    ax.legend(handles=leyenda, loc="lower left", fontsize=9,
              framealpha=0.9, edgecolor="#AAAAAA", fancybox=True)

    ax.set_title("Red Vial de Cartagena de Indias\nGrafo Ponderado No Dirigido — 10 nodos · 12 aristas",
                 fontsize=13, fontweight="bold", pad=15, color="#1A1A2E")

    return _guardar(fig, "grafo_red_vial.png")


# =============================================================================
# DIAGRAMA 2 — RUTA MÍNIMA DIJKSTRA
# =============================================================================

def generar_grafo_dijkstra(origen="Centro Histórico", destino="El Campestre"):
    """Grafo completo con la ruta mínima entre origen y destino resaltada."""
    _preparar_carpeta()
    G   = _construir_nx_grafo()
    pos = POSICIONES

    grafo = GrafoTransporte()
    camino, distancia = grafo.camino_minimo(origen, destino)

    # Aristas de la ruta mínima
    aristas_ruta = list(zip(camino[:-1], camino[1:]))

    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor(FONDO)
    ax.set_facecolor(FONDO)
    ax.axis("off")

    # Todas las aristas en gris
    nx.draw_networkx_edges(G, pos, ax=ax,
                           edge_color=COLOR_ARISTA, width=1.5, alpha=0.4)

    # Aristas de la ruta resaltadas
    nx.draw_networkx_edges(G, pos, edgelist=aristas_ruta, ax=ax,
                           edge_color="#E74C3C", width=4.0, alpha=0.9)

    # Pesos solo en aristas de la ruta
    pesos_ruta = {(o, d): G[o][d]["weight"] for o, d in aristas_ruta}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=pesos_ruta, ax=ax,
                                 font_size=9, font_color="#C0392B",
                                 bbox=dict(boxstyle="round,pad=0.2",
                                           fc="white", ec="#E74C3C", alpha=0.9))

    # Nodos — origen y destino con tamaño mayor
    nodos_ruta    = set(camino)
    nodos_normales = [n for n in G.nodes() if n not in nodos_ruta]
    nodos_ruta_l   = list(nodos_ruta)

    nx.draw_networkx_nodes(G, pos, nodelist=nodos_normales, ax=ax,
                           node_color=[COLOR_ZONA[BARRIO_ZONA[n]] for n in nodos_normales],
                           node_size=700, alpha=0.4)
    nx.draw_networkx_nodes(G, pos, nodelist=nodos_ruta_l, ax=ax,
                           node_color=[COLOR_ZONA[BARRIO_ZONA[n]] for n in nodos_ruta_l],
                           node_size=1000, alpha=1.0)

    _dibujar_etiquetas(ax, pos, G)

    ax.set_title(
        f"Algoritmo de Dijkstra — Ruta Mínima\n"
        f"{origen}  →  {destino}  ·  Distancia total: {distancia:.1f} km\n"
        f"Ruta: {' → '.join(camino)}",
        fontsize=11, fontweight="bold", pad=15, color="#1A1A2E"
    )

    return _guardar(fig, "grafo_dijkstra.png")


# =============================================================================
# DIAGRAMA 3 — ÁRBOL DE EXPANSIÓN MÍNIMA (KRUSKAL)
# =============================================================================

def generar_arbol_mst():
    """Árbol de expansión mínima sobre el mismo layout del grafo."""
    _preparar_carpeta()
    G   = _construir_nx_grafo()
    pos = POSICIONES

    kruskal      = construir_kruskal()
    mst, costo, _ = kruskal.ejecutar()

    # Aristas del MST como conjunto de tuplas ordenadas para comparar
    aristas_mst = {(min(o, d), max(o, d)) for (o, d, _) in mst}

    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor(FONDO)
    ax.set_facecolor(FONDO)
    ax.axis("off")

    # Aristas NO incluidas en el MST (en gris claro)
    aristas_excluidas = [(o, d) for o, d in G.edges()
                         if (min(o, d), max(o, d)) not in aristas_mst]
    nx.draw_networkx_edges(G, pos, edgelist=aristas_excluidas, ax=ax,
                           edge_color="#CCCCCC", width=1.2,
                           style="dashed", alpha=0.5)

    # Aristas del MST
    aristas_mst_l = [(o, d) for o, d in G.edges()
                     if (min(o, d), max(o, d)) in aristas_mst]
    nx.draw_networkx_edges(G, pos, edgelist=aristas_mst_l, ax=ax,
                           edge_color="#27AE60", width=3.5, alpha=0.9)

    # Pesos solo en aristas del MST
    pesos_mst = {(o, d): G[o][d]["weight"] for o, d in aristas_mst_l}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=pesos_mst, ax=ax,
                                 font_size=8, font_color="#1E8449",
                                 bbox=dict(boxstyle="round,pad=0.2",
                                           fc="white", ec="#27AE60", alpha=0.9))

    # Nodos
    nx.draw_networkx_nodes(G, pos, ax=ax,
                           node_color=_colores_nodos(G),
                           node_size=900, alpha=0.95)

    _dibujar_etiquetas(ax, pos, G)

    # Leyenda
    leyenda = [
        mpatches.Patch(color="#27AE60", label=f"MST — {len(mst)} aristas · {costo:.1f} km total"),
        mpatches.Patch(color="#CCCCCC", label="Aristas excluidas (formarían ciclo)"),
    ]
    ax.legend(handles=leyenda, loc="lower left", fontsize=9,
              framealpha=0.9, edgecolor="#AAAAAA", fancybox=True)

    ax.set_title(
        f"Árbol de Expansión Mínima — Algoritmo de Kruskal\n"
        f"Red mínima para conectar los 10 barrios · Costo total: {costo:.1f} km",
        fontsize=13, fontweight="bold", pad=15, color="#1A1A2E"
    )

    return _guardar(fig, "arbol_mst_kruskal.png")


# =============================================================================
# DIAGRAMA 4 — ÁRBOL BINARIO DE BÚSQUEDA
# =============================================================================

def _calcular_posiciones_abb(nodo, x, y, espaciado, posiciones, etiquetas):
    """Recorre el ABB y asigna coordenadas (x, y) a cada nodo."""
    if nodo is None:
        return
    posiciones[nodo.clave] = (x, y)
    etiquetas[nodo.clave]  = f"[{nodo.clave}]\n{ABB_ABREV.get(nodo.barrio, nodo.barrio)}"
    _calcular_posiciones_abb(nodo.izq, x - espaciado, y - 1.0, espaciado / 1.8, posiciones, etiquetas)
    _calcular_posiciones_abb(nodo.der, x + espaciado, y - 1.0, espaciado / 1.8, posiciones, etiquetas)


def _recopilar_aristas_abb(nodo, aristas):
    """Recorre el ABB y recopila las aristas padre→hijo."""
    if nodo is None:
        return
    if nodo.izq:
        aristas.append((nodo.clave, nodo.izq.clave))
        _recopilar_aristas_abb(nodo.izq, aristas)
    if nodo.der:
        aristas.append((nodo.clave, nodo.der.clave))
        _recopilar_aristas_abb(nodo.der, aristas)


def generar_arbol_abb():
    """Árbol Binario de Búsqueda con los 10 barrios."""
    _preparar_carpeta()
    abb = construir_abb()

    posiciones = {}
    etiquetas  = {}
    aristas    = []

    _calcular_posiciones_abb(abb.raiz, x=0, y=0, espaciado=4.5,
                             posiciones=posiciones, etiquetas=etiquetas)
    _recopilar_aristas_abb(abb.raiz, aristas)

    T = nx.DiGraph()
    T.add_nodes_from(posiciones.keys())
    T.add_edges_from(aristas)

    fig, ax = plt.subplots(figsize=(16, 9))
    fig.patch.set_facecolor(FONDO)
    ax.set_facecolor(FONDO)
    ax.axis("off")

    # Color por nivel (profundidad desde la raíz)
    niveles   = nx.single_source_shortest_path_length(T, abb.raiz.clave)
    paleta    = ["#E74C3C", "#2980B9", "#8E44AD", "#27AE60", "#E67E22"]
    colores_n = [paleta[niveles.get(n, 0) % len(paleta)] for n in T.nodes()]

    nx.draw_networkx_edges(T, posiciones, ax=ax,
                           edge_color="#7F8C8D", width=2.0,
                           arrows=False)
    nx.draw_networkx_nodes(T, posiciones, ax=ax,
                           node_color=colores_n, node_size=1400, alpha=0.92)
    nx.draw_networkx_labels(T, posiciones, labels=etiquetas, ax=ax,
                            font_size=7, font_weight="bold", font_color="white")

    # Leyenda de niveles
    leyenda = [mpatches.Patch(color=paleta[i], label=f"Nivel {i}")
               for i in range(4)]
    ax.legend(handles=leyenda, loc="lower right", fontsize=9,
              framealpha=0.9, edgecolor="#AAAAAA", fancybox=True)

    ax.set_title(
        f"Árbol Binario de Búsqueda — Barrios de Cartagena\n"
        f"Clave = ID del barrio (1–10)  ·  Altura: {abb.altura()}  ·  Búsqueda O(log n) promedio",
        fontsize=13, fontweight="bold", pad=15, color="#1A1A2E"
    )

    return _guardar(fig, "arbol_abb.png")


# =============================================================================
# GENERAR TODOS LOS DIAGRAMAS
# =============================================================================

def generar_todos():
    """Genera los 4 diagramas y los guarda en la carpeta /diagramas/."""
    _preparar_carpeta()
    print(f"\n{SEP}")
    print("  GENERANDO DIAGRAMAS")
    print(SEP)
    generar_grafo_red_vial()
    generar_grafo_dijkstra()
    generar_arbol_mst()
    generar_arbol_abb()
    print(f"\n  Todos los diagramas guardados en: {CARPETA}")
    print(SEP)


# =============================================================================
# PRUEBA DIRECTA
# =============================================================================
if __name__ == '__main__':
    generar_todos()
