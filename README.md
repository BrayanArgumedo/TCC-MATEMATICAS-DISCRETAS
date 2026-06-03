# Modelado y Optimización de Redes de Transporte — Cartagena de Indias

**Trabajo Colaborativo Contextualizado — Matemáticas Discretas**  
Universidad de Cartagena · CTEV

---

El crecimiento del comercio electrónico en ciudades como Cartagena ha generado una demanda real de rutas de entrega más eficientes. Los repartidores suelen planificar sus recorridos de forma empírica, sin ningún criterio matemático. Este proyecto toma ese problema concreto y lo modela con las herramientas de Matemáticas Discretas: grafos ponderados, árboles, conjuntos, lógica proposicional y sistemas numéricos, todo integrado en un simulador interactivo que muestra los resultados paso a paso.

La red vial se representa con **10 barrios de Cartagena como nodos** y **12 vías principales como aristas** con peso en kilómetros.

---

## El problema en términos matemáticos

```mermaid
flowchart LR
    P(["Problema\nreal"]) --> M

    subgraph M["Modelado Matemático"]
        G["Grafo ponderado\nG = (V, E, w)"]
        C["Conjuntos\npor zona geográfica"]
        L["Lógica\nde rutas"]
    end

    M --> S

    subgraph S["Solución"]
        D["Dijkstra\ncamino mínimo"]
        K["Kruskal\nred de costo mínimo"]
        A["ABB\nbúsqueda de barrios"]
    end

    S --> R(["Rutas\noptimizadas"])
```

---

## Red vial de Cartagena

Los barrios están organizados en cuatro zonas geográficas. Cada arista representa una conexión vial real con su distancia aproximada en kilómetros.

```mermaid
graph TD
    subgraph ZH["🔴 Zona Histórica"]
        CH["Centro Histórico"]
    end

    subgraph ZC["🟣 Zona Centro"]
        MG["Manga"]
        PP["Pie de la Popa"]
    end

    subgraph ZN["🔵 Zona Norte"]
        BG["Bocagrande"]
        CG["Castillogrande"]
        CR["Crespo"]
        LB["La Boquilla"]
    end

    subgraph ZS["🟢 Zona Sur"]
        EB["El Bosque"]
        TR["Ternera"]
        EC["El Campestre"]
    end

    CH ---|1.8 km| MG
    CH ---|1.2 km| PP
    CH ---|2.5 km| BG
    CH ---|3.1 km| CR
    MG ---|1.4 km| PP
    MG ---|4.2 km| EB
    BG ---|1.1 km| CG
    CR ---|4.5 km| LB
    PP ---|5.8 km| TR
    EB ---|2.1 km| TR
    EB ---|3.3 km| EC
    TR ---|2.7 km| EC
```

> El Centro Histórico actúa como **hub principal** de la red con grado 4 — es el nodo más conectado, lo que refleja su rol real como punto neurálgico de la ciudad.

---

## Módulos del proyecto

```mermaid
flowchart TD
    D["src/datos.py\n10 barrios · 12 aristas · 4 zonas"]

    D --> M1["Módulo 1\nConjuntos y Relaciones"]
    D --> M2["Módulo 2\nSistemas Numéricos"]
    D --> M3["Módulo 3\nTeoría de Grafos"]
    D --> M4["Módulo 4\nÁrboles"]
    D --> M5["Módulo 5\nLógica"]
    D --> M6["Módulo 6\nVisualizador"]

    M1 & M2 & M3 & M4 & M5 & M6 --> SIM["simulador.py\nMenú interactivo"]

    style D    fill:#2C3E50,color:#fff
    style M1   fill:#8E44AD,color:#fff
    style M2   fill:#1A5276,color:#fff
    style M3   fill:#C0392B,color:#fff
    style M4   fill:#1E8449,color:#fff
    style M5   fill:#784212,color:#fff
    style M6   fill:#616A6B,color:#fff
    style SIM  fill:#1A1A2E,color:#fff
```

---

## Módulo 1 — Teoría de Conjuntos y Relaciones

Los barrios se agrupan en 4 conjuntos (zonas). Sobre esos conjuntos se aplican operaciones y se analizan dos relaciones binarias:

| Zona | Barrios |
|------|---------|
| Histórica | Centro Histórico |
| Norte | Bocagrande, Castillogrande, Crespo, La Boquilla |
| Centro | Manga, Pie de la Popa |
| Sur | El Bosque, Ternera, El Campestre |

**R1 — "Misma zona":** dos barrios están relacionados si pertenecen a la misma zona. Es una **relación de equivalencia** (reflexiva + simétrica + transitiva).

**R2 — "Zona Sur abastece a Zona Centro":** relación directional Sur → Centro. No es simétrica ni reflexiva, por lo que es un **orden estricto entre zonas**.

**Función f: Barrios → Zonas** es sobreyectiva (toda zona tiene barrios) pero no inyectiva (varios barrios mapean a la misma zona).

---

## Módulo 2 — Sistemas Numéricos y Criptografía Básica

Los IDs de los barrios (1–10) y las distancias de las aristas se convierten entre bases numéricas de forma manual, sin usar `bin()` ni `hex()`.

```mermaid
flowchart LR
    DEC["Decimal\n9"] -->|"÷2 sucesivo"| BIN["Binario\n1001₂"]
    DEC             -->|"÷16 sucesivo"| HEX["Hexadecimal\n9₁₆"]
    BIN             -->|"suma ponderada"| DEC
    HEX             -->|"suma ponderada"| DEC
```

La codificación XOR se aplica sobre la secuencia de IDs de una ruta. Como XOR es simétrico, la misma clave que codifica también decodifica:

```
Ruta: CH(1) → Manga(4) → El Bosque(7) → El Campestre(9)
IDs originales  :  [1,  4,  7,  9]
XOR con clave 10:  [11, 14,  1,  3]   ← codificado
XOR con clave 10:  [1,  4,  7,  9]   ← decodificado ✓
```

---

## Módulo 3 — Teoría de Grafos

### Algoritmo de Dijkstra

Encuentra el camino de menor distancia entre dos barrios usando una cola de mínimos (min-heap). En cada paso relaja las distancias de los vecinos del nodo actual.

```mermaid
flowchart LR
    I(["Origen\nCentro Histórico"]) --> Q["Cola:\n(0, CH)"]
    Q --> P["Procesar nodo\nmínimo"]
    P -->|"Relajar vecinos"| U["Actualizar\ndistancias"]
    U -->|"Quedan nodos"| P
    U -->|"Cola vacía"| R(["Resultado\n9.3 km → El Campestre\nvía Manga → El Bosque"])
```

**Ruta mínima encontrada:** Centro Histórico → Manga → El Bosque → El Campestre = **9.3 km**

### Coloreado del grafo

Asigna colores a los nodos de forma que ningún par de barrios vecinos comparta color. El grafo de Cartagena requiere **3 colores** (número cromático aproximado).

---

## Módulo 4 — Árboles

### Árbol Binario de Búsqueda

Los barrios se insertan con un orden balanceado para obtener un árbol de altura 4 en lugar del árbol degenerado que resultaría de insertar en orden ascendente.

```mermaid
graph TD
    N5["[5] Pie de la Popa"]
    N3["[3] Castillogrande"]
    N8["[8] Ternera"]
    N2["[2] Bocagrande"]
    N4["[4] Manga"]
    N6["[6] Crespo"]
    N9["[9] El Campestre"]
    N1["[1] Centro Histórico"]
    N7["[7] El Bosque"]
    N10["[10] La Boquilla"]

    N5 --> N3
    N5 --> N8
    N3 --> N2
    N3 --> N4
    N8 --> N6
    N8 --> N9
    N2 --> N1
    N6 --> N7
    N9 --> N10
```

Los recorridos producen:
- **Inorden** → barrios en orden de ID (1 al 10)
- **Preorden** → orden de inserción desde la raíz
- **Postorden** → útil para liberar memoria (hojas primero)

### Árbol de Expansión Mínima — Kruskal

Kruskal ordena las 12 aristas por peso y las agrega si no forman ciclo (verificado con Union-Find). El resultado: **9 aristas que conectan los 10 barrios con solo 22.8 km totales**.

```mermaid
flowchart TD
    A["Ordenar 12 aristas por peso"] --> B["Tomar arista más ligera"]
    B --> C{¿Formaría ciclo?}
    C -->|"Sí\nUnionFind: misma componente"| D["IGNORAR"]
    C -->|"No\nUnionFind: unir componentes"| E["AGREGAR al MST"]
    D --> F{¿MST tiene\nn-1 aristas?}
    E --> F
    F -->|"No"| B
    F -->|"Sí"| G(["MST completo\n9 aristas · 22.8 km"])
```

---

## Módulo 5 — Lógica Proposicional y de Predicados

Se formalizan reglas del sistema de rutas con los cinco conectivos lógicos y se verifican propiedades sobre los conjuntos de barrios usando cuantificadores.

| Proposición | Fórmula | Clasificación |
|-------------|---------|---------------|
| Si CH→Manga activa, se puede llegar a El Bosque | p → q | Contingencia |
| Bocagrande Y Castillogrande disponibles | p ∧ q | Contingencia |
| Ruta pasa por El Bosque O por Ternera | p ∨ q | Contingencia |
| Hay ruta A→B si y solo si hay B→A (no dirigido) | p ↔ q | Contingencia |

**Cuantificadores verificados:**
- **∀ barrio ∈ Zona Sur**, grado ≥ 2 → **Verdadero** (todo barrio del sur tiene al menos 2 conexiones)
- **∃ barrio ∈ Zona Norte**, conectado directamente a Centro Histórico → **Verdadero** (Bocagrande y Crespo)
- **∀ barrio ∈ Zona Centro**, tiene vecino en Zona Sur → **Verdadero** (Manga→El Bosque, Pie de la Popa→Ternera)

---

## Diagramas generados

El módulo 6 genera 4 imágenes PNG en la carpeta `/diagramas/` con un solo comando.

| Archivo | Contenido |
|---------|-----------|
| `grafo_red_vial.png` | Red completa con nodos coloreados por zona y pesos en aristas |
| `grafo_dijkstra.png` | Ruta mínima CH → El Campestre resaltada en rojo |
| `arbol_mst_kruskal.png` | Las 9 aristas del MST en verde, aristas excluidas en gris |
| `arbol_abb.png` | Árbol Binario de Búsqueda jerárquico con niveles coloreados |

---

## Estructura de archivos

```
TCC-Matemáticas-Discretas/
│
├── simulador.py                  ← Punto de entrada — menú interactivo
├── pruebas.py                    ← Suite de 72 casos de prueba
│
├── src/
│   ├── __init__.py               ← Marca el directorio como paquete Python
│   ├── datos.py                  ← Datos reales: barrios, aristas, zonas
│   ├── conjuntos_relaciones.py   ← Módulo 1: conjuntos, relaciones, funciones
│   ├── sistemas_numericos.py     ← Módulo 2: conversiones y XOR
│   ├── teoria_grafos.py          ← Módulo 3: Dijkstra, ciclos, coloreado
│   ├── arboles.py                ← Módulo 4: ABB y Kruskal MST
│   ├── logica.py                 ← Módulo 5: tablas de verdad y cuantificadores
│   └── visualizador.py           ← Módulo 6: generación de diagramas PNG
│
└── diagramas/
    ├── grafo_red_vial.png
    ├── grafo_dijkstra.png
    ├── arbol_mst_kruskal.png
    └── arbol_abb.png
```

---

## Cómo ejecutar

**Requisitos:** Python 3.8 o superior · `networkx` · `matplotlib`

```bash
# Clonar el repositorio
git clone <url-del-repositorio>
cd TCC-Matemáticas-Discretas

# Instalar dependencias
pip install networkx matplotlib

# Simulador interactivo
python3 simulador.py

# Suite de pruebas automáticas
python3 pruebas.py

# Generar solo los diagramas PNG
python3 -c "from src.visualizador import generar_todos; generar_todos()"
```

### Opciones del simulador

| Opción | Módulo | Descripción |
|--------|--------|-------------|
| `1` | Conjuntos | Zonas, operaciones y relaciones sobre barrios |
| `2` | Sistemas numéricos | Conversión paso a paso y codificación XOR |
| `3` | Grafos | Dijkstra, matriz de adyacencia, ciclos, coloreado |
| `4` | Árboles | ABB con recorridos y Kruskal con Union-Find |
| `5` | Lógica | Tablas de verdad y cuantificadores ∀ y ∃ |
| `6` | Interactiva | Ruta mínima entre cualquier par de barrios |
| `7` | Demo | Todos los módulos en secuencia |
| `8` | Pruebas | Suite completa de 72 casos |
| `9` | Diagramas | Genera los 4 PNG en `/diagramas/` |

---

## Resultados de pruebas

```
python3 pruebas.py
```

| Módulo | Casos | Resultado |
|--------|-------|-----------|
| Conjuntos y Relaciones | 14 | 14/14 ✓ |
| Sistemas Numéricos | 15 | 15/15 ✓ |
| Teoría de Grafos | 14 | 14/14 ✓ |
| Árboles | 12 | 12/12 ✓ |
| Lógica Proposicional | 17 | 17/17 ✓ |
| **Total** | **72** | **72/72 — 100 %** |

---

## Temas cubiertos

```mermaid
graph LR
    TCC["TCC\nMatemáticas Discretas"] --> T1
    TCC --> T2
    TCC --> T3
    TCC --> T4
    TCC --> T5

    T1["Teoría de Conjuntos\ny Relaciones\n✓ Operaciones\n✓ Propiedades\n✓ Funciones"]
    T2["Sistemas Numéricos\ny Criptografía\n✓ Binario · Hex\n✓ Codificación XOR"]
    T3["Teoría de Grafos\n✓ Dijkstra\n✓ Ciclos\n✓ Coloreado"]
    T4["Árboles\n✓ ABB\n✓ Kruskal MST\n✓ Union-Find"]
    T5["Lógica\n✓ Tablas de verdad\n✓ Cuantificadores\n✓ Clasificación"]

    style TCC fill:#1A1A2E,color:#fff
    style T1  fill:#8E44AD,color:#fff
    style T2  fill:#1A5276,color:#fff
    style T3  fill:#C0392B,color:#fff
    style T4  fill:#1E8449,color:#fff
    style T5  fill:#784212,color:#fff
```

---

## Librerías utilizadas

| Librería | Para qué se usa |
|----------|-----------------|
| `heapq` (stdlib) | Cola de prioridad para Dijkstra |
| `networkx` | Representación y layout de grafos en los diagramas |
| `matplotlib` | Renderizado y exportación de los diagramas PNG |

El núcleo del proyecto (conjuntos, grafos, árboles, lógica, sistemas numéricos) está implementado desde cero en Python puro sin dependencias externas. `networkx` y `matplotlib` solo se usan en el módulo de visualización.
