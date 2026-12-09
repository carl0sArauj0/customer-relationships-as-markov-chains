# Guión de la presentación

**Tema:** Relaciones cliente–empresa como cadenas de Markov  
**Duración objetivo:** 9–10 minutos de exposición + preguntas  
**Estructura:** 12 diapositivas divididas en 3 partes, una por integrante.

> Reemplazar “Integrante 1”, “Integrante 2” e “Integrante 3” por los nombres reales. Si el tiempo es muy corto, se pueden omitir las diapositivas 6 y 9; las demás sostienen la historia completa.

| Parte | Integrante | Diapositivas | Tiempo sugerido |
|---|---|---|---|
| 1. Problema, modelo y validación | Integrante 1 | 1–4 | 3:00 |
| 2. Política óptima y costo | Integrante 2 | 5–7 | 3:00 |
| 3. Simulación, sensibilidad y conclusiones | Integrante 3 | 8–12 | 3:30 |

---

# Parte 1 · Problema, modelo y validación

## Diapositiva 1 — Portada

**Integrante 1:**

> Buenas tardes. Vamos a presentar el trabajo *Relaciones cliente–empresa como cadenas de Markov*, basado en el paper de Pfeifer y Carraway del año 2000. La pregunta central es cómo calcular el valor de vida de un cliente y cómo usar ese valor para decidir a quién seguir contactando y cuándo abandonar una relación. El trabajo incluye la reproducción del paper, una implementación propia y una extensión con simulación y análisis de sensibilidad.

## Diapositiva 2 — Problema

**Integrante 1:**

> El problema es fácil de enunciar y difícil de resolver. Una empresa de catálogo contacta a sus clientes cada periodo; cada envío tiene un costo de marketing, pero solo una fracción de los clientes responde comprando. Además, el valor de un cliente no es solo la compra de este periodo: depende de la probabilidad de que vuelva a comprar en el futuro. Esa probabilidad cambia con dos variables: la **recencia**, que es el tiempo desde la última compra, y la **frecuencia**, que es el número de compras acumuladas. La meta es calcular el LTV esperado y decidir cuándo una relación deja de ser rentable.

**Idea para enfatizar:** si solo miráramos la compra de este periodo, gastaríamos en clientes que ya no van a responder.

## Diapositiva 3 — Modelo

**Integrante 1:**

> Para modelar esa relación usamos una cadena de Markov. El estado de un cliente activo es el par (r, f): recencia y frecuencia. Hay 24 valores de recencia y 5 de frecuencia, más un estado absorbente que llamamos “ex cliente”; en total son 120 estados activos más uno absorbente, es decir, 121 estados.
>
> La transición es sencilla: con probabilidad p(r, f) el cliente compra y vuelve a recencia 1, aumentando su frecuencia; con probabilidad 1 menos p avanza a la siguiente recencia y, si llega al máximo, se convierte en ex cliente. La propiedad de Markov es la clave: el futuro depende solo del estado actual, no de la historia completa. Eso permite resumir la relación en una matriz de transición y calcular el valor esperado con álgebra matricial:
>
> V = (I − γP)⁻¹R, con γ = 1/(1+d).
>
> La política óptima se encuentra con un proceso de decisión de Markov y el algoritmo de mejora de política.

## Diapositiva 4 — Validación

**Integrante 1:**

> Antes de usar el modelo, lo validamos contra el paper. A la izquierda está el ejemplo de Jane Doe: el valor presente converge rápidamente al horizonte infinito; con T igual a 4 se obtiene 50.115 y con horizonte infinito 52.320. A la derecha está la comparación del caso del catálogo: la política actual con M igual a 2 dólares produce 69.580 en nuestra implementación, frente a 69.470 en el paper; la política óptima produce 74.596 frente a 74.523. El error absoluto máximo es de 12 centavos y el error relativo máximo es 0.16 %, atribuible al redondeo de la tabla de probabilidades a tres decimales. La política óptima coincide con la reportada.
>
> Con esto cerramos la primera parte: ya sabemos calcular el valor de un cliente. Ahora le paso a mi compañero para ver cómo se decide la política de contacto.

---

# Parte 2 · Política óptima y costo

## Diapositiva 5 — Política óptima

**Integrante 2:**

> Gracias. Ya tenemos el valor; la pregunta es qué hacer con él. La política actual de la empresa es contactar a todos los clientes activos hasta recencia 24. La política óptima que encontramos es (9, 12, 15, 16, 17): dejar de contactar después de la recencia 9 a los clientes de frecuencia 1, después de la 12 a los de frecuencia 2, y así hasta la frecuencia 5, que se contacta hasta la recencia 17.
>
> El mapa de valor muestra por qué: los estados de baja frecuencia y alta recencia tienen valor negativo; contactarlos destruye valor. En cambio, los clientes frecuentes justifican más intentos. Con M igual a 2 dólares, el LTV pasa de 69.58 a 74.60 dólares: una ganancia de 5.02 dólares por cliente, es decir, 7.2 %. La lectura gerencial es directa: más paciencia con los clientes frecuentes y corte temprano con los de baja frecuencia.

## Diapositiva 6 — Cómo se encuentra la política óptima

**Integrante 2:**

> ¿Cómo encontramos esa política? Con mejora de política. Empezamos con la política actual, evaluamos el LTV de todos los estados y, en cada estado, comparamos el valor de contactar contra el valor de abandonar. Si el valor de contactar supera el de abandonar, contactamos; si no, cortamos. Con esa política mejorada volvemos a evaluar y repetimos.
>
> En el caso de M igual a 2, la secuencia es (24,24,24,24,24) → (3,6,9,12,14) → (8,12,15,16,17) → (9,12,15,16,17). El LTV sube de 69.58 a 71.52, luego a 74.59 y finalmente a 74.60. Converge en tres mejoras. El gráfico de la derecha muestra cómo se van ajustando los cortes de cada frecuencia.

## Diapositiva 7 — Costo de marketing

**Integrante 2:**

> La política óptima depende mucho del costo. Cuando el contacto es barato, la política actual ya es casi óptima; con M igual a 1 dólar la ganancia de optimizar es de apenas 5 milésimas. Pero cuando el costo sube, la política actual se vuelve muy costosa. Con M igual a 4 dólares, la política actual rinde 29.97 dólares por cliente, menos que la compra inicial, y la política óptima rinde 63.61: más del doble, una mejora del 112 %. La política óptima corta en (2,3,4,5,6), es decir, se vuelve mucho más agresiva.
>
> El mensaje es que el costo de contacto no solo reduce el LTV; cambia radicalmente a quién vale la pena contactar. Con esto le paso a mi compañera para ver qué pasa cuando miramos clientes individuales y no solo promedios.

---

# Parte 3 · Simulación, sensibilidad y conclusiones

## Diapositiva 8 — Distribución individual

**Integrante 3:**

> Gracias. Hasta ahora hemos hablado de promedios, pero el promedio no cuenta toda la historia. Simulamos 20 000 clientes bajo la política óptima. El LTV medio es 74.88 dólares, consistente con el valor analítico de 74.60; la diferencia es error de simulación, con un z de 0.75. Sin embargo, la mediana es 44.20 dólares y el percentil 95 es 189.90. La distribución tiene una masa muy grande en el mínimo: el 63.6 % de los clientes no realiza ninguna compra futura y se queda en 44.20 dólares. El mínimo analítico es 44.196 y coincide con la mediana y el percentil 5 precisamente porque más de la mitad de los clientes se queda allí.
>
> Esto explica por qué el promedio puede ser engañoso: unos pocos clientes de alta frecuencia explican una parte desproporcionada del valor, y una mayoría no vuelve a comprar.

## Diapositiva 9 — Dinámica de la cohorte

**Integrante 3:**

> La siguiente gráfica muestra la dinámica de la cohorte. A la izquierda, la probabilidad de seguir activo; a la derecha, las compras esperadas por periodo. La política óptima mantiene activos a menos clientes y durante menos tiempo: la supervivencia cae a 0.364 en el periodo 9, justo cuando se corta a los clientes de frecuencia 1 que nunca compraron. Aun así, el LTV sube, porque se eliminan los contactos con valor esperado negativo. Es mejor tener menos relaciones activas pero más rentables.

## Diapositiva 10 — Sensibilidad

**Integrante 3:**

> También analizamos dos palancas. La primera es el costo y la tasa de descuento: en la malla evaluada, el LTV óptimo va de 62.50 a 110.15 dólares. A mayor costo o mayor descuento, el LTV cae y la política se vuelve más agresiva. La segunda es la probabilidad de recompra: un aumento de 10 % en las probabilidades eleva el LTV óptimo 6.8 %, y una reducción de 10 % lo baja 5.5 %. La retención es una palanca de valor de primer orden.

## Diapositiva 11 — Conclusiones

**Integrante 3:**

> Para cerrar, tres ideas. Primera: optimizar vale. Con M igual a 4 dólares, la política actual rinde 29.97 y la óptima 63.61, más del doble. Segunda: retener rinde. Un 10 % más de recompra eleva el LTV óptimo 6.8 %. Tercera: hay límites. El modelo supone probabilidades estacionarias, ausencia de competencia, neutralidad al riesgo y una decisión binaria de contacto. La tabla de probabilidades está agregada y redondeada.
>
> La idea central es que la cadena de Markov convierte una decisión difusa —¿a quién contactar?— en un problema de valor esperado que se puede calcular, comparar y optimizar.

## Diapositiva 12 — Gracias

**Integrante 3:**

> Muchas gracias. Quedamos atentos a sus preguntas.

---

# Preguntas posibles del profesor

## Preguntas teóricas

**1. ¿Qué es la propiedad de Markov y por qué se cumple aquí?**  
El futuro depende solo del estado actual, no de la historia completa. Aquí el estado es (r, f), que resume lo relevante para la probabilidad de compra: cuánto tiempo lleva sin comprar y cuántas veces ha comprado. Por eso no necesitamos recordar toda la secuencia de compras.

**2. ¿Por qué hay 121 estados?**  
Porque hay 24 recencias posibles y 5 frecuencias: 24 × 5 = 120 estados activos, más el estado absorbente “ex cliente”. El estado absorbente es necesario para representar que la relación termina y no genera más flujos.

**3. ¿Por qué se usa un estado absorbente?**  
Porque una vez que la empresa abandona al cliente, o que este alcanza la recencia máxima, no hay más transiciones ni recompensas. El estado absorbente cierra la cadena y permite calcular el valor esperado de forma finita.

**4. ¿De dónde sale V = (I − γP)⁻¹R?**  
Es la suma geométrica de recompensas descontadas: V = R + γPV + γ²P²V + … Entonces (I − γP)V = R y, si la matriz es invertible, V = (I − γP)⁻¹R.

**5. ¿Por qué se descuenta y cómo afecta?**  
Por el valor del dinero en el tiempo: un dólar futuro vale menos que uno de hoy. A mayor tasa de descuento, los flujos futuros pesan menos, el LTV baja y la política óptima se vuelve más agresiva.

**6. ¿Diferencia entre horizonte finito e infinito?**  
Con horizonte finito se suman T + 1 periodos; con horizonte infinito se usa la inversa de la matriz. En Jane Doe, T = 4 da 50.115 y el infinito 52.320; la diferencia es el valor de los flujos posteriores al periodo 4.

**7. ¿Por qué la política óptima es de cortes por frecuencia?**  
Porque el valor de contactar es decreciente con la recencia: si no vale la pena contactar en recencia r, tampoco en r + 1. Eso produce un corte por frecuencia. En este modelo la política óptima resultó monótona; si no lo fuera, el algoritmo igualmente puede representar una máscara de contactos.

**8. ¿Cómo converge la mejora de política?**  
En un MDP finito, cada mejora aumenta o mantiene el valor de la política y hay un número finito de políticas; por eso converge. Aquí converge en tres iteraciones: (24,…) → (3,6,9,12,14) → (8,12,15,16,17) → (9,12,15,16,17).

**9. ¿Qué supone el modelo sobre el riesgo?**  
Que la empresa es neutral al riesgo: decide con el valor esperado. Si fuera aversa, habría que incorporar una función de utilidad o una restricción de riesgo; el LTV esperado por sí solo no bastaría.

**10. ¿Por qué la frecuencia se satura en 5?**  
Para mantener finito el espacio de estados y porque el paper agrupa “5 o más”. Es una decisión de modelado: se pierde algo de detalle en clientes muy frecuentes, pero se gana tratabilidad.

## Preguntas aplicadas

**11. ¿Cómo se estimarían las probabilidades p(r, f) con datos reales?**  
Con un historial de transacciones: se define el periodo, se reconstruye el estado (r, f) al inicio de cada periodo y se registra si hubo compra al final. Luego se estima la frecuencia empírica de compra por estado, con suavizado o un modelo bayesiano jerárquico para estados con pocos datos. Hay que manejar censura y clientes nuevos.

**12. ¿Por qué el 63.6 % no vuelve a comprar?**  
Porque, bajo la política óptima, un cliente que no compra en ninguna de las recencias 1 a 9 con frecuencia 1 es abandonado en recencia 10. La probabilidad de esa cadena es el producto de (1 − p(r,1)) para r = 1,…,9, que da 0.6363. En la simulación se obtuvo 0.635.

**13. ¿Por qué la mediana y el percentil 5 coinciden?**  
Porque el 63.6 % de los clientes se concentra en el valor mínimo, 44.196 dólares. Si más del 50 % está en el mínimo, la mediana y el percentil 5 son ese mínimo.

**14. ¿Por qué con M = 4 la política actual rinde menos que la compra inicial?**  
Porque la empresa gasta 4 dólares por periodo durante hasta 24 periodos, incluso cuando el cliente ya casi no compra. El valor presente de esos envíos supera la contribución esperada de las compras futuras; el cliente que acaba de comprar aporta 60 dólares, pero el costo acumulado puede superar ese valor.

**15. ¿Por qué el LTV medio simulado no coincide exactamente con el analítico?**  
Porque la simulación es una muestra finita: 20 000 clientes. La diferencia es error de muestreo; en este caso z = 0.75, dentro de un error estándar. Con más clientes, la diferencia tendería a cero.

**16. ¿Cómo se implementaría esta política en un CRM?**  
Cada periodo se calcula (r, f) para cada cliente, se aplica la tabla de cortes y se contacta solo si r ≤ c_f. Además, se monitorea el desempeño y se reestiman las probabilidades periódicamente. Si hay presupuesto limitado, se puede ordenar por valor esperado de contacto y optimizar con una restricción.

**17. ¿Qué limitaciones tiene el modelo?**  
Probabilidades estacionarias, clientes homogéneos dentro del estado, ausencia de competencia, neutralidad al riesgo y decisión binaria. La tabla está agregada y redondeada. No modela efectos dinámicos de la frecuencia de contacto ni cambios de creatividad.

**18. ¿Qué extensión priorizarían?**  
Estimar p(r, f) con datos propios y ampliar el estado a RFM completo, incluyendo el valor monetario. También se podría incorporar presupuesto, canales o un modelo bayesiano para cuantificar la incertidumbre.

**19. ¿Por qué no contactar a todos si el LTV es positivo?**  
Porque el LTV es un promedio y el costo es marginal. En estados con valor esperado negativo, contactar destruye valor. La política óptima compara el beneficio esperado de contactar contra el costo de hacerlo, no solo el LTV promedio.

**20. ¿Cómo se valida la política antes de implementarla?**  
Con un conjunto de validación: se estiman las probabilidades en una muestra y se evalúa la política en otra; se compara contra la política actual y contra heurísticas; se revisa calibración, lift y valor incremental. También se puede hacer un piloto aleatorizado.

---

# Consejos de exposición

- **No leer las diapositivas:** cada una tiene una idea; el guión es una guía, no un texto para memorizar.
- **Señalar la gráfica:** en la diapositiva 5, recorrer con el dedo la frontera de cortes; en la 8, señalar el pico de 44.20 y la cola derecha.
- **Una cifra por idea:** 69.58 → 74.60 (+7.2 %); 63.6 % en el mínimo; 29.97 → 63.61 con M = 4.
- **Transiciones:** “ya sabemos calcular el valor, ahora veamos qué hacer con él”; “el promedio no cuenta toda la historia”; “cerramos con tres ideas”.
- **Si falta tiempo:** omitir la diapositiva 6 (detalle del algoritmo) y la 9 (cohorte); mantener 2, 3, 5, 8, 10 y 11.
- **Si sobra tiempo:** explicar la diferencia entre LTV medio y mediano, y el experimento de sensibilidad a la recompra.
- **Para las preguntas:** si no se sabe algo, decirlo y proponer cómo se investigaría; es mejor que inventar.
