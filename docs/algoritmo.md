# Algoritmo: relaciones cliente–empresa como cadenas de Markov

> **Uso sugerido.** Este texto está escrito para incorporarse en las secciones de *Metodología* e *Implementación computacional* del informe. Las figuras y tablas se mencionan por su nombre de archivo; conviene renumerarlas según el documento final. La notación sigue a Pfeifer y Carraway (2000).
>
> **Nota LaTeX.** Las fórmulas usan `amsmath` y `amssymb` (`\mathbb`, `cases`, `\text`). En Markdown se renderizan con MathJax; si se compilan con LaTeX, hay que incluir esos paquetes.

## 1. Idea central

La relación entre una empresa y un cliente se modela como una cadena de Markov en tiempo discreto. En cada periodo (por ejemplo, cada envío de catálogo), el cliente ocupa uno de un número finito de estados; la probabilidad de pasar a otro estado depende únicamente del estado actual y no de la historia completa. Esta es la **propiedad de Markov**, que permite resumir el futuro de la relación en la posición actual del cliente dentro de la cadena.

El estado combina dos variables comerciales:

- **Recencia** $r$: número de periodos transcurridos desde la última compra. Si el cliente compró en el periodo anterior, $r=1$.
- **Frecuencia** $f$: número de compras acumuladas. El último nivel se interpreta como “ese valor o más”; en el caso de estudio, $f=5$ significa “5 o más compras”.

Además se incluye un estado absorbente, **ex cliente**, al que se llega cuando la empresa decide dejar de contactar al cliente o cuando este alcanza la recencia máxima. Una vez allí, permanece para siempre. Para el caso del catálogo, $r=1,\dots,24$, $f=1,\dots,5$, de modo que hay $24\times5=120$ estados activos más el estado absorbente: **121 estados**.

El estado inicial de un cliente que acaba de comprar es $(1,1)$. El objetivo es calcular el **valor de vida del cliente (LTV)** esperado desde ese estado y decidir, para cada estado, si conviene contactarlo o abandonarlo.

## 2. Matriz de transición

Sea $p_{r,f}$ la probabilidad de que un cliente en estado $(r,f)$ compre al final del periodo. Denotemos por $\mathbb{P}$ la probabilidad de transición y por $P$ la matriz asociada. La matriz se construye así:

$$
\mathbb{P}\bigl((r,f)\to(1,\min(f+1,F))\bigr)=p_{r,f},
$$

$$
\mathbb{P}\bigl((r,f)\to(r+1,f)\bigr)=1-p_{r,f}\quad\text{si }r<R,
$$

$$
\mathbb{P}\bigl((r,f)\to\text{ex cliente}\bigr)=1-p_{r,f}\quad\text{si }r=R,
$$

donde $R=24$ y $F=5$. El estado absorbente cumple $P_{\text{ex},\text{ex}}=1$. Cada fila de $P$ suma 1. La matriz es **dispersa por construcción**: cada estado activo tiene como máximo dos sucesores, pero se representa como una matriz densa de $121\times121$ porque el tamaño es pequeño y las operaciones de álgebra lineal son rápidas.

La probabilidad de estar en cada estado después de $t$ periodos, partiendo de una distribución inicial, es la distribución inicial multiplicada por $P^t$. Para un cliente individual, la fila correspondiente de $P^t$ es su pronóstico probabilístico de recencia y frecuencia.

## 3. Recompensas y valor de vida

Sea $NC$ la contribución neta esperada de una compra y $M$ el valor presente del gasto de marketing de un periodo. El gasto se hace a mitad del periodo, por lo que si el costo nominal es $c$, entonces

$$
M=\frac{c}{\sqrt{1+d}},
$$

con $d$ la tasa de descuento por periodo. La recompensa asociada al estado $(r,f)$ es

$$
R_{r,f}=
\begin{cases}
NC-M, & r=1,\\
-M, & r=2,\dots,R,\\
0, & \text{ex cliente}.
\end{cases}
$$

La interpretación es directa: en recencia 1 se recibe la contribución de la compra recién realizada y se paga el marketing del siguiente periodo; en recencias mayores solo se paga el marketing; y si la relación termina no hay flujo.

Formalmente, si $s_t$ es el estado en el periodo $t$, el valor de vida desde el estado $s$ es

$$
\mathrm{LTV}(s)=\mathbb{E}\left[\sum_{t=0}^{\infty}\gamma^t R_{s_t}\,\middle|\,s_0=s\right].
$$

El valor presente esperado desde cada estado, con horizonte infinito, satisface la ecuación de Bellman

$$
V=R+\gamma P V,
$$

cuya solución es

$$
V=(I-\gamma P)^{-1}R,\qquad \gamma=\frac{1}{1+d}.
$$

Para un horizonte finito $T$,

$$
V_T=\sum_{t=0}^{T}\gamma^t P^t R.
$$

La convención incluye la recompensa en $t=0$, de modo que $V_T$ contiene $T+1$ periodos. Esta es la convención que reproduce el ejemplo de Jane Doe del paper: con $T=4$ se obtiene $V_4(1)=50.115$, y con horizonte infinito $V(1)=52.320$.

## 4. Políticas de contacto

Una **política de corte** se describe con un vector $(c_1,\dots,c_F)$: para la frecuencia $f$ se contacta al cliente si $r\le c_f$, y se le abandona si $r>c_f$. La política actual de la empresa del catálogo es $(24,24,24,24,24)$: contacta a todos los clientes activos. La política óptima que se busca también es de este tipo, lo que facilita su interpretación gerencial: para cada frecuencia, hasta qué recencia vale la pena insistir.

Para evaluar una política $\pi$ se modifica la cadena: en los estados donde no se contacta, la fila de $P$ se reemplaza por una transición determinista al estado absorbente y la recompensa se hace cero. Con $P^\pi$ y $R^\pi$ así construidas,

$$
V^\pi=(I-\gamma P^\pi)^{-1}R^\pi.
$$

El LTV del cliente que acaba de comprar es el primer componente de $V^\pi$, es decir, $V^\pi(1,1)$.

## 5. Mejora de política

El problema de decidir en cada estado entre *contactar* y *abandonar* es un **proceso de decisión de Markov (MDP)**. Se resuelve con el algoritmo de mejora de política de Howard:

1. Iniciar con una política admisible, por ejemplo la actual $(24,\dots,24)$.
2. Evaluar la política: calcular $V^\pi=(I-\gamma P^\pi)^{-1}R^\pi$.
3. Para cada estado activo $s=(r,f)$, calcular el valor de contactar:
   $$
   Q^\pi(s,\text{contactar})=R_s+\gamma\sum_{s'}P_{s,s'}V^\pi(s').
   $$

   El valor de abandonar es 0.
4. Actualizar la política: contactar si $Q^\pi(s,\text{contactar})>\tau$; en caso contrario, abandonar. Se usa $\tau=0.001$ USD para no tomar decisiones basadas en diferencias menores que la precisión de la tabla de probabilidades publicada (tres decimales).
5. Repetir hasta que la política no cambie.

En pseudocódigo:

```text
entrada: P, R, gamma, politica_inicial, tolerancia tau
politica <- politica_inicial
repetir:
    V <- (I - gamma * P_politica)^(-1) * R_politica
    para cada estado activo s:
        Q(s) <- R(s) + gamma * suma_{s'} P(s,s') * V(s')
        nueva_politica(s) <- contactar si Q(s) > tau; si no, abandonar
    si nueva_politica = politica: terminar
    politica <- nueva_politica
```

El algoritmo termina en pocas iteraciones porque el espacio de políticas de corte es pequeño y la evaluación es exacta. En el caso de $M=2$ USD se obtiene la secuencia

$$
(24,24,24,24,24)\to(3,6,9,12,14)\to(8,12,15,16,17)\to(9,12,15,16,17),
$$

con valores $69.580\to71.524\to74.586\to74.596$. La última política es la reportada como óptima en el paper y mejora el LTV en \$5.016 (7.2 %) frente a la política actual.

## 6. Implementación computacional

La implementación está en Python 3.12 y se apoya en NumPy, Pandas, Matplotlib, Seaborn y Plotly. El paquete `src/mcm` separa responsabilidades:

- `chains.py`: álgebra de cadenas, evaluación de LTV y métricas de absorción.
- `catalog.py`: construcción de los 121 estados, políticas de corte, evaluación y mejora de política.
- `recency.py`: ejemplo de recencia pura (Jane Doe).
- `simulation.py`: simulación Monte Carlo de clientes individuales.
- `experiments.py`: reproducción, barridos y tablas.
- `plots.py`: figuras.

Las decisiones técnicas más relevantes son:

- **Resolver en lugar de invertir.** El sistema $(I-\gamma P)V=R$ se resuelve con `numpy.linalg.solve`, que es numéricamente más estable y rápido que calcular la inversa explícita.
- **Vectorización.** La mejora de política calcula $Q$ para los 120 estados activos con una sola multiplicación matriz–vector.
- **Máscaras booleanas.** Una política se representa como una máscara de contacto; las políticas de corte se convierten a máscara y viceversa, lo que permite verificar que la política óptima sea monótona.
- **Validación con el paper.** Las pruebas automatizadas comparan los resultados con los valores publicados.

La complejidad dominante es la solución de un sistema denso de $n=121$ ecuaciones, $O(n^3)$, repetida unas cuatro veces. En una laptop convencional el pipeline completo (reproducción, 91 optimizaciones de sensibilidad y 20 000 simulaciones) tarda pocos segundos. Para problemas con miles de estados convendría explotar la estructura dispersa de $P$ y resolver con métodos iterativos.

## 7. Validación

El ejemplo de Jane Doe se reproduce con error menor a \$0.001. En el caso del catálogo, las diferencias frente a los valores publicados son inferiores a **\$0.121**, con un error relativo máximo de **0.16 %**, atribuibles a que la tabla de probabilidades del paper está redondeada a tres decimales. Los resultados son:

| Caso | Paper (USD) | Calculado (USD) |
|---|---:|---:|
| Jane Doe, T=4, r=1 | 50.115 | 50.115 |
| Jane Doe, T = ∞, r=1 | 52.320 | 52.320 |
| Jane Doe, corte en r=4, r=1 | 53.149 | 53.149 |
| Catálogo, M = 1 USD, política actual | 89.264 | 89.383 |
| Catálogo, M = 2 USD, política actual | 69.470 | 69.580 |
| Catálogo, M = 2 USD, política (9,12,15,16,17) | 74.523 | 74.596 |

La política óptima coincide con la del paper, y el orden de magnitud y las conclusiones gerenciales se mantienen.

## 8. Limitaciones y extensiones

El modelo supone que las probabilidades $p_{r,f}$ son estacionarias, que la empresa es neutral al riesgo y que la decisión es binaria (contactar o abandonar). No incorpora competencia, heterogeneidad no observada, cambios en la creatividad de las campañas ni efectos dinámicos de la frecuencia de contacto sobre las probabilidades de compra. La tabla de probabilidades, además, está agregada y redondeada.

Como extensiones naturales se pueden mencionar: (i) ampliar el estado a un RFM completo, incluyendo el valor monetario de la última compra; (ii) estimar $p_{r,f}$ con datos transaccionales propios y modelos jerárquicos bayesianos; (iii) permitir varias acciones (no contactar, contactar con distinto costo o canal); (iv) formular el problema en tiempo continuo o como un proceso de decisión semi-Markov; (v) incorporar aversión al riesgo o restricciones presupuestales; y (vi) usar aprendizaje por refuerzo para adaptar la política con datos en línea.
