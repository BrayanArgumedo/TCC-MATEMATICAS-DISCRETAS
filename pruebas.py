# =============================================================================
# SUITE DE PRUEBAS — TCC Matemáticas Discretas
# =============================================================================
#
# Verifica el correcto funcionamiento de todos los módulos del proyecto.
# Uso:
#   python3 pruebas.py
# =============================================================================

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.conjuntos_relaciones import ConjuntosRelaciones
from src.sistemas_numericos   import SistemasNumericos
from src.teoria_grafos        import GrafoTransporte
from src.arboles              import construir_abb, construir_kruskal, ArbolBinarioBusqueda
from src.logica               import Proposicion, LogicaPredicados
from src.datos                import BARRIOS, ARISTAS, ZONAS

SEP      = "=" * 64
SEP_FINO = "-" * 64


# =============================================================================
# UTILIDAD DE REPORTE
# =============================================================================

_resultados = []

def caso(descripcion, obtenido, esperado):
    ok = obtenido == esperado
    _resultados.append((descripcion, ok, obtenido, esperado))
    marca = "✓" if ok else "✗"
    print(f"  [{marca}] {descripcion}")
    if not ok:
        print(f"       Esperado : {esperado}")
        print(f"       Obtenido : {obtenido}")


# =============================================================================
# PRUEBAS POR MÓDULO
# =============================================================================

def pruebas_conjuntos():
    print(f"\n  --- Módulo 1: Conjuntos y Relaciones ---")
    cr = ConjuntosRelaciones()

    # Tamaño de zonas
    caso("Zona Histórica tiene 1 elemento",
         len(cr.zonas["Zona Histórica"]), 1)

    caso("Zona Norte tiene 4 elementos",
         len(cr.zonas["Zona Norte"]), 4)

    caso("Zona Sur tiene 3 elementos",
         len(cr.zonas["Zona Sur"]), 3)

    # Unión de Zona Centro y Zona Sur = 5 elementos
    caso("Unión Zona Centro ∪ Zona Sur = 5 elementos",
         len(cr.union("Zona Centro", "Zona Sur")), 5)

    # Intersección de zonas distintas = vacía
    caso("Intersección Zona Norte ∩ Zona Sur = vacía",
         len(cr.interseccion("Zona Norte", "Zona Sur")), 0)

    caso("Intersección Zona Centro ∩ Zona Histórica = vacía",
         len(cr.interseccion("Zona Centro", "Zona Histórica")), 0)

    # Complemento de Zona Histórica = 9 barrios
    caso("Complemento de Zona Histórica tiene 9 elementos",
         len(cr.complemento("Zona Histórica")), 9)

    # Relación misma zona es de equivalencia
    r1 = cr.relacion_misma_zona()
    barrios_muestra = ["Centro Histórico", "Manga", "El Bosque", "Ternera"]
    r1_m = {(a, b) for (a, b) in r1 if a in barrios_muestra and b in barrios_muestra}
    props = cr.analizar_relacion("Misma Zona", r1_m, barrios_muestra)
    caso("Relación 'misma zona' es reflexiva",    props["reflexiva"],    True)
    caso("Relación 'misma zona' es simétrica",    props["simetrica"],    True)
    caso("Relación 'misma zona' es transitiva",   props["transitiva"],   True)
    caso("Relación 'misma zona' es equivalencia", props["equivalencia"], True)

    # Función barrio→zona: sobreyectiva, no inyectiva
    info = cr.analizar_funcion_barrio_zona()
    caso("f: Barrios→Zonas es sobreyectiva", info["sobreyectiva"], True)
    caso("f: Barrios→Zonas NO es inyectiva", info["inyectiva"],    False)
    caso("f: Barrios→Zonas NO es biyectiva", info["biyectiva"],    False)


def pruebas_sistemas_numericos():
    print(f"\n  --- Módulo 2: Sistemas Numéricos ---")
    sn = SistemasNumericos()

    # Conversiones decimal → binario
    caso("1  en binario = '1'",     sn.decimal_a_binario(1)[0],  "1")
    caso("5  en binario = '101'",   sn.decimal_a_binario(5)[0],  "101")
    caso("10 en binario = '1010'",  sn.decimal_a_binario(10)[0], "1010")
    caso("0  en binario = '0'",     sn.decimal_a_binario(0)[0],  "0")

    # Conversiones decimal → hex
    caso("10 en hex = 'A'",   sn.decimal_a_hex(10)[0], "A")
    caso("16 en hex = '10'",  sn.decimal_a_hex(16)[0], "10")
    caso("255 en hex = 'FF'", sn.decimal_a_hex(255)[0], "FF")

    # Inversa binario → decimal
    caso("'1010' binario = 10", sn.binario_a_decimal("1010")[0], 10)
    caso("'101' binario = 5",   sn.binario_a_decimal("101")[0],  5)

    # Inversa hex → decimal
    caso("'A' hex = 10",  sn.hex_a_decimal("A")[0],  10)
    caso("'FF' hex = 255", sn.hex_a_decimal("FF")[0], 255)

    # XOR
    caso("XOR(5, 3) = 6",  sn.codificar_xor(5, 3),   6)
    caso("XOR(6, 3) = 5",  sn.decodificar_xor(6, 3), 5)   # decodificar invierte
    caso("XOR(XOR(7, 10), 10) = 7",
         sn.decodificar_xor(sn.codificar_xor(7, 10), 10), 7)

    # Binario → hex
    caso("'1010' bin → hex = 'A'", sn.binario_a_hex("1010"), "A")


def pruebas_grafos():
    print(f"\n  --- Módulo 3: Teoría de Grafos ---")
    g = GrafoTransporte()

    caso("Grafo tiene 10 nodos", len(g.nodos), 10)
    caso("Grafo tiene 12 aristas", len(g.aristas), 12)
    caso("Grafo es conexo", g.es_conexo(), True)
    caso("Grafo tiene ciclos", g.tiene_ciclo(), True)

    # Grado del hub
    hub = g.hub_principal()
    caso("Hub principal es 'Centro Histórico'", hub, "Centro Histórico")
    caso("Grado de Centro Histórico = 4", g.grado("Centro Histórico"), 4)

    # Dijkstra — casos conocidos
    _, d_ch = g.camino_minimo("Centro Histórico", "Manga")
    caso("CH → Manga distancia = 1.8", d_ch, 1.8)

    _, d_boca = g.camino_minimo("Centro Histórico", "Castillogrande")
    caso("CH → Castillogrande distancia = 3.6", round(d_boca, 1), 3.6)

    # La ruta más corta CH → El Campestre debe pasar por El Bosque o Ternera
    camino_ce, d_ce = g.camino_minimo("Centro Histórico", "El Campestre")
    caso("CH → El Campestre tiene camino", len(camino_ce) > 1, True)
    caso("CH → El Campestre distancia ≤ 10 km", d_ce <= 10.0, True)

    # Nodo hoja
    hojas = g.nodos_hoja()
    caso("Castillogrande es nodo hoja", "Castillogrande" in hojas, True)
    caso("La Boquilla es nodo hoja",    "La Boquilla" in hojas,    True)

    # Coloreado
    colores = g.colorear()
    caso("Coloreado asigna color a cada nodo", len(colores), 10)
    # Verificar que nodos adyacentes tienen colores distintos
    conflicto = any(
        colores[o] == colores[d]
        for (o, d, _) in g.aristas
    )
    caso("Coloreado: ningún par adyacente comparte color", conflicto, False)


def pruebas_arboles():
    print(f"\n  --- Módulo 4: Árboles ---")

    # ABB
    abb = construir_abb()
    caso("ABB tiene 10 nodos", len(abb.inorden()), 10)
    caso("ABB inorden está ordenado por clave",
         [k for k, _ in abb.inorden()], list(range(1, 11)))
    caso("Búsqueda ID 5 = 'Pie de la Popa'", abb.buscar(5), "Pie de la Popa")
    caso("Búsqueda ID 1 = 'Centro Histórico'", abb.buscar(1), "Centro Histórico")
    caso("Búsqueda ID 10 = 'La Boquilla'", abb.buscar(10), "La Boquilla")
    caso("Búsqueda ID 11 = None (no existe)", abb.buscar(11), None)
    caso("Altura del ABB ≥ 4", abb.altura() >= 4, True)

    # ABB vacío
    abb_vacio = ArbolBinarioBusqueda()
    caso("Búsqueda en ABB vacío = None", abb_vacio.buscar(1), None)

    # Kruskal
    kruskal = construir_kruskal()
    mst, costo, pasos = kruskal.ejecutar()
    caso("MST tiene exactamente 9 aristas (n-1)", len(mst), 9)
    caso("MST costo total = 22.8 km", round(costo, 1), 22.8)
    caso("Se evaluaron 12 aristas en Kruskal", len(pasos), 12)

    # Verificar que el MST conecta todos los barrios
    nodos_mst = set()
    for (o, d, _) in mst:
        nodos_mst.add(o)
        nodos_mst.add(d)
    caso("MST cubre los 10 barrios", len(nodos_mst), 10)


def pruebas_logica():
    print(f"\n  --- Módulo 5: Lógica ---")

    # Tablas de verdad — conectivos básicos
    and_prop = Proposicion('AND', 'p', 'q')
    tabla    = and_prop.tabla_verdad()
    caso("AND(F,F) = F", tabla[0][2], False)
    caso("AND(F,V) = F", tabla[1][2], False)
    caso("AND(V,F) = F", tabla[2][2], False)
    caso("AND(V,V) = V", tabla[3][2], True)

    or_prop  = Proposicion('OR', 'p', 'q')
    tabla_or = or_prop.tabla_verdad()
    caso("OR(F,F) = F", tabla_or[0][2], False)
    caso("OR(V,V) = V", tabla_or[3][2], True)

    imp_prop  = Proposicion('IMP', 'p', 'q')
    tabla_imp = imp_prop.tabla_verdad()
    caso("IMP(V,F) = F", tabla_imp[2][2], False)
    caso("IMP(F,F) = V", tabla_imp[0][2], True)   # premisa falsa → implicación verdadera

    not_prop  = Proposicion('NOT', 'p')
    caso("NOT(V) = F", not_prop.evaluar(True),  False)
    caso("NOT(F) = V", not_prop.evaluar(False), True)

    bico_prop = Proposicion('BICO', 'p', 'q')
    caso("BICO(V,V) = V", bico_prop.evaluar(True,  True),  True)
    caso("BICO(V,F) = F", bico_prop.evaluar(True,  False), False)
    caso("BICO(F,F) = V", bico_prop.evaluar(False, False), True)

    # Clasificaciones
    taut = Proposicion('OR', 'p', 'q')   # p ∨ ¬p sería tautología; OR es contingencia
    caso("OR es contingencia", taut.clasificar(), "CONTINGENCIA")

    imp2 = Proposicion('IMP', 'p', 'q')
    caso("IMP es contingencia", imp2.clasificar(), "CONTINGENCIA")

    # Cuantificadores
    pred = LogicaPredicados()
    zona_sur    = list(ZONAS["Zona Sur"])
    pred_grado2 = lambda b: len(pred.aristas_dict.get(b, {})) >= 2
    val, _      = pred.para_todo(pred_grado2, zona_sur, "grado≥2")
    caso("∀ barrio ∈ Zona Sur tiene grado ≥ 2", val, True)

    zona_norte = list(ZONAS["Zona Norte"])
    vecinos_ch  = set(pred.aristas_dict.get("Centro Histórico", {}).keys())
    pred_cn     = lambda b: b in vecinos_ch
    val2, _     = pred.existe(pred_cn, zona_norte, "conexión CH")
    caso("∃ barrio ∈ Zona Norte conectado a Centro Histórico", val2, True)


# =============================================================================
# RESUMEN FINAL
# =============================================================================

def resumen():
    total = len(_resultados)
    ok    = sum(1 for _, r, _, _ in _resultados if r)
    fallos = total - ok

    print(f"\n{SEP}")
    print(f"  RESUMEN DE PRUEBAS")
    print(SEP)
    print(f"  Total de casos : {total}")
    print(f"  Correctos  ✓   : {ok}")
    print(f"  Fallidos   ✗   : {fallos}")
    pct = (ok / total * 100) if total else 0
    print(f"  Porcentaje     : {pct:.1f}%")

    if fallos == 0:
        print(f"\n  Todos los casos pasaron correctamente.")
    else:
        print(f"\n  Casos fallidos:")
        for desc, r, obt, esp in _resultados:
            if not r:
                print(f"    ✗ {desc}")
    print(SEP)


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================

def ejecutar_todas():
    _resultados.clear()
    print(f"\n{SEP}")
    print("  SUITE DE PRUEBAS — TCC Matemáticas Discretas")
    print(f"  Red de Transporte de Cartagena de Indias")
    print(SEP)

    pruebas_conjuntos()
    pruebas_sistemas_numericos()
    pruebas_grafos()
    pruebas_arboles()
    pruebas_logica()
    resumen()


if __name__ == '__main__':
    ejecutar_todas()
