# =============================================================================
# MÓDULO 1 — TEORÍA DE CONJUNTOS Y RELACIONES
# =============================================================================
#
# Aplica la teoría de conjuntos sobre las zonas geográficas de Cartagena
# y define relaciones sobre los barrios (nodos del grafo de transporte).
#
# Contenido:
#   - Operaciones de conjuntos: unión, intersección, diferencia, complemento
#   - Propiedades de relaciones: reflexiva, simétrica, antisimétrica, transitiva
#   - Verificación de relación de equivalencia y orden parcial
#   - Tipos de funciones: inyectiva, sobreyectiva, biyectiva
# =============================================================================

from src.datos import BARRIOS, ZONAS, BARRIO_ZONA, BARRIO_ID

SEP      = "=" * 64
SEP_FINO = "-" * 64


class ConjuntosRelaciones:
    """Operaciones de conjuntos y análisis de relaciones sobre los barrios."""

    def __init__(self):
        self.universo = set(BARRIOS)
        self.zonas    = {nombre: set(bs) for nombre, bs in ZONAS.items()}

    # ------------------------------------------------------------------
    # OPERACIONES DE CONJUNTOS
    # ------------------------------------------------------------------

    def union(self, nombre_a, nombre_b):
        return self.zonas[nombre_a] | self.zonas[nombre_b]

    def interseccion(self, nombre_a, nombre_b):
        return self.zonas[nombre_a] & self.zonas[nombre_b]

    def diferencia(self, nombre_a, nombre_b):
        return self.zonas[nombre_a] - self.zonas[nombre_b]

    def diferencia_simetrica(self, nombre_a, nombre_b):
        return self.zonas[nombre_a] ^ self.zonas[nombre_b]

    def complemento(self, nombre_zona):
        return self.universo - self.zonas[nombre_zona]

    def subconjunto(self, nombre_a, nombre_b):
        return self.zonas[nombre_a].issubset(self.zonas[nombre_b])

    # ------------------------------------------------------------------
    # PROPIEDADES DE RELACIONES
    # ------------------------------------------------------------------

    def _es_reflexiva(self, relacion, conjunto):
        """∀x ∈ A: (x, x) ∈ R"""
        return all((x, x) in relacion for x in conjunto)

    def _es_simetrica(self, relacion):
        """∀(x,y) ∈ R: (y,x) ∈ R"""
        return all((b, a) in relacion for (a, b) in relacion)

    def _es_antisimetrica(self, relacion):
        """∀(x,y),(y,x) ∈ R: x = y"""
        for (a, b) in relacion:
            # Si (a,b) y (b,a) existen pero a ≠ b, no es antisimétrica
            if a != b and (b, a) in relacion:
                return False
        return True

    def _es_transitiva(self, relacion):
        """∀(x,y),(y,z) ∈ R: (x,z) ∈ R"""
        for (a, b) in relacion:
            for (c, d) in relacion:
                # Si b==c se forma la cadena a→b→d; debe existir (a,d)
                if b == c and (a, d) not in relacion:
                    return False
        return True

    def analizar_relacion(self, nombre_relacion, relacion, conjunto):
        """Retorna un dict con las propiedades de la relación."""
        return {
            "nombre":         nombre_relacion,
            "reflexiva":      self._es_reflexiva(relacion, conjunto),
            "simetrica":      self._es_simetrica(relacion),
            "antisimetrica":  self._es_antisimetrica(relacion),
            "transitiva":     self._es_transitiva(relacion),
            "equivalencia":   (
                self._es_reflexiva(relacion, conjunto) and
                self._es_simetrica(relacion) and
                self._es_transitiva(relacion)
            ),
            "orden_parcial":  (
                self._es_reflexiva(relacion, conjunto) and
                self._es_antisimetrica(relacion) and
                self._es_transitiva(relacion)
            ),
        }

    # ------------------------------------------------------------------
    # RELACIONES SOBRE BARRIOS (contexto del problema)
    # ------------------------------------------------------------------

    def relacion_misma_zona(self):
        """R1: dos barrios están relacionados si pertenecen a la misma zona."""
        rel = set()
        for b1 in BARRIOS:
            for b2 in BARRIOS:
                if BARRIO_ZONA.get(b1) == BARRIO_ZONA.get(b2):
                    rel.add((b1, b2))
        return rel

    def relacion_zona_sur_a_centro(self):
        """R2: barrio de Zona Sur relacionado con barrio de Zona Centro.
        Modela: 'puede abastecer a' (dirección Sur → Centro).
        Relación NO reflexiva, NO simétrica → orden entre zonas."""
        zona_sur    = self.zonas["Zona Sur"]
        zona_centro = self.zonas["Zona Centro"]
        return {(a, b) for a in zona_sur for b in zona_centro}

    # ------------------------------------------------------------------
    # FUNCIONES (mapeo barrio → zona)
    # ------------------------------------------------------------------

    def analizar_funcion_barrio_zona(self):
        """Analiza f: Barrios → Zonas donde f(b) = zona del barrio b."""
        dominio    = set(BARRIOS)
        codominio  = set(ZONAS.keys())
        imagen      = set(BARRIO_ZONA[b] for b in BARRIOS)  # zonas realmente alcanzadas

        # Inyectiva requiere que cada elemento del dominio mapee a un destino único.
        # Como 10 barrios mapean a solo 4 zonas, necesariamente hay colisiones.
        sobreyectiva = imagen == codominio
        inyectiva    = len(dominio) == len(imagen)   # |dom| > |codom| → no inyectiva
        biyectiva    = inyectiva and sobreyectiva

        return {
            "dominio":       dominio,
            "codominio":     codominio,
            "imagen":        imagen,
            "inyectiva":     inyectiva,
            "sobreyectiva":  sobreyectiva,
            "biyectiva":     biyectiva,
        }

    # ------------------------------------------------------------------
    # VISUALIZACIÓN
    # ------------------------------------------------------------------

    def mostrar_zonas(self):
        print(f"\n{SEP}")
        print("  CONJUNTOS — Zonas Geográficas de Cartagena")
        print(SEP)
        print(f"  Universo U = todos los barrios ({len(self.universo)} elementos)")
        print()
        for nombre, barrios in self.zonas.items():
            elems = ", ".join(sorted(barrios))
            print(f"  {nombre:<18} = {{ {elems} }}")
        print(SEP)

    def mostrar_operaciones(self):
        print(f"\n{SEP}")
        print("  OPERACIONES DE CONJUNTOS")
        print(SEP)

        pares = [
            ("Zona Norte",  "Zona Sur"),
            ("Zona Centro", "Zona Sur"),
            ("Zona Norte",  "Zona Centro"),
        ]

        for a, b in pares:
            print(f"\n  A = {a}  |  B = {b}")
            print(f"  A ∪ B  = {{ {', '.join(sorted(self.union(a, b)))} }}")
            print(f"  A ∩ B  = {{ {', '.join(sorted(self.interseccion(a, b))) or '∅'} }}")
            print(f"  A - B  = {{ {', '.join(sorted(self.diferencia(a, b))) or '∅'} }}")
            print(f"  A △ B  = {{ {', '.join(sorted(self.diferencia_simetrica(a, b)))} }}")
            comp_a = ', '.join(sorted(self.complemento(a)))
            print(f"  A'     = {{ {comp_a} }}")
            print(f"  A ⊆ B  = {self.subconjunto(a, b)}")

        print(f"\n{SEP}")

    def mostrar_relacion(self, props):
        print(f"\n  Relación: {props['nombre']}")
        print(f"  {'Reflexiva':<18}: {'Sí' if props['reflexiva'] else 'No'}")
        print(f"  {'Simétrica':<18}: {'Sí' if props['simetrica'] else 'No'}")
        print(f"  {'Antisimétrica':<18}: {'Sí' if props['antisimetrica'] else 'No'}")
        print(f"  {'Transitiva':<18}: {'Sí' if props['transitiva'] else 'No'}")
        print(f"  {'Equivalencia':<18}: {'Sí ✓' if props['equivalencia'] else 'No'}")
        print(f"  {'Orden parcial':<18}: {'Sí ✓' if props['orden_parcial'] else 'No'}")

    def mostrar_relaciones(self):
        print(f"\n{SEP}")
        print("  RELACIONES SOBRE BARRIOS DE CARTAGENA")
        print(SEP)

        barrios_muestra = ["Centro Histórico", "Manga", "El Bosque", "Ternera"]

        # Relación 1: misma zona (sobre subconjunto para visualización)
        r1 = self.relacion_misma_zona()
        r1_muestra = {(a, b) for (a, b) in r1 if a in barrios_muestra and b in barrios_muestra}
        print(f"\n  R1 — 'Misma Zona' (fragmento con 4 barrios):")
        print(f"  Pares: {sorted(r1_muestra)[:8]}")
        props1 = self.analizar_relacion("Misma Zona", r1_muestra, barrios_muestra)
        self.mostrar_relacion(props1)

        # Relación 2: Zona Sur → Zona Centro
        r2 = self.relacion_zona_sur_a_centro()
        print(f"\n  R2 — 'Zona Sur puede abastecer a Zona Centro':")
        print(f"  Pares (primeros 6): {sorted(r2)[:6]}")
        conjunto_r2 = self.zonas["Zona Sur"] | self.zonas["Zona Centro"]
        props2 = self.analizar_relacion("Sur → Centro", r2, conjunto_r2)
        self.mostrar_relacion(props2)

        print(f"\n{SEP}")

    def mostrar_funcion(self):
        print(f"\n{SEP}")
        print("  FUNCIÓN f: Barrios → Zonas")
        print(SEP)
        info = self.analizar_funcion_barrio_zona()
        print(f"  f(barrio) = zona geográfica a la que pertenece el barrio")
        print()
        for b in BARRIOS:
            print(f"  f({b:<20}) = {BARRIO_ZONA[b]}")
        print()
        print(f"  |Dominio|   = {len(info['dominio'])}  barrios")
        print(f"  |Codominio| = {len(info['codominio'])}  zonas")
        print(f"  Imagen      = {{ {', '.join(sorted(info['imagen']))} }}")
        print()
        print(f"  Inyectiva   : {'Sí' if info['inyectiva'] else 'No'} "
              f"(10 barrios → 4 zonas, no es 1 a 1)")
        print(f"  Sobreyectiva: {'Sí' if info['sobreyectiva'] else 'No'} "
              f"(toda zona tiene al menos un barrio)")
        print(f"  Biyectiva   : {'Sí' if info['biyectiva'] else 'No'}")
        print(SEP)

    def mostrar_todo(self):
        self.mostrar_zonas()
        self.mostrar_operaciones()
        self.mostrar_relaciones()
        self.mostrar_funcion()


# =============================================================================
# PRUEBA DIRECTA
# =============================================================================
if __name__ == '__main__':
    cr = ConjuntosRelaciones()
    cr.mostrar_todo()
