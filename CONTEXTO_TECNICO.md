# Contexto Técnico Completo — TCC Matemáticas Discretas

**Modelado y Optimización de Redes de Transporte — Cartagena de Indias**  
Este documento recoge todo el razonamiento, decisiones de diseño e implementación del proyecto, paso a paso. Está pensado para quien vaya a documentarlo formalmente o necesite entender el fondo de cada decisión.

---

## 1. Problemática y motivación

El proyecto parte de un problema real: los repartidores de comercio electrónico en Cartagena de Indias planifican sus rutas de forma empírica. Salen del almacén, van de barrio en barrio sin ningún criterio matemático, y terminan haciendo recorridos más largos de lo necesario.

La pregunta que dispara el proyecto es: **¿cómo se modela eso matemáticamente?**

La respuesta es un grafo ponderado. Los barrios son nodos, las vías que los conectan son aristas, y la distancia aproximada en kilómetros es el peso de cada arista. Con ese modelo ya se puede aplicar todo el contenido del curso de Matemáticas Discretas sobre datos reales en lugar de sobre ejemplos abstractos.

**Por qué es relevante para el curso:** el proyecto cubre los cinco temas de la asignatura —conjuntos, sistemas numéricos, grafos, árboles y lógica— de forma natural y sin forzar conexiones. La red vial de Cartagena sirve como hilo conductor: los barrios son elementos de conjuntos, sus IDs son números que se convierten entre bases, las vías forman el grafo, los algoritmos de árbol optimizan esa red, y las reglas del sistema de transporte se formalizan con lógica proposicional.

---

## 2. Arquitectura general

El proyecto está organizado como una colección de módulos independientes que comparten los mismos datos base y se integran en un simulador interactivo:

```
Datos base (datos.py)
       ↓
[Módulo 1] Conjuntos y Relaciones   — zonas, operaciones, funciones
[Módulo 2] Sistemas Numéricos       — conversiones, XOR
[Módulo 3] Teoría de Grafos         — Dijkstra, ciclos, coloreado
[Módulo 4] Árboles                  — ABB, Kruskal MST
[Módulo 5] Lógica                   — tablas de verdad, cuantificadores
[Módulo 6] Visualizador             — 4 diagramas PNG
       ↓
simulador.py — menú interactivo que integra todo
pruebas.py   — 72 casos de prueba automáticos
```

Cada módulo en `src/` puede ejecutarse directamente con `python3 src/<modulo>.py` para ver solo ese componente. El simulador los llama en orden según la opción elegida en el menú.

---

## 3. Paso 1 — Datos base (`src/datos.py`)

### Qué contiene

Es el único lugar donde viven los datos reales. Todo módulo importa desde aquí; nadie define barrios, aristas o zonas en otra parte.

**BARRIOS** — lista de 10 strings, indexada 0–9:

```python
BARRIOS = [
    "Centro Histórico",   # idx 0 → ID 1
    "Bocagrande",         # idx 1 → ID 2
    "Castillogrande",     # idx 2 → ID 3
    "Manga",              # idx 3 → ID 4
    "Pie de la Popa",     # idx 4 → ID 5
    "Crespo",             # idx 5 → ID 6
    "El Bosque",          # idx 6 → ID 7
    "Ternera",            # idx 7 → ID 8
    "El Campestre",       # idx 8 → ID 9
    "La Boquilla",        # idx 9 → ID 10
]
```

**ARISTAS** — 12 tuplas `(origen, destino, km)`. El grafo es no dirigido, pero las aristas se almacenan en un solo sentido; el módulo de grafos se encarga de agregar ambas direcciones a la lista de adyacencia.

**ZONAS** — diccionario de 4 zonas geográficas:

| Zona | Barrios |
|------|---------|
| Zona Histórica | Centro Histórico |
| Zona Norte | Bocagrande, Castillogrande, Crespo, La Boquilla |
| Zona Centro | Manga, Pie de la Popa |
| Zona Sur | El Bosque, Ternera, El Campestre |

**BARRIO_ZONA** — mapa inverso construido automáticamente en el nivel de módulo (no en una función) para que esté disponible desde el momento en que se importa `datos.py`. Se construye con un doble for que recorre ZONAS y escribe `BARRIO_ZONA[barrio] = zona` para cada barrio.

**BARRIO_ID / ID_BARRIO** — IDs 1-based construidos con `enumerate`. El desplazamiento `+1` es intencional: los módulos de sistemas numéricos y el ABB trabajan con IDs del 1 al 10, no del 0 al 9. Un ID 0 no tiene ningún significado semántico en este contexto.

### Por qué el grafo tiene exactamente 12 aristas

Con 10 nodos, un árbol de expansión mínima necesita 9 aristas. Se eligieron 12 aristas para que el grafo tenga ciclos detectables (lo que permite ejercitar DFS de ciclos y Kruskal) pero no sea demasiado denso como para oscurecer los algoritmos en la visualización.

---

## 4. Paso 2 — Conjuntos y Relaciones (`src/conjuntos_relaciones.py`)

### Conjuntos

La clase `ConjuntosRelaciones` convierte ZONAS en conjuntos de Python (`set`) en el constructor. El universo es el conjunto de todos los barrios. Las operaciones son directas:

```python
union(A, B)              → self.zonas[A] | self.zonas[B]
interseccion(A, B)       → self.zonas[A] & self.zonas[B]
diferencia(A, B)         → self.zonas[A] - self.zonas[B]
diferencia_simetrica(A, B) → self.zonas[A] ^ self.zonas[B]
complemento(A)           → self.universo - self.zonas[A]
subconjunto(A, B)        → self.zonas[A].issubset(self.zonas[B])
```

Las zonas Histórica, Norte, Centro y Sur son disjuntas, así que `interseccion` entre cualquier par siempre devuelve `∅`. Esto es intencional: es el ejemplo correcto de cómo las particiones de un conjunto forman conjuntos disjuntos que cubren el universo.

### Propiedades de relaciones

Se verifican cuatro propiedades sobre relaciones binarias `R ⊆ A × A`:

| Propiedad | Definición formal | Implementación |
|-----------|-------------------|----------------|
| Reflexiva | ∀x ∈ A: (x,x) ∈ R | `all((x,x) in R for x in A)` |
| Simétrica | ∀(x,y) ∈ R: (y,x) ∈ R | `all((b,a) in R for (a,b) in R)` |
| Antisimétrica | ∀(x,y),(y,x) ∈ R: x=y | si existe (a,b) y (b,a) con a≠b → False |
| Transitiva | ∀(x,y),(y,z) ∈ R: (x,z) ∈ R | doble for buscando cadena a→b→d |

La transitiva usa el patrón de buscar dos pares donde el segundo elemento del primero coincide con el primer elemento del segundo: `if b == c and (a, d) not in relacion: return False`.

### Relación R1 — "Misma zona" (equivalencia)

Se construye iterando todos los pares `(b1, b2)` de barrios y agregando `(b1, b2)` si `BARRIO_ZONA[b1] == BARRIO_ZONA[b2]`. Es reflexiva (cada barrio comparte zona consigo mismo), simétrica (si A está en la misma zona que B, entonces B está en la misma zona que A) y transitiva (si A y B son misma zona, y B y C son misma zona, entonces A y C también). Por tanto es una **relación de equivalencia**. Las clases de equivalencia son exactamente las 4 zonas.

### Relación R2 — "Zona Sur abastece a Zona Centro" (orden estricto)

Se construye como el producto cartesiano de los barrios de Zona Sur × barrios de Zona Centro: `{(a, b) for a in zona_sur for b in zona_centro}`. No es reflexiva (ningún barrio de Sur está relacionado consigo mismo), no es simétrica (la relación va en una sola dirección Sur→Centro), pero sí es transitiva vacuamente (no hay cadena posible dentro del mismo conjunto). Es un **orden estricto entre zonas**.

### Función f: Barrios → Zonas

```
f(barrio) = zona geográfica del barrio
```

- **No inyectiva**: 10 barrios mapean a 4 zonas. El principio del palomar garantiza colisiones (múltiples barrios → misma zona).
- **Sobreyectiva**: toda zona tiene al menos un barrio, así que la imagen es igual al codominio.
- **No biyectiva**: porque no es inyectiva.

---

## 5. Paso 3 — Sistemas Numéricos (`src/sistemas_numericos.py`)

### Conversiones manuales

El requisito del TCC era no usar `bin()`, `hex()` ni `int(cadena, base)`. Todas las conversiones son algoritmos de división sucesiva implementados desde cero.

**Decimal → Binario** (`decimal_a_binario`):

```
Dividir sucesivamente entre 2, guardar los restos.
Los restos se acumulan del menos significativo al más significativo.
reversed() los reordena antes de unirlos en la cadena final.

Ejemplo n=9:
  9 ÷ 2 = 4, resto 1   ← bit 0 (menos significativo)
  4 ÷ 2 = 2, resto 0   ← bit 1
  2 ÷ 2 = 1, resto 0   ← bit 2
  1 ÷ 2 = 0, resto 1   ← bit 3 (más significativo)
  Resultado: "1001"
```

Se usa `divmod(n, 2)` que retorna `(cociente, resto)` en una sola operación, evitando duplicar la división.

**Binario → Decimal** (`binario_a_decimal`): suma ponderada `bit × 2^posicion`. Se itera con `enumerate(reversed(cadena))` para que la posición 0 sea el bit menos significativo.

**Decimal → Hexadecimal**: idéntico a binario pero dividiendo entre 16. Los restos del 10 al 15 se mapean a 'A'–'F' mediante la cadena índice `"0123456789ABCDEF"`.

**Hexadecimal → Decimal**: suma ponderada `valor_digito × 16^posicion`. El valor de cada dígito se obtiene con `"0123456789ABCDEF".index(dig)`.

**Binario → Hexadecimal**: se hace vía decimal como puente (`bin → dec → hex`). No se implementa el agrupamiento de 4 bits porque la conversión vía decimal es más clara y produce el mismo resultado.

### Distancias en hexadecimal

Las distancias son flotantes (ej. 1.8 km). Para convertirlas se multiplican por 10 para obtener un entero (18), y ese entero se convierte a hexadecimal. Esto se indica explícitamente en la salida: "distancia × 10 para trabajar con enteros".

### Codificación XOR

XOR bit a bit es la operación más simple de criptografía simétrica: `mensaje XOR clave = cifrado`, y `cifrado XOR clave = mensaje`. La propiedad clave es que aplicar la misma operación dos veces con la misma clave devuelve el original.

```
Clave: 10 (decimal) = 1010 en binario

Barrio         ID    ID bin   XOR    XOR bin
Centro Hist.    1    0001      11    1011
Manga           4    0100      14    1110
El Bosque       7    0111       1    0001
El Campestre    9    1001       3    0011
```

Los IDs codificados `[11, 14, 1, 3]` se decodifican volviendo a aplicar XOR con la misma clave 10, recuperando `[1, 4, 7, 9]`. Se verifica con `assert ids_originales == ids_decodificados`.

---

## 6. Paso 4 — Teoría de Grafos (`src/teoria_grafos.py`)

### Representación interna

La clase `GrafoTransporte` construye una **lista de adyacencia** como diccionario de diccionarios: `adyacencia[nodo][vecino] = peso`. Como el grafo es no dirigido, cada arista `(A, B, w)` de ARISTAS genera dos entradas: `adyacencia[A][B] = w` y `adyacencia[B][A] = w`.

También construye una **lista de aristas** plana `[(A, B, w), ...]` que usa Kruskal para ordenar por peso.

### Dijkstra

El algoritmo de Dijkstra encuentra el camino de menor distancia desde un nodo origen a todos los demás. La implementación usa un min-heap (`heapq`) para siempre procesar el nodo con menor distancia acumulada.

```
Inicialización:
  distancias = {nodo: ∞ para todos los nodos}
  distancias[origen] = 0
  cola = [(0, origen)]   ← par (distancia, nodo)

Bucle principal:
  1. Extraer el par de menor distancia del heap
  2. Si el nodo ya fue visitado, saltar (puede haber duplicados en el heap)
  3. Marcar como visitado
  4. Para cada vecino: si dist_actual + peso < distancias[vecino],
       actualizar distancias[vecino] y previo[vecino],
       e insertar (nueva_dist, vecino) en el heap
```

La "relajación" es el nombre técnico del paso 4: si encontramos un camino más corto al vecino, actualizamos su distancia. El heap puede tener múltiples entradas para el mismo nodo con distintas distancias; la comprobación `if nodo in visitados: continue` descarta las entradas obsoletas.

**Ruta mínima encontrada:** Centro Histórico → Manga → El Bosque → El Campestre = **9.3 km**

El método `camino_minimo` reconstruye el camino usando el diccionario `previo`: parte del destino y sigue los punteros hacia atrás hasta llegar al origen, luego revierte la lista.

### Detección de ciclos (DFS)

En un grafo **no dirigido**, durante un DFS un ciclo se detecta cuando se visita un vecino que ya fue marcado y ese vecino **no es el padre directo** del nodo actual. La condición `vecino != padre` descarta el caso trivial donde simplemente se regresa por la misma arista por la que se llegó (en un grafo no dirigido, si llegué a `B` desde `A`, entonces `A` aparece como vecino de `B` aunque no forme ciclo).

El grafo de Cartagena contiene ciclos. Ejemplo:
```
Ternera → El Campestre → El Bosque → Ternera
```

### Coloreado greedy

El algoritmo asigna colores (enteros) a los nodos en el orden en que aparecen en `self.nodos`. Para cada nodo: recoge los colores de sus vecinos ya coloreados, y asigna el entero mínimo no presente en ese conjunto. Esto garantiza que nodos adyacentes tengan colores distintos, pero no garantiza el mínimo global de colores (eso requeriría resolver un problema NP-completo).

```python
colores_vecinos = {colores[v] for v in adyacencia[nodo] if v in colores}
color = 0
while color in colores_vecinos:
    color += 1
colores[nodo] = color
```

El grafo de Cartagena requiere **3 colores** con este algoritmo.

### Conectividad (BFS)

`es_conexo()` hace un BFS desde el primer nodo y verifica que la cantidad de nodos visitados sea igual al total. Si algún nodo es inalcanzable desde el primero, el grafo no es conexo. El grafo de Cartagena es conexo: todos los 10 barrios son alcanzables desde cualquier punto de partida.

---

## 7. Paso 5 — Árboles (`src/arboles.py`)

### Árbol Binario de Búsqueda

La clase `ArbolBinarioBusqueda` usa nodos `_Nodo` con campos `clave` (ID del barrio), `barrio` (nombre), `izq` y `der`. La inserción es recursiva estándar: si la clave es menor que la raíz actual, bajar a la izquierda; si es mayor, a la derecha; si igual, ignorar.

**El problema del orden de inserción:**

Si se insertan los barrios en orden ascendente de ID (1, 2, 3, ..., 10), el ABB se convierte en una lista enlazada completamente sesgada a la derecha — todos los `izq` son `None`. La altura sería 10 y la búsqueda degradaría a O(n).

**La solución:**

Insertar en un orden que produzca un árbol balanceado. El orden `[5, 3, 8, 2, 4, 6, 9, 1, 7, 10]` produce un árbol de altura 4:

```
                 [5] Pie de la Popa
                /                 \
       [3] Castillogrande      [8] Ternera
       /          \           /           \
  [2] Bocagrande  [4] Manga  [6] Crespo  [9] El Campestre
  /                          \                      \
[1] Centro Histórico      [7] El Bosque       [10] La Boquilla
```

Este orden se calcula tomando la mediana (5) como raíz, luego la mediana del subconjunto izquierdo (3), la mediana del subconjunto derecho (8), y así recursivamente.

### Recorridos del ABB

| Recorrido | Orden de visita | Resultado |
|-----------|-----------------|-----------|
| Inorden (izq → raíz → der) | Claves en orden ascendente | IDs del 1 al 10 |
| Preorden (raíz → izq → der) | Orden de inserción desde la raíz | 5, 3, 8, 2, 4, 6, 9, 1, 7, 10 |
| Postorden (izq → der → raíz) | Hojas primero | Útil para liberar memoria |

### Union-Find para Kruskal

La clase `_UnionFind` implementa la estructura de conjuntos disjuntos con dos optimizaciones:

**Compresión de camino** en `encontrar(x)`:
```python
def encontrar(self, x):
    if self.padre[x] != x:
        self.padre[x] = self.encontrar(self.padre[x])  # aplana el árbol
    return self.padre[x]
```
Después de llamar a `encontrar(x)`, todos los nodos en el camino de `x` a la raíz apuntan directamente a la raíz. Esto hace que las futuras llamadas sean O(1).

**Unión por rango** en `unir(x, y)`:
```python
if self.rango[rx] < self.rango[ry]:
    rx, ry = ry, rx   # el de mayor rango siempre queda arriba
self.padre[ry] = rx
```
El árbol más bajo se cuelga del más alto, manteniendo los árboles lo más planos posible. Combinado con compresión de camino, las operaciones son prácticamente O(1) amortizado.

### Algoritmo de Kruskal

```
1. Ordenar las 12 aristas por peso ascendente
2. Inicializar Union-Find con los 10 nodos (cada uno en su propia componente)
3. Para cada arista (origen, destino, peso) en orden:
   - Si unir(origen, destino) retorna True → componentes distintas → AGREGAR al MST
   - Si retorna False → misma componente → IGNORAR (formaría ciclo)
4. Parar cuando el MST tenga n-1 = 9 aristas
```

**MST resultante:** 9 aristas con un costo total de **22.8 km**.

Las 3 aristas excluidas son las que formarían ciclos:
- Centro Histórico → Manga (1.8 km) — ya conectados vía Manga → Pie de la Popa + CH → Pie de la Popa
- Pie de la Popa → Ternera (5.8 km) — ya conectados vía El Bosque
- Ternera → El Campestre (2.7 km) — ya conectado vía El Bosque → El Campestre

---

## 8. Paso 6 — Lógica (`src/logica.py`)

### Evaluador proposicional

La clase `Proposicion` usa un diccionario de lambdas para los cinco conectivos:

```python
CONECTIVOS = {
    'NOT':  lambda p, q: not p,
    'AND':  lambda p, q: p and q,
    'OR':   lambda p, q: p or q,
    'IMP':  lambda p, q: (not p) or q,   # p → q ≡ ¬p ∨ q
    'BICO': lambda p, q: p == q,          # p ↔ q ≡ (p→q) ∧ (q→p)
}
```

La implicación `p → q` se implementa como `(not p) or q` porque es la única forma que da `False` cuando `p=True` y `q=False`. La bicondicional es simplemente `p == q` (ambos iguales → True).

### Tablas de verdad

`tabla_verdad()` retorna las 4 combinaciones `(F,F), (F,T), (T,F), (T,T)` con su resultado. El método `clasificar()` analiza los resultados:

- Si todos son `True` → **TAUTOLOGÍA**
- Si todos son `False` → **CONTRADICCIÓN**
- Si hay mezcla → **CONTINGENCIA**

Las 4 proposiciones del sistema de rutas son todas contingencias: su valor de verdad depende del estado actual de la red.

### Proposiciones del sistema

| # | Conectivo | p | q | Clasificación |
|---|-----------|---|---|---------------|
| 1 | IMP (→) | CH→Manga activa | puede llegar a El Bosque | Contingencia |
| 2 | AND (∧) | Bocagrande disponible | Castillogrande disponible | Contingencia |
| 3 | OR (∨) | ruta pasa por El Bosque | ruta pasa por Ternera | Contingencia |
| 4 | BICO (↔) | existe ruta A→B | existe ruta B→A | Contingencia |

La proposición 4 es interesante: en un grafo no dirigido, la bicondicional es siempre verdadera (si existe A→B entonces existe B→A), pero como proposición es contingencia porque su valor depende del estado de las aristas.

### Cuantificadores

`LogicaPredicados` construye su propia lista de adyacencia interna (independiente de `GrafoTransporte`) usando `aristas_dict.setdefault(o, {})[d] = w`. Esto permite hacer consultas de vecinos en O(1) sin instanciar la clase de grafos.

Los cuatro predicados verificados:

| Cuantificador | Predicado | Resultado |
|---------------|-----------|-----------|
| ∀ barrio ∈ Zona Sur | grado ≥ 2 | VERDADERO — El Bosque(3), Ternera(3), El Campestre(2) |
| ∃ barrio ∈ Zona Norte | conectado directo a CH | VERDADERO — Bocagrande y Crespo |
| ∀ barrio ∈ Zona Centro | tiene vecino en Zona Sur | VERDADERO — Manga→El Bosque, Pie de la Popa→Ternera |
| ∃ barrio ∈ Zona Sur | arista con peso < 3 km | VERDADERO — El Bosque→Ternera (2.1 km) |

---

## 9. Paso 7 — Visualizador (`src/visualizador.py`)

### Backend headless

```python
import matplotlib
matplotlib.use('Agg')
```

Esta línea debe ejecutarse **antes** de importar `matplotlib.pyplot`. El backend `Agg` renderiza a archivos sin abrir ninguna ventana. Sin esta línea, en un entorno sin servidor de display (terminal remota, CI, servidor) el programa lanzaría un error `cannot connect to display`.

### Posiciones geográficas

Las coordenadas en POSICIONES son calibradas manualmente en el rango [0, 1] para que el layout del grafo refleje aproximadamente la geografía real de Cartagena:

- Centro Histórico en el centro (0.50, 0.55)
- Bocagrande y Castillogrande al oeste (0.28, 0.14)
- Crespo y La Boquilla al nororiente (0.68, 0.82)
- Zona Sur al sur (0.45–0.62, 0.14–0.34)

Usar `nx.spring_layout()` o `nx.kamada_kawai_layout()` daría posiciones algorítmicas que no reflejan la geografía real. Las posiciones manuales son más informativas para el contexto del proyecto.

### Etiquetas fuera de los nodos

El problema con `draw_networkx_labels()` de networkx es que centra el texto exactamente en las coordenadas del nodo. Para nombres largos como "Centro Histórico", el texto queda truncado por el círculo del nodo.

La solución fue una función `_dibujar_etiquetas()` que usa `ax.annotate` con desplazamiento en píxeles:

```python
ax.annotate(
    nodo,
    xy=(x, y),
    xytext=(0, 13),             # 13 puntos por encima del centro
    textcoords='offset points',
    ha='center', va='bottom',
    bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.88)
)
```

`textcoords='offset points'` hace que el desplazamiento de 13 puntos se aplique siempre en coordenadas de pantalla, independientemente de la escala del eje. El `bbox` blanco semitransparente evita que las etiquetas se superpongan con las aristas.

Esta función se llama en los diagramas del grafo (red vial y Dijkstra). En el ABB se usa `draw_networkx_labels` estándar porque las etiquetas son cortas (abreviaciones de dos palabras) y caben dentro del nodo de tamaño 1400.

### Diagrama del ABB

El ABB no tiene un layout geométrico predefinido como el grafo vial — hay que calcularlo. La función `_calcular_posiciones_abb` hace un recorrido recursivo del árbol asignando coordenadas:

```python
def _calcular_posiciones_abb(nodo, x, y, espaciado, posiciones, etiquetas):
    posiciones[nodo.clave] = (x, y)
    # hijo izquierdo: desplazar a la izquierda y bajar un nivel
    _calcular_posiciones_abb(nodo.izq, x - espaciado, y - 1.0, espaciado / 1.8, ...)
    # hijo derecho: desplazar a la derecha y bajar un nivel
    _calcular_posiciones_abb(nodo.der, x + espaciado, y - 1.0, espaciado / 1.8, ...)
```

El espaciado se divide por 1.8 en cada nivel para que los nodos de niveles inferiores estén más juntos y el árbol no se extienda demasiado horizontalmente.

Los colores de los nodos se asignan por nivel usando `nx.single_source_shortest_path_length` desde la raíz, que retorna el nivel de cada nodo en el árbol.

---

## 10. Paso 8 — Simulador interactivo (`simulador.py`)

### Estructura del menú

El simulador usa un dict `opciones` que mapea la cadena elegida por el usuario a una función:

```python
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
```

Esto es más limpio que una cadena de `if-elif` y permite agregar opciones futuras con una sola línea.

### Opción 6 — Ruta mínima interactiva

El usuario elige dos barrios por número (1–10). La función valida que los índices estén dentro del rango, que el origen y destino no sean el mismo barrio, y que la entrada sea un entero. Llama a `g.mostrar_dijkstra(origen, destino)` con los nombres reales obtenidos de `BARRIOS[i_origen]`.

### Opción 7 — Demo completa

Llama a `mostrar_todo()` de cada módulo en secuencia. Como `mostrar_todo()` está definido en cada clase, el simulador no necesita conocer el detalle de cada módulo — solo sabe que todos exponen esa interfaz.

### Opción 9 — Diagramas PNG

Llama a `generar_todos()` del visualizador. Los archivos se guardan en `diagramas/` relativo a la raíz del proyecto (el directorio padre de `src/`).

---

## 11. Paso 9 — Suite de pruebas (`pruebas.py`)

### Organización

72 casos de prueba distribuidos en 5 módulos:

| Módulo | Casos | Lo que prueba |
|--------|-------|---------------|
| Conjuntos y Relaciones | 14 | operaciones, propiedades, función f |
| Sistemas Numéricos | 15 | conversiones bin/hex, XOR |
| Teoría de Grafos | 14 | Dijkstra, ciclos, coloreado |
| Árboles | 12 | ABB inserción/búsqueda/altura, Kruskal MST |
| Lógica | 17 | tablas de verdad, clasificación, cuantificadores |

Cada prueba es un assert del estilo `assert resultado == esperado, "descripcion"`. Si falla, el mensaje de error incluye qué se esperaba y qué se obtuvo.

### Correcciones durante el desarrollo

**Error 1:** El test `"Búsqueda ID 5 = 'Crespo'"` fallaba. El ID 5 corresponde a `BARRIOS[4]` (índice 4, ID 1-based), que es `"Pie de la Popa"`, no `"Crespo"`. `"Crespo"` tiene ID 6. Se corrigió el valor esperado.

**Error 2:** El test `"MST costo total = 24.4 km"` fallaba. El cálculo original de 24.4 km se hizo sin las dos aristas que se agregaron después (Manga→Pie de la Popa: 1.4 km y El Bosque→Ternera: 2.1 km). Con esas aristas, Kruskal puede usar caminos más económicos y el MST resultante es de 22.8 km. Se corrigió el valor esperado.

---

## 12. Decisiones de diseño relevantes

### Por qué Python puro para los algoritmos

Los algoritmos de grafos, árboles, conjuntos, lógica y sistemas numéricos están implementados desde cero sin usar librerías de algoritmos (`networkx` para grafos, `sympy` para lógica, etc.). El requisito del TCC era demostrar que se entiende la teoría, no importar una biblioteca que haga el trabajo. `networkx` y `matplotlib` solo se usan en el módulo de **visualización**, que es explícitamente una función de presentación, no de cómputo.

### Por qué el ABB usa orden de inserción balanceado

Insertar 1, 2, 3, ..., 10 en orden crea un árbol degenerado (una lista enlazada). La búsqueda sería O(n), que derrota completamente el propósito de un ABB. El orden `[5, 3, 8, 2, 4, 6, 9, 1, 7, 10]` produce un árbol de altura 4, con búsqueda O(log n). Este es un ejemplo real de por qué el **orden de inserción importa** en estructuras de datos.

### Por qué Union-Find en lugar de DFS para Kruskal

Kruskal necesita verificar, para cada arista, si sus dos extremos ya están en la misma componente. Hacer un DFS completo para cada verificación sería O(V+E) por arista, dando O(E × (V+E)) en total. Union-Find con compresión de camino + unión por rango hace esta verificación en O(α(n)) amortizado — prácticamente O(1). Para 12 aristas la diferencia es insignificante, pero el objetivo es mostrar la estructura correcta.

### Por qué el grafo es no dirigido

Las vías de Cartagena son bidireccionales en la realidad. Un grafo dirigido habría requerido duplicar las aristas o asumir una direccionalidad arbitraria. No dirigido es más fiel al modelo del problema y simplifica los algoritmos (Dijkstra no necesita tratar dos sentidos por separado).

### Por qué el visualizador usa matplotlib.use('Agg') al inicio del módulo

Si la llamada a `matplotlib.use('Agg')` se hace después de `import matplotlib.pyplot as plt`, matplotlib ya habrá inicializado el backend por defecto, y el cambio es ignorado con un warning. La llamada debe ir antes del primer import de `pyplot`.

### Por qué BARRIO_ZONA se construye al nivel del módulo

Se construye una vez cuando Python importa `datos.py`, no cada vez que se llama a una función. Esto es correcto para datos que nunca cambian. Si se hubiera construido dentro de una función, se recalcularía en cada llamada innecesariamente.

---

## 13. Estructura final de archivos

```
TCC-Matemáticas-Discretas/
│
├── simulador.py                  ← Punto de entrada — menú interactivo
├── pruebas.py                    ← Suite de 72 casos de prueba
├── README.md                     ← Documentación visual del repositorio
├── CONTEXTO_TECNICO.md           ← Este archivo
├── .gitignore                    ← Excluye __pycache__ y PNGs generados
│
├── src/
│   ├── __init__.py               ← Marca src/ como paquete Python
│   ├── datos.py                  ← Barrios, aristas, zonas, IDs
│   ├── conjuntos_relaciones.py   ← Módulo 1: operaciones, relaciones, funciones
│   ├── sistemas_numericos.py     ← Módulo 2: conversiones manuales y XOR
│   ├── teoria_grafos.py          ← Módulo 3: Dijkstra, DFS, coloreado, BFS
│   ├── arboles.py                ← Módulo 4: ABB y Kruskal con Union-Find
│   ├── logica.py                 ← Módulo 5: tablas de verdad y cuantificadores
│   └── visualizador.py           ← Módulo 6: generación de diagramas PNG
│
└── diagramas/
    ├── grafo_red_vial.png        ← Red completa coloreada por zona
    ├── grafo_dijkstra.png        ← Ruta mínima CH → El Campestre resaltada
    ├── arbol_mst_kruskal.png     ← MST en verde, aristas excluidas en gris
    └── arbol_abb.png             ← ABB jerárquico con niveles coloreados
```

---

## 14. Cómo ejecutar cada componente de forma aislada

Cada módulo en `src/` tiene su propio bloque `if __name__ == '__main__':` con datos de prueba. Se pueden correr individualmente para ver solo ese módulo:

```bash
# Solo los datos base
python3 -c "from src.datos import *; print(BARRIOS); print(ARISTAS)"

# Solo conjuntos y relaciones (Módulo 1)
python3 src/conjuntos_relaciones.py

# Solo sistemas numéricos (Módulo 2)
python3 src/sistemas_numericos.py

# Solo teoría de grafos (Módulo 3)
python3 src/teoria_grafos.py

# Solo árboles — ABB y Kruskal (Módulo 4)
python3 src/arboles.py

# Solo lógica proposicional y predicados (Módulo 5)
python3 src/logica.py

# Solo generación de diagramas PNG (Módulo 6)
python3 src/visualizador.py

# Simulador interactivo completo
python3 simulador.py

# Suite de 72 pruebas automáticas
python3 pruebas.py
```

---

## 15. Conexión con los temas del curso

El proyecto cubre los cinco temas de Matemáticas Discretas aplicados todos al mismo problema:

| Tema | Aplicación en el proyecto | Resultado concreto |
|------|--------------------------|-------------------|
| Teoría de Conjuntos | 10 barrios agrupados en 4 zonas-conjuntos | Relación de equivalencia "misma zona", función sobreyectiva f: Barrios → Zonas |
| Sistemas Numéricos | IDs y distancias convertidos a bin/hex | Conversión manual decimal↔binario↔hexadecimal, codificación XOR de rutas |
| Teoría de Grafos | Red vial = grafo ponderado no dirigido | Dijkstra CH→El Campestre = 9.3 km, número cromático = 3 colores |
| Árboles | Barrios en ABB, red en MST | ABB altura 4 con búsqueda O(log n), MST = 22.8 km con 9 aristas |
| Lógica | Reglas del sistema como fórmulas | 4 proposiciones del sistema, 4 predicados con ∀ y ∃ verificados |

La jerarquía de estructuras del proyecto va de los datos más simples a los más complejos:

```
Conjuntos de barrios
    → IDs numéricos en distintas bases
        → Grafo que conecta esos barrios con distancias
            → Árbol que optimiza esa red
                → Lógica que formaliza las reglas de uso de la red
```

Cada capa usa lo que construyó la capa anterior. El grafo usa los datos de barrios y aristas definidos con conjuntos. El ABB usa los IDs que definió el módulo de sistemas numéricos. La lógica verifica predicados sobre el grafo y los conjuntos. El visualizador toma los resultados de grafos y árboles para producir los diagramas. Todo está conectado.
