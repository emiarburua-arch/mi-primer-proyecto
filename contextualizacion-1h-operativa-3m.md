# Cómo contextualizar en 1 hora para operar en 3 minutos

Investigación del 2 de enero de 2027. Combina fuentes publicadas y una prueba propia con datos de mercado.

## Conclusión

1. **El contexto que mejor funcionó en los dos últimos meses fue precio frente a la EMA20 de 1h + lado del VWAP de la sesión, los dos en la misma dirección.** Las entradas a favor ganaron de media +0,18R y las entradas en contra perdieron 0,14R, con costes.
2. **No es una ventaja demostrada.** El resultado depende de pocos días y no supera la corrección por haber probado 23 contextos. En 2 años de datos, ninguna lectura de 1h predijo por sí sola hacia dónde iba el precio.
3. **Usa la vela de 1h para descartar operaciones, no para predecir.** Lo más útil fue evitar las entradas en contra.
4. **Añadir el 15m no mejoró el resultado.** 1h + VWAP fue suficiente.

*R es el riesgo de la operación: si arriesgas 100 €, +0,18R son 18 €.*

## El método, paso a paso

Cada paso indica su respaldo: **[probado]** en mi prueba, **[publicado]** en estudios o **[práctica]** si es criterio habitual sin prueba sólida.

### 1. Antes de abrir: noticias y niveles
- Anota las noticias del día. Los datos macro cambian la volatilidad y el impacto de las órdenes. **[publicado]**
- Marca pocos niveles: máximo, mínimo y cierre de ayer, los dos últimos giros claros de 1h y los números redondos cercanos.
- Trátalos como zonas donde el precio puede frenarse, no como señales de entrada. En divisas, los niveles publicados por las mesas ayudaron a anticipar pausas intradía, con una fuerza que variaba según la firma y el par. **[publicado]**
- Estar por encima del máximo o por debajo del mínimo de ayer no dio ventaja direccional por sí solo. **[probado]**

### 2. Primera hora: observar
- Deja cerrar la primera hora (9:30–10:30 de Nueva York) y marca su máximo y su mínimo.
- En índices, el precio salió de ese rango el 96 % de los días y por los dos lados el 20 %. **[probado, 2 años]**
- Que rompa es lo normal, así que la ruptura por sí sola no es una señal.

### 3. Dirección: dos preguntas
Usa siempre la **última vela de 1h cerrada**. La vela en formación cambia y engaña.

| Última vela de 1h cerrada | Precio frente al VWAP | Contexto | Qué hacer en 3m |
|---|---|---|---|
| Sobre la EMA20 | Encima | Alcista | Solo largos |
| Bajo la EMA20 | Debajo | Bajista | Solo cortos |
| No coinciden | No coinciden | Mixto | No operar, o esperar |

El contexto mixto dio +0,04R de media, casi nada. **[probado]**

### 4. Ubicación: ¿hay espacio?
- Mide la distancia desde tu entrada hasta el siguiente nivel de 1h.
- Si no cabe al menos 2 veces tu riesgo, descarta la operación. **[práctica]**

### 5. Hora del día
| Hora de entrada (Nueva York), a favor del contexto | Diciembre, 3m | Noviembre, 5m |
|---|---|---|
| 10:30–11:30 | +0,43R | +0,26R |
| 11:30–13:30 | +0,24R | +0,22R |
| 13:30–15:00 | +0,07R | −0,11R |

El patrón se repitió en los dos meses, pero lo miré después de ver los resultados. Es una hipótesis por confirmar. **[probado, exploratorio]**

### 6. Entrada en 3 minutos
Probé dos entradas, con stop de 2 ATR(14) de 3m, objetivo de 2R y cierre al final del día:

| Entrada a favor del contexto | Diciembre, 3m | Noviembre, 5m |
|---|---|---|
| **Ruptura:** cierre fuera del rango de las 10 velas anteriores | +0,27R | +0,07R |
| **Retroceso:** el precio vuelve a cruzar la EMA20 de 3m hacia el contexto | +0,15R | +0,17R |

Ninguna fue mejor en ambos meses. Elige una y no las mezcles.

### 7. Cuándo deja de valer el contexto
Pasa a mixto si una vela de 1h cierra al otro lado de su EMA20, si el precio se asienta al otro lado del VWAP o si sale una noticia importante. **[práctica]**

## Resultados por contexto

Noviembre y diciembre juntos, 8.161 entradas en 39 sesiones. "Diferencia" es a favor menos en contra.

| Contexto | A favor | En contra | Diferencia | Intervalo 95 % |
|---|---|---|---|---|
| **EMA20 1h + VWAP** | +0,18R | −0,14R | **0,32R** | 0,04 a 0,58 |
| EMA20 1h + EMA20 15m + VWAP | +0,15R | −0,13R | 0,28R | −0,03 a 0,57 |
| Fuera del rango de la primera hora | +0,10R | −0,14R | 0,24R | −0,20 a 0,62 |
| Estructura 1h + VWAP | +0,15R | −0,08R | 0,23R | −0,10 a 0,53 |
| Solo VWAP | +0,14R | −0,08R | 0,22R | −0,01 a 0,46 |
| EMA20 1h + EMA20 15m | +0,13R | −0,07R | 0,20R | −0,04 a 0,44 |
| Solo EMA20 1h | +0,13R | −0,06R | 0,19R | −0,03 a 0,40 |
| Color de la última vela de 1h | +0,13R | −0,06R | 0,18R | 0,05 a 0,32 |
| Solo estructura 1h (rotura de giros) | +0,07R | +0,01R | 0,06R | −0,18 a 0,29 |
| EMA20 frente a EMA50 en 1h | +0,08R | +0,01R | 0,07R | −0,22 a 0,37 |

Un intervalo que incluye el 0 es compatible con que no haya ventaja.

### Por qué hay que ser prudente con el ganador
- **Pocos días lo sostienen.** Ganó en 17 de 39 sesiones. Sin los 3 mejores días de cada mes, diciembre baja a +0,04R y noviembre a −0,12R.
- **Probé muchos contextos.** Al corregir por ello, ninguno es estadísticamente significativo (p = 0,55 para el ganador y 0,23 para el mejor).
- **En 2 años no predice.** Medí hacia dónde iba el precio desde cada cierre de 1h hasta el final del día, en 484 sesiones. Ningún contexto se distinguió de cero.

## Qué dicen las fuentes

| Idea | Evidencia | Lectura |
|---|---|---|
| Tendencia del día: VWAP y "zona de ruido" | SPY 2007–2024: Sharpe de 1,33 neto según sus autores. Una réplica informal obtuvo menos | Lo mejor respaldado, aunque no es una operativa de 3m |
| Inercia hacia el cierre | Estudios académicos en ETF y más de 60 futuros: el movimiento del día predice la última media hora | Efecto real pero pequeño |
| Ruptura del rango de apertura | En acciones con volumen inusual, Sharpe de 2,81 según sus autores. En índices, una réplica quedó en cero tras costes y otra falló fuera de muestra | No la uses a ciegas en índices |
| Filtro de tendencia de marco superior | Una prueba en oro: menos caída máxima y +0,01R a favor frente a −0,12R en contra | Coincide con mi prueba: evita pérdidas más que crear ganancias |
| Perfil de mercado, equilibrio y desequilibrio | Marco descriptivo de Steidlmayer y Dalton. No encontré pruebas de rentabilidad | Útil para describir el día |
| Smart Money (order blocks, FVG) | No encontré validación académica. Una simulación vio huecos rellenados igual que niveles al azar | No bases el contexto en esto |
| Reglas técnicas en general | En futuros de EE. UU. 1985–2004, sin rentabilidad general tras corregir por pruebas múltiples | El coste y el exceso de pruebas borran ventajas |
| Resultados de operadores reales | Brasil: el 97 % de quienes persistieron más de 300 días perdió dinero | Practica en simulado antes de arriesgar |

## Enero de 2027: fechas que cambian el contexto

Empleo: viernes 8, 8:30. IPC: miércoles 13, 8:30. Fed: 26–27, decisión el 27 a las 14:00. Horas de Nueva York. Proceden de calendarios de terceros; **confírmalas en las webs oficiales de BLS y la Fed**.

## Ficha para cada operación

1. ¿Hay noticia importante cerca? Si la hay, no opero.
2. ¿Ha cerrado la primera hora?
3. ¿La última vela de 1h cerrada y el VWAP apuntan al mismo lado?
4. ¿Caben 2R hasta el siguiente nivel de 1h?
5. ¿Hay entrada de 3m en esa dirección?

Un "no" en las preguntas 2 a 5 significa no operar. Apunta también las operaciones descartadas: con 100 o más podrás ver si el filtro te ayuda a ti.

## Cómo se hizo la prueba y sus límites

- **Activos:** QQQ, SPY, DIA, IWM, GLD, USO, NVDA, TSLA, AAPL, AMD, META, AMZN y MSFT. Datos de Yahoo Finance en horario regular.
- **Periodos:** 3m del 4 al 31 de diciembre (19 sesiones). Para noviembre (5 nov–3 dic, 20 sesiones) solo había velas de 5m. Velas de 1h desde enero de 2025.
- **Sin futuros ni divisas.** Yahoo no dio datos de 1 minuto de futuros. Las velas de 1h de los ETF empiezan a las 9:30 y las de futuros suelen empezar en punto, así que la EMA20 no será idéntica.
- **Costes:** 0,01 % por operación completa. Con un spread mayor, el resultado empeora.
- **Activos muy relacionados:** muchas entradas del mismo día son casi la misma apuesta. Por eso los intervalos se calculan por días.
- **No probado:** los pasos 4 y 7, el perfil de volumen y el filtro de noticias.
- **Fuentes:** la red de la sesión bloqueó varias páginas, así que los datos publicados salen de resúmenes y extractos de búsqueda, no de los textos completos.

Esto es información educativa, no asesoramiento financiero.

## Fuentes

- [Beat the Market, SPY intradía (SFI)](https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy) y [réplica informal en TradingView](https://in.tradingview.com/script/gJeM3LZ5-Out-of-the-Noise-Intraday-Strategy-with-VWAP-YuL)
- [Market Intraday Momentum](https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414) y [Hedging Demand and Market Intraday Momentum](https://www3.nd.edu/~zda/intramom.pdf)
- [Ruptura de apertura en acciones con volumen inusual](https://ideas.repec.org/p/chf/rpseri/rp2498.html)
- [Réplica en cinco índices](https://www.mql5.com/en/blogs/post/776235) y [prueba en Nasdaq-100 fallida fuera de muestra](https://www.quantconnect.com/forum/discussion/21814/opening-range-breakout-on-nasdaq-100-futures-pre-registered-replicated-with-real-orders-failed-out-of-sample/)
- [Filtro de tendencia superior en oro](https://www.mql5.com/en/blogs/post/788139)
- [Osler: soportes y resistencias intradía (Fed de Nueva York)](https://www.newyorkfed.org/research/epr/00v06n2/0007osle.html)
- [Noticias macro y E-mini S&P 500 (Takahashi)](https://arxiv.org/abs/2508.06788v4)
- [Perfil de mercado (Topstep)](https://www.topstep.com/blog/intro-to-auction-market-theory-and-market-profile)
- [¿Funciona Smart Money Concepts?](https://thortradecopier.com/blog/does-ict-smart-money-concepts-work)
- [Park e Irwin: reglas técnicas en futuros](https://ageconsearch.umn.edu/record/19039/files/cp05pa01.pdf)
- [Day Trading for a Living?](https://econpapers.repec.org/RePEc:spa:wpaper:2019wpecon47)
- [Calendario económico de enero de 2027](https://waypointquant.com/calendar/2027/january)
