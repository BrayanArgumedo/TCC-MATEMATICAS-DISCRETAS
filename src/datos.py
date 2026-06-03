# =============================================================================
# DATOS REALES — Red Vial de Cartagena de Indias
# =============================================================================
#
# Fuente del contexto: problemática TCC Matemáticas Discretas.
# Nodos   : 10 barrios de Cartagena.
# Aristas : 12 conexiones viales con peso en kilómetros (distancia aproximada).
# Zonas   : 4 grupos geográficos usados como conjuntos en el módulo de teoría
#           de conjuntos y relaciones.
# =============================================================================

# ---------------------------------------------------------------------------
# NODOS — barrios representados como cadenas de texto
# ---------------------------------------------------------------------------
BARRIOS = [
    "Centro Histórico",   # 0
    "Bocagrande",         # 1
    "Castillogrande",     # 2
    "Manga",              # 3
    "Pie de la Popa",     # 4
    "Crespo",             # 5
    "El Bosque",          # 6
    "Ternera",            # 7
    "El Campestre",       # 8
    "La Boquilla",        # 9
]

# ---------------------------------------------------------------------------
# ARISTAS — (origen, destino, distancia_km)
# Grafo no dirigido: cada arista representa conexión bidireccional.
# ---------------------------------------------------------------------------
ARISTAS = [
    ("Centro Histórico", "Manga",          1.8),
    ("Centro Histórico", "Bocagrande",     2.5),
    ("Centro Histórico", "Pie de la Popa", 1.2),
    ("Centro Histórico", "Crespo",         3.1),
    ("Manga",            "El Bosque",      4.2),
    ("Manga",            "Pie de la Popa", 1.4),
    ("Pie de la Popa",   "Ternera",        5.8),
    ("Bocagrande",       "Castillogrande", 1.1),
    ("Crespo",           "La Boquilla",    4.5),
    ("El Bosque",        "El Campestre",   3.3),
    ("El Bosque",        "Ternera",        2.1),
    ("Ternera",          "El Campestre",   2.7),
]

# ---------------------------------------------------------------------------
# ZONAS — conjuntos geográficos de barrios
# ---------------------------------------------------------------------------
ZONAS = {
    "Zona Histórica": {"Centro Histórico"},
    "Zona Norte":     {"Bocagrande", "Castillogrande", "Crespo", "La Boquilla"},
    "Zona Centro":    {"Manga", "Pie de la Popa"},
    "Zona Sur":       {"El Bosque", "Ternera", "El Campestre"},
}

# Mapa inverso: barrio → zona (construido automáticamente desde ZONAS)
# Ejemplo: BARRIO_ZONA["Manga"] == "Zona Centro"
BARRIO_ZONA = {}
for zona, barrios in ZONAS.items():
    for b in barrios:
        BARRIO_ZONA[b] = zona

# ---------------------------------------------------------------------------
# IDs NUMÉRICOS — para módulo de sistemas numéricos
# ---------------------------------------------------------------------------
BARRIO_ID = {barrio: idx + 1 for idx, barrio in enumerate(BARRIOS)}
ID_BARRIO  = {idx + 1: barrio for idx, barrio in enumerate(BARRIOS)}
