# =============================================================================
# SIMULADOR INTERACTIVO
# Modelado y Optimización de la Red de Transporte de Cartagena
# Matemáticas Discretas — TCC
# =============================================================================
#
# Punto de entrada principal del proyecto.
# Integra todos los módulos en una interfaz de línea de comandos.
#
# Uso:
#   python3 simulador.py
#
# Módulos:
#   src/datos.py                — Datos reales: barrios, aristas, zonas
#   src/conjuntos_relaciones.py — Teoría de conjuntos y relaciones
#   src/sistemas_numericos.py   — Sistemas numéricos y criptografía XOR
#   src/teoria_grafos.py        — Grafos, Dijkstra, coloreado, ciclos
#   src/arboles.py              — ABB y árbol de expansión mínima (Kruskal)
#   src/logica.py               — Lógica proposicional y de predicados
#   src/visualizador.py         — Generación de diagramas PNG (matplotlib)
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.conjuntos_relaciones import ConjuntosRelaciones
from src.sistemas_numericos   import SistemasNumericos
from src.teoria_grafos        import GrafoTransporte
from src.arboles              import construir_abb, construir_kruskal
from src.logica               import LogicaProposicional, LogicaPredicados
from src.visualizador         import generar_todos as generar_diagramas
from src.datos                import BARRIOS, ARISTAS


# =============================================================================
# CONSTANTES DE PRESENTACIÓN
# =============================================================================

ANCHO    = 64
SEP      = "=" * ANCHO
SEP_FINO = "-" * ANCHO
TITULO   = "RED DE TRANSPORTE DE CARTAGENA DE INDIAS"
VERSION  = "Matemáticas Discretas · Grafos · Árboles · Lógica"


# =============================================================================
# UTILIDADES
# =============================================================================

def limpiar():
    os.system('cls' if os.name == 'nt' else 'clear')

def pausar():
    input("\n  Presiona Enter para continuar...")

def encabezado():
    print(f"\n{SEP}")
    print(f"  {TITULO}")
    print(f"  {VERSION}")
    print(SEP)

def subencabezado(titulo):
    print(f"\n{SEP}")
    print(f"  {titulo}")
    print(SEP)


# =============================================================================
# MENÚ PRINCIPAL
# =============================================================================

def menu_principal():
    encabezado()
    print(f"""
  Contexto: Optimización de rutas de delivery y transporte
  en los 10 barrios principales de Cartagena de Indias.

  ¿Qué módulo deseas explorar?

  [1]  Teoría de Conjuntos y Relaciones
  [2]  Sistemas Numéricos y Criptografía Básica
  [3]  Teoría de Grafos (Dijkstra, Ciclos, Coloreado)
  [4]  Árboles (ABB y Expansión Mínima — Kruskal)
  [5]  Lógica Proposicional y de Predicados
  [6]  Ruta mínima interactiva (ingresa origen y destino)
  [7]  Demostración completa (todos los módulos)
  [8]  Ejecutar suite de pruebas
  [9]  Generar diagramas PNG (grafo, Dijkstra, MST, ABB)
  [0]  Salir
""")
    return input("  Elige una opción: ").strip()


# =============================================================================
# OPCIÓN 1 — CONJUNTOS Y RELACIONES
# =============================================================================

def modulo_conjuntos():
    subencabezado("MÓDULO 1 — Teoría de Conjuntos y Relaciones")
    print("""
  Se modelan los barrios de Cartagena agrupados en 4 zonas geográficas.
  Sobre estos conjuntos se aplican operaciones y se analizan relaciones.
""")
    cr = ConjuntosRelaciones()

    print("  [a] Mostrar zonas (conjuntos)")
    print("  [b] Operaciones de conjuntos")
    print("  [c] Análisis de relaciones")
    print("  [d] Función f: Barrios → Zonas")
    print("  [t] Todo el módulo")

    op = input("\n  Elige: ").strip().lower()

    if op == 'a' or op == 't':
        cr.mostrar_zonas()
    if op == 'b' or op == 't':
        cr.mostrar_operaciones()
    if op == 'c' or op == 't':
        cr.mostrar_relaciones()
    if op == 'd' or op == 't':
        cr.mostrar_funcion()

    pausar()


# =============================================================================
# OPCIÓN 2 — SISTEMAS NUMÉRICOS
# =============================================================================

def modulo_sistemas_numericos():
    subencabezado("MÓDULO 2 — Sistemas Numéricos y Criptografía Básica")
    print("""
  Los IDs de los barrios (1–10) y las distancias de las aristas
  se convierten a binario y hexadecimal. Se aplica codificación XOR.
""")
    sn = SistemasNumericos()

    print("  [a] Tabla de barrios en todas las bases")
    print("  [b] Conversión detallada paso a paso")
    print("  [c] Distancias de aristas en hexadecimal")
    print("  [d] Codificación XOR de ruta")
    print("  [t] Todo el módulo")

    op = input("\n  Elige: ").strip().lower()

    if op == 'a' or op == 't':
        sn.mostrar_tabla_bases()
    if op == 'b' or op == 't':
        sn.mostrar_conversion_detalle(9)
    if op == 'c' or op == 't':
        sn.mostrar_tabla_aristas_hex()
    if op == 'd' or op == 't':
        sn.mostrar_codificacion_xor()

    pausar()


# =============================================================================
# OPCIÓN 3 — TEORÍA DE GRAFOS
# =============================================================================

def modulo_grafos():
    subencabezado("MÓDULO 3 — Teoría de Grafos")
    print("""
  La red vial de Cartagena se modela como grafo ponderado no dirigido.
  Nodos = barrios, Aristas = vías, Peso = distancia en km.
""")
    g = GrafoTransporte()

    print("  [a] Información básica del grafo")
    print("  [b] Matriz de adyacencia")
    print("  [c] Dijkstra: CH → El Campestre")
    print("  [d] Dijkstra: todas las rutas desde Centro Histórico")
    print("  [e] Detección de ciclos")
    print("  [f] Coloreado del grafo")
    print("  [t] Todo el módulo")

    op = input("\n  Elige: ").strip().lower()

    if op == 'a' or op == 't':
        g.mostrar_info_basica()
    if op == 'b' or op == 't':
        g.mostrar_matriz()
    if op == 'c' or op == 't':
        g.mostrar_dijkstra("Centro Histórico", "El Campestre")
    if op == 'd' or op == 't':
        g.mostrar_dijkstra_todos("Centro Histórico")
    if op == 'e' or op == 't':
        g.mostrar_ciclos()
    if op == 'f' or op == 't':
        g.mostrar_coloreado()

    pausar()


# =============================================================================
# OPCIÓN 4 — ÁRBOLES
# =============================================================================

def modulo_arboles():
    subencabezado("MÓDULO 4 — Árboles y Estructuras Jerárquicas")
    print("""
  Árbol Binario de Búsqueda con los barrios (clave = ID).
  Árbol de Expansión Mínima mediante el algoritmo de Kruskal.
""")
    print("  [a] Árbol Binario de Búsqueda (ABB)")
    print("  [b] Árbol de Expansión Mínima (Kruskal)")
    print("  [t] Todo el módulo")

    op = input("\n  Elige: ").strip().lower()

    if op == 'a' or op == 't':
        abb = construir_abb()
        abb.mostrar()
        print()
        abb.mostrar_busqueda(5)
        abb.mostrar_busqueda(8)
        abb.mostrar_busqueda(11)

    if op == 'b' or op == 't':
        kruskal = construir_kruskal()
        kruskal.mostrar()

    pausar()


# =============================================================================
# OPCIÓN 5 — LÓGICA
# =============================================================================

def modulo_logica():
    subencabezado("MÓDULO 5 — Lógica Proposicional y de Predicados")
    print("""
  Se formalizan reglas del sistema de transporte con lógica proposicional.
  Se verifican propiedades con cuantificadores ∀ y ∃ sobre los barrios.
""")
    print("  [a] Tablas de verdad (proposiciones del sistema)")
    print("  [b] Cuantificadores ∀ y ∃ sobre barrios")
    print("  [t] Todo el módulo")

    op = input("\n  Elige: ").strip().lower()

    if op == 'a' or op == 't':
        lp = LogicaProposicional()
        lp.mostrar_proposiciones_cartagena()

    if op == 'b' or op == 't':
        pred = LogicaPredicados()
        pred.mostrar_cuantificadores()

    pausar()


# =============================================================================
# OPCIÓN 6 — RUTA MÍNIMA INTERACTIVA
# =============================================================================

def ruta_interactiva():
    subencabezado("OPCIÓN 6 — Ruta Mínima Interactiva")
    g = GrafoTransporte()

    print("\n  Barrios disponibles:")
    for i, b in enumerate(BARRIOS, 1):
        print(f"    [{i:>2}] {b}")

    print()
    try:
        i_origen  = int(input("  Número del barrio de ORIGEN  : ")) - 1
        i_destino = int(input("  Número del barrio de DESTINO : ")) - 1
        if not (0 <= i_origen < len(BARRIOS) and 0 <= i_destino < len(BARRIOS)):
            print("\n  Número fuera de rango.")
            pausar()
            return
        origen  = BARRIOS[i_origen]
        destino = BARRIOS[i_destino]
    except ValueError:
        print("\n  Entrada inválida.")
        pausar()
        return

    if origen == destino:
        print(f"\n  Origen y destino son el mismo barrio.")
        pausar()
        return

    g.mostrar_dijkstra(origen, destino)
    pausar()


# =============================================================================
# OPCIÓN 7 — DEMOSTRACIÓN COMPLETA
# =============================================================================

def demo_completa():
    subencabezado("OPCIÓN 7 — Demostración Completa")
    print("""
  Se ejecutan todos los módulos en secuencia con los datos de Cartagena.
  Esto muestra el proyecto completo de forma automática.
""")
    confirmar = input("  ¿Continuar? (s/n): ").strip().lower()
    if confirmar != 's':
        return

    ConjuntosRelaciones().mostrar_todo()
    SistemasNumericos().mostrar_todo()
    GrafoTransporte().mostrar_todo()
    construir_abb().mostrar()
    construir_kruskal().mostrar()
    LogicaPredicados().mostrar_todo()

    pausar()


# =============================================================================
# OPCIÓN 8 — SUITE DE PRUEBAS
# =============================================================================

def generar_diagramas_menu():
    subencabezado("OPCIÓN 9 — Generar Diagramas PNG")
    print("""
  Se generan 4 imágenes PNG en la carpeta /diagramas/:
    · grafo_red_vial.png     — Red completa coloreada por zona
    · grafo_dijkstra.png     — Ruta mínima CH → El Campestre
    · arbol_mst_kruskal.png  — Árbol de expansión mínima (Kruskal)
    · arbol_abb.png          — Árbol Binario de Búsqueda
""")
    generar_diagramas()
    pausar()


def ejecutar_pruebas():
    subencabezado("OPCIÓN 8 — Suite de Pruebas")
    print("""
  Ejecuta las pruebas automáticas de todos los módulos.
  Equivale a correr: python3 pruebas.py
""")
    import pruebas
    pruebas.ejecutar_todas()
    pausar()


# =============================================================================
# BUCLE PRINCIPAL
# =============================================================================

def main():
    opciones = {
        '1': modulo_conjuntos,
        '2': modulo_sistemas_numericos,
        '3': modulo_grafos,
        '4': modulo_arboles,
        '5': modulo_logica,
        '6': ruta_interactiva,
        '7': demo_completa,
        '8': ejecutar_pruebas,
        '9': generar_diagramas_menu,
    }

    while True:
        limpiar()
        opcion = menu_principal()

        if opcion == '0':
            limpiar()
            print(f"\n{SEP}")
            print(f"  Gracias por usar el simulador.")
            print(f"  TCC — Matemáticas Discretas · Universidad de Cartagena")
            print(f"{SEP}\n")
            break

        if opcion in opciones:
            limpiar()
            opciones[opcion]()
        else:
            print("\n  Opción no válida. Elige entre 0 y 9.")
            pausar()


if __name__ == '__main__':
    main()
