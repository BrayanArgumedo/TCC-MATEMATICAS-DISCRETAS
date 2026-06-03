# =============================================================================
# MÓDULO 5 — LÓGICA PROPOSICIONAL Y DE PREDICADOS
# =============================================================================
#
# Formaliza reglas lógicas del sistema de transporte de Cartagena.
#
# Contenido:
#   - Evaluador de fórmulas proposicionales (AND, OR, NOT, →, ↔)
#   - Generador de tablas de verdad
#   - Clasificación: tautología, contradicción, contingencia
#   - Cuantificadores ∀ y ∃ sobre conjuntos finitos de barrios
#   - Proposiciones específicas del problema de rutas
# =============================================================================

from src.datos import BARRIOS, ARISTAS, BARRIO_ZONA, ZONAS

SEP      = "=" * 64
SEP_FINO = "-" * 64


# =============================================================================
# EVALUADOR DE PROPOSICIONES
# =============================================================================

class Proposicion:
    """
    Representa una fórmula proposicional con dos variables booleanas p y q.
    Soporta: NOT, AND, OR, IMPLICA (→), BICONDICIONAL (↔).
    """

    CONECTIVOS = {
        'NOT':   lambda p, q: not p,
        'AND':   lambda p, q: p and q,
        'OR':    lambda p, q: p or q,
        'IMP':   lambda p, q: (not p) or q,   # p → q es falso solo cuando p=V y q=F
        'BICO':  lambda p, q: p == q,          # p ↔ q es verdadero cuando ambos coinciden
    }

    SIMBOLOS = {
        'NOT': '¬p', 'AND': 'p ∧ q', 'OR': 'p ∨ q',
        'IMP': 'p → q', 'BICO': 'p ↔ q',
    }

    def __init__(self, conectivo, nombre_p, nombre_q=None):
        self.conectivo  = conectivo
        self.nombre_p   = nombre_p
        self.nombre_q   = nombre_q or "q"
        self.formula_str = self.SIMBOLOS[conectivo]

    def evaluar(self, p, q=False):
        return self.CONECTIVOS[self.conectivo](p, q)

    def tabla_verdad(self):
        """Retorna lista de (p, q, resultado) con las 4 combinaciones posibles."""
        combinaciones = [(False, False), (False, True), (True, False), (True, True)]
        return [(p, q, self.evaluar(p, q)) for p, q in combinaciones]

    def clasificar(self):
        tabla      = self.tabla_verdad()
        resultados = [r for _, _, r in tabla]
        if all(resultados):       # todos los resultados son V
            return "TAUTOLOGÍA"
        if not any(resultados):   # todos los resultados son F
            return "CONTRADICCIÓN"
        return "CONTINGENCIA"     # mezcla de V y F


class LogicaProposicional:
    """Genera y muestra tablas de verdad para proposiciones del problema."""

    def _bool_str(self, v):
        return "V" if v else "F"

    def mostrar_tabla(self, prop):
        tabla = prop.tabla_verdad()
        clas  = prop.clasificar()

        print(f"\n  Fórmula : {prop.formula_str}")
        print(f"  p       = {prop.nombre_p}")
        if prop.conectivo != 'NOT':
            print(f"  q       = {prop.nombre_q}")
        print()
        if prop.conectivo == 'NOT':
            print(f"  {'p':>5}  {'¬p':>5}")
            print(f"  {SEP_FINO[:20]}")
            for p, q, r in tabla[:2]:   # NOT solo usa p
                print(f"  {self._bool_str(p):>5}  {self._bool_str(r):>5}")
        else:
            print(f"  {'p':>5}  {'q':>5}  {'Resultado':>10}")
            print(f"  {SEP_FINO[:30]}")
            for p, q, r in tabla:
                print(f"  {self._bool_str(p):>5}  {self._bool_str(q):>5}  {self._bool_str(r):>10}")
        print(f"\n  Clasificación: {clas}")

    def mostrar_proposiciones_cartagena(self):
        print(f"\n{SEP}")
        print("  TABLAS DE VERDAD — Reglas Lógicas del Sistema de Rutas")
        print(SEP)

        proposiciones = [
            ("IMP",
             "la ruta Centro Histórico→Manga está activa",
             "el repartidor puede llegar a El Bosque",
             "Si la ruta CH→Manga está activa, el repartidor puede llegar a El Bosque"),

            ("AND",
             "Bocagrande está disponible",
             "Castillogrande está disponible",
             "Bocagrande Y Castillogrande están disponibles"),

            ("OR",
             "la ruta pasa por El Bosque",
             "la ruta pasa por Ternera",
             "la ruta pasa por El Bosque O por Ternera para llegar a El Campestre"),

            ("BICO",
             "existe ruta directa A→B",
             "existe ruta directa B→A",
             "El grafo es no dirigido: hay ruta de A a B si y solo si hay de B a A"),
        ]

        for i, (conectivo, p_desc, q_desc, titulo) in enumerate(proposiciones, 1):
            print(f"\n  Proposición {i}: {titulo}")
            print(f"  {SEP_FINO}")
            prop = Proposicion(conectivo, p_desc, q_desc)
            self.mostrar_tabla(prop)

        print(f"\n{SEP}")


# =============================================================================
# CUANTIFICADORES — ∀ y ∃ sobre conjuntos finitos
# =============================================================================

class LogicaPredicados:
    """
    Evalúa predicados con cuantificadores universal (∀) y existencial (∃)
    sobre los conjuntos finitos de barrios de Cartagena.
    """

    def __init__(self):
        self.barrios = list(BARRIOS)
        # Construye lista de adyacencia propia para consultas rápidas de vecinos
        self.aristas_dict = {}
        for (o, d, w) in ARISTAS:
            self.aristas_dict.setdefault(o, {})[d] = w
            self.aristas_dict.setdefault(d, {})[o] = w

    def para_todo(self, predicado, conjunto, nombre_pred):
        """∀x ∈ conjunto: predicado(x)"""
        resultados = [(x, predicado(x)) for x in conjunto]
        valor      = all(r for _, r in resultados)
        return valor, resultados

    def existe(self, predicado, conjunto, nombre_pred):
        """∃x ∈ conjunto: predicado(x)"""
        resultados = [(x, predicado(x)) for x in conjunto]
        valor      = any(r for _, r in resultados)
        return valor, resultados

    def _tiene_vecino_sur(self, barrio):
        zona_sur = ZONAS["Zona Sur"]
        vecinos  = self.aristas_dict.get(barrio, {})
        return any(v in zona_sur for v in vecinos)

    def _distancia_centro_historico(self, barrio):
        return self.aristas_dict.get("Centro Histórico", {}).get(barrio, None)

    def mostrar_cuantificadores(self):
        print(f"\n{SEP}")
        print("  CUANTIFICADORES — Lógica de Predicados sobre Barrios")
        print(SEP)

        # Predicado 1: ∀ barrio en Zona Sur, tiene al menos 2 vecinos
        print(f"\n  P1: ∀ barrio ∈ Zona Sur, |vecinos(barrio)| ≥ 2")
        zona_sur = list(ZONAS["Zona Sur"])
        pred1    = lambda b: len(self.aristas_dict.get(b, {})) >= 2
        val1, res1 = self.para_todo(pred1, zona_sur, "grado ≥ 2")
        for b, r in res1:
            g = len(self.aristas_dict.get(b, {}))
            print(f"    {b:<22} grado={g}  → {'V' if r else 'F'}")
        print(f"  ∀ resultado: {'VERDADERO ✓' if val1 else 'FALSO ✗'}")

        # Predicado 2: ∃ barrio en Zona Norte con conexión directa al CH
        print(f"\n  P2: ∃ barrio ∈ Zona Norte, conectado directamente a Centro Histórico")
        zona_norte = list(ZONAS["Zona Norte"])
        vecinos_ch = set(self.aristas_dict.get("Centro Histórico", {}).keys())
        pred2      = lambda b: b in vecinos_ch
        val2, res2 = self.existe(pred2, zona_norte, "conexión directa a CH")
        for b, r in res2:
            print(f"    {b:<22} → {'V' if r else 'F'}")
        print(f"  ∃ resultado: {'VERDADERO ✓' if val2 else 'FALSO ✗'}")

        # Predicado 3: ∀ barrio en Zona Centro, tiene vecino en Zona Sur
        print(f"\n  P3: ∀ barrio ∈ Zona Centro, tiene al menos un vecino en Zona Sur")
        zona_centro = list(ZONAS["Zona Centro"])
        pred3       = self._tiene_vecino_sur
        val3, res3  = self.para_todo(pred3, zona_centro, "vecino en Zona Sur")
        for b, r in res3:
            vecinos_sur = [v for v in self.aristas_dict.get(b, {}) if v in ZONAS["Zona Sur"]]
            print(f"    {b:<22} vecinos sur={vecinos_sur}  → {'V' if r else 'F'}")
        print(f"  ∀ resultado: {'VERDADERO ✓' if val3 else 'FALSO ✗'}")

        # Predicado 4: ∃ barrio en Zona Sur con distancia < 3 km a algún vecino
        print(f"\n  P4: ∃ barrio ∈ Zona Sur, ∃ arista con peso < 3 km desde ese barrio")
        pred4 = lambda b: any(w < 3.0 for w in self.aristas_dict.get(b, {}).values())
        val4, res4 = self.existe(pred4, zona_sur, "arista < 3km")
        for b, r in res4:
            pesos = list(self.aristas_dict.get(b, {}).values())
            print(f"    {b:<22} pesos={pesos}  → {'V' if r else 'F'}")
        print(f"  ∃ resultado: {'VERDADERO ✓' if val4 else 'FALSO ✗'}")

        print(f"\n{SEP}")

    def mostrar_todo(self):
        lp = LogicaProposicional()
        lp.mostrar_proposiciones_cartagena()
        self.mostrar_cuantificadores()


# =============================================================================
# PRUEBA DIRECTA
# =============================================================================
if __name__ == '__main__':
    lp = LogicaPredicados()
    lp.mostrar_todo()
