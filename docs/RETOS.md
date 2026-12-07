# Catálogo de retos

Generado desde `app/grading/` con `python scripts/export_retos.py`. El servidor asigna un reto
a cada intento y lo rota con cada intento nuevo: `(attempt_number − 1 + activity_id) mod n`.

## Lógica proposicional (`logica`)

| Clave | Reto |
| --- | --- |
| `logica.sin_implicacion` | Escribe una expresión equivalente a P → Q sin usar los símbolos → ni ↔. |
| `logica.sin_conjuncion` | Escribe una expresión equivalente a ¬(P ∧ Q) sin usar el símbolo ∧. |
| `logica.sin_bicondicional` | Escribe una expresión equivalente a P ↔ Q sin usar el símbolo ↔. |
| `logica.sin_disyuncion` | Escribe una expresión equivalente a ¬(P ∨ Q) sin usar el símbolo ∨. |

## Teoría de conjuntos (`conjuntos`)

| Clave | Reto |
| --- | --- |
| `conjuntos.interseccion_2` | Define A con 4 elementos y B con 3 elementos tales que A ∩ B tenga exactamente 2 elementos. |
| `conjuntos.disjuntos` | Define dos conjuntos A y B con 3 elementos cada uno que sean disjuntos (A ∩ B = ∅). |
| `conjuntos.subconjunto` | Define A con 5 elementos y B con 2 elementos tales que B ⊆ A. |
| `conjuntos.union_7` | Define A y B con 4 elementos cada uno tales que A ∪ B tenga exactamente 7 elementos. |

## Relaciones (`relaciones`)

| Clave | Reto |
| --- | --- |
| `relaciones.equivalencia_2` | Sobre A = {1, 2, 3, 4}, define una relación de equivalencia con exactamente 2 clases. |
| `relaciones.orden_parcial` | Sobre A = {1, 2, 3}, define un orden parcial que tenga al menos un par (a, b) con a ≠ b. |
| `relaciones.no_transitiva` | Sobre A = {1, 2, 3}, define una relación reflexiva y simétrica que NO sea transitiva. |
| `relaciones.simetrica_no_reflexiva` | Sobre A = {1, 2, 3}, define una relación simétrica, no reflexiva y con al menos 2 pares. |

## Funciones (`funciones`)

| Clave | Reto |
| --- | --- |
| `funciones.inyectiva` | Con dominio A = {1, 2, 3} y codominio B = {a, b, c, d}, define una función inyectiva. |
| `funciones.sobreyectiva` | Con dominio A = {1, 2, 3, 4} y codominio B = {a, b}, define una función sobreyectiva. |
| `funciones.biyectiva` | Con dominio A = {1, 2, 3} y codominio B = {a, b, c}, define una función biyectiva distinta de 1:a, 2:b, 3:c. |
| `funciones.ninguna` | Con dominio A = {1, 2, 3} y codominio B = {x, y, z}, define una función que no sea inyectiva ni sobreyectiva. |

## Grafos (`grafos`)

| Clave | Reto |
| --- | --- |
| `grafos.arbol_5` | Construye un grafo no dirigido y conexo con 5 vértices y exactamente 4 aristas. |
| `grafos.ciclo_4` | Construye un grafo no dirigido con 4 vértices en el que todos tengan grado 2 y sea conexo (un ciclo). |
| `grafos.camino_5` | Con los vértices A, B, C y D, construye un grafo no dirigido ponderado, sin arista directa A-D, en el que el camino más corto de A a D cueste exactamente 5. |
| `grafos.euler` | Construye un grafo no dirigido y conexo con 4 vértices que tenga un camino de Euler pero no un circuito de Euler. |

## Árboles (`arboles`)

| Clave | Reto |
| --- | --- |
| `arboles.altura_3` | En modo ABB, escribe un orden de inserción de los valores 1 a 7 que produzca un árbol de altura 3. |
| `arboles.degenerado` | En modo ABB, inserta 5 valores distintos de forma que el árbol tenga altura 5. |
| `arboles.preorden` | En modo ABB, escribe un orden de inserción cuyo recorrido en preorden sea 4, 2, 1, 3, 6, 5, 7. |

## Conteo (`conteo`)

| Clave | Reto |
| --- | --- |
| `conteo.comite` | ¿De cuántas formas se puede elegir un comité de 3 personas entre 8? Configura el tipo de conteo, n y r. |
| `conteo.cargos` | ¿De cuántas formas se pueden asignar presidente, secretario y tesorero entre 10 personas? Configura el tipo, n y r. |
| `conteo.manos` | ¿Cuántas manos de 5 cartas se pueden formar con 12 cartas distintas? Configura el tipo, n y r. |
| `conteo.podio` | ¿De cuántas maneras pueden ocupar 4 de 6 corredores los primeros 4 lugares? Configura el tipo, n y r. |

## Recurrencias (`recurrencias`)

| Clave | Reto |
| --- | --- |
| `recurrencias.lineal` | Configura una recurrencia lineal aₙ = c·aₙ₋₁ + d que genere 1, 3, 7, 15, 31 (al menos 5 términos). |
| `recurrencias.fibonacci` | Usa el modelo Fibonacci con a₀ = a₁ de modo que el sexto término (a₅) sea 16. Muestra al menos 6 términos. |
| `recurrencias.aritmetica` | Configura una recurrencia aₙ = aₙ₋₁ + c·n + d que genere 2, 5, 10, 17, 26 (al menos 5 términos). |

## Álgebra booleana (`booleana`)

| Clave | Reto |
| --- | --- |
| `booleana.mayoria` | Escribe una expresión con P, Q y R que sea verdadera exactamente cuando al menos dos de ellas son verdaderas. |
| `booleana.tautologia` | Escribe una tautología que use las tres variables P, Q y R. |
| `booleana.simplificar` | Simplifica (P ∧ Q) ∨ (P ∧ ¬Q): escribe una expresión equivalente que use una sola aparición de variable. |
| `booleana.contradiccion` | Escribe una contradicción que use las variables P y Q. |
