# Guión de la presentación

**Tema:** Relaciones cliente–empresa como cadenas de Markov  
**Duración objetivo:** **7:00 minutos** de exposición + preguntas  
**Estructura:** 12 diapositivas divididas en 3 partes, una por integrante.

> Los tiempos están calculados para hablar sin leer, a un ritmo pausado de 115–125 palabras por minuto y con pausas para señalar las gráficas. Ensayar con cronómetro. Si falta tiempo, omitir la diapositiva 6 (algoritmo) y la 9 (cohorte); mantener 2, 3, 5, 8, 10 y 11.

| Parte | Integrante | Diapositivas | Tiempo | Enfoque |
|---|---|---|---|---|
| 1. Problema, modelo y validación | **Alhim Zahir Velasquez Giraldo** | 1–4 | 2:25 | Conceptos y modelo |
| 2. Política óptima y costo | **Samuel Gerard Alape Hastamorir** | 5–7 | 2:15 | Algoritmo y decisión |
| 3. Simulación, sensibilidad y conclusiones | **Carlos Ernesto Araújo Romero** | 8–12 | 2:20 | Narrativa y gráficas |

> La parte de Carlos es la más **narrativa y visual**: no desarrolla el algoritmo, sino que interpreta la simulación, la sensibilidad y el cierre. Es la parte más sencilla de exponer.

---

# Parte 1 · Problema, modelo y validación

**Alhim Zahir Velasquez Giraldo — 2:25**

## Diapositiva 1 — Portada · 0:00–0:15

> Buenas tardes. Presentamos *Relaciones cliente–empresa como cadenas de Markov*, basado en el paper de Pfeifer y Carraway del año 2000. Veremos cómo calcular el valor de vida de un cliente y cómo usar ese valor para decidir a quién contactar y cuándo abandonar una relación.

## Diapositiva 2 — Problema · 0:15–0:50

> Una empresa de catálogo contacta a sus clientes cada periodo. Cada envío cuesta, pero solo una fracción responde comprando. El valor de un cliente no es solo la compra de hoy: depende de la probabilidad de compras futuras, y esa probabilidad cambia con la **recencia** —el tiempo desde la última compra— y la **frecuencia** —las compras acumuladas—. La meta es calcular el LTV esperado y decidir cuándo una relación deja de ser rentable.

**Dirección:** señalar las tres tarjetas y detenerse en “el valor es futuro”.

## Diapositiva 3 — Modelo · 0:50–1:45

> Modelamos la relación como una cadena de Markov. El estado es el par (r, f): recencia y frecuencia. Hay 24 recencias, 5 frecuencias y un estado absorbente, “ex cliente”: en total, 121 estados. Con probabilidad p(r, f) el cliente compra y vuelve a recencia 1, aumentando su frecuencia; si no compra, avanza en recencia y, al llegar al máximo, se convierte en ex cliente. La propiedad de Markov permite resumir todo en la matriz de transición. El valor esperado se calcula como V = (I − γP)⁻¹R, con γ = 1/(1+d). La política óptima se obtiene con mejora de política.

**Dirección:** recorrer el diagrama de izquierda a derecha: compra, avance y estado absorbente.

## Diapositiva 4 — Validación · 1:45–2:25

> Antes de usar el modelo, lo comparamos con el paper. En Jane Doe, con T igual a 4 obtenemos 50.115 y con horizonte infinito 52.320. En el catálogo, la política actual da 69.580 frente a 69.470 del paper, y la óptima 74.596 frente a 74.523. El error máximo es de 12 centavos, un 0.16 %, por el redondeo de la tabla a tres decimales. La política óptima coincide con la reportada. Con esto ya sabemos calcular el valor; Samuel explica cómo decidir.

**Transición:** “ya sabemos calcular el valor; ahora veamos qué hacer con él”.

---

# Parte 2 · Política óptima y costo

**Samuel Gerard Alape Hastamorir — 2:15**

## Diapositiva 5 — Política óptima · 2:25–3:20

> Gracias. La política actual contacta a todos hasta recencia 24. La política óptima es (9, 12, 15, 16, 17): dejar de contactar después de la recencia 9 a los clientes de frecuencia 1, después de la 12 a los de frecuencia 2, y hasta la 17 a los de frecuencia 5. El mapa de valor muestra por qué: baja frecuencia con alta recencia tiene valor negativo; contactar allí destruye valor. Con M igual a 2 dólares, el LTV pasa de 69.58 a 74.60: una ganancia de 5.02 dólares por cliente, el 7.2 %. La lectura es clara: más paciencia con los frecuentes, corte temprano con los de baja frecuencia.

## Diapositiva 6 — Cómo se encuentra · 3:20–4:05

> La encontramos con mejora de política. Evaluamos la política, comparamos en cada estado el valor de contactar contra el de abandonar, y actualizamos. La secuencia es (24,24,24,24,24) → (3,6,9,12,14) → (8,12,15,16,17) → (9,12,15,16,17), y el LTV sube de 69.58 a 71.52, luego a 74.59 y finalmente a 74.60. Converge en tres mejoras. El gráfico de la derecha muestra cómo se ajustan los cortes.

## Diapositiva 7 — Costo · 4:05–4:40

> El costo cambia la decisión. Con M igual a 1 dólar, la ganancia de optimizar es casi nula. Con M igual a 4, la política actual rinde 29.97 y la óptima 63.61: más del doble, un 112 %. La política óptima corta en (2,3,4,5,6). El costo no solo baja el LTV: cambia a quién vale la pena contactar. Carlos muestra ahora la mirada individual.

**Transición:** “el promedio no cuenta toda la historia”.

---

# Parte 3 · Simulación, sensibilidad y conclusiones

**Carlos Ernesto Araújo Romero — 2:20**

## Diapositiva 8 — Distribución · 4:40–5:25

> Gracias. Hasta aquí hemos hablado de promedios, pero el promedio no cuenta toda la historia. Simulamos 20 000 clientes bajo la política óptima. El LTV medio es 74.88, consistente con el valor analítico de 74.60; la diferencia es error de simulación, con un z de 0.75. Pero la mediana es 44.20 y el percentil 95 es 189.90. El 63.6 % de los clientes no realiza ninguna compra futura y se queda en 44.20. El mínimo analítico es 44.196 y coincide con la mediana y el percentil 5 porque más de la mitad de los clientes está allí. Unos pocos clientes frecuentes explican gran parte del valor.

**Dirección:** señalar el pico de 44.20 y la cola derecha.

## Diapositiva 9 — Cohorte · 5:25–5:55

> La cohorte muestra la dinámica. La política óptima mantiene activos a menos clientes: la supervivencia cae a 0.364 en el periodo 9, cuando se corta a los de frecuencia 1 que no compraron. Aun así, el LTV sube, porque se eliminan los contactos con valor esperado negativo.

## Diapositiva 10 — Sensibilidad · 5:55–6:25

> Dos palancas. La primera es costo y descuento: el LTV óptimo va de 62.50 a 110.15. La segunda es la recompra: un aumento del 10 % eleva el LTV óptimo 6.8 %, y una reducción del 10 % lo baja 5.5 %. Retener es una palanca de valor de primer orden.

## Diapositiva 11 — Conclusiones · 6:25–6:55

> Tres ideas. Primera: optimizar vale. Con M igual a 4, la política actual rinde 29.97 y la óptima 63.61, más del doble. Segunda: retener rinde; un 10 % más de recompra eleva el LTV 6.8 %. Tercera: hay límites; el modelo supone probabilidades estacionarias, ausencia de competencia, neutralidad al riesgo y decisión binaria. La cadena de Markov convierte una decisión difusa en un problema de valor esperado que se puede calcular, comparar y optimizar.

## Diapositiva 12 — Gracias · 6:55–7:00

> Muchas gracias. Quedamos atentos a sus preguntas.

---

# Preguntas posibles del profesor

> Estas preguntas no están incluidas en los 7 minutos; son material de preparación.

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
