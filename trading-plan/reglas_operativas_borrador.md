# Reglas operativas MES — borrador de la entrevista

Notas de la entrevista con el trader para definir cada regla de forma objetiva
(objetivo: poder testear la esperanza matemática). Se completa ronda a ronda.

## Ronda 1 — Contexto

### Módulo mínimo (definición del trader, 02/12/2026)
- Un módulo mínimo está formado por al menos **dos impulsos y una corrección**.
- **Alcista:** impulso a→b · corrección b→c **sin perforar a** · impulso c→d **superando b**.
  La superación de **b** confirma el módulo mínimo alcista.
- **Bajista:** simétrico (pendiente de confirmar).
- **Una sola vela cerrada** puede ser un impulso o una corrección. Solo cuentan velas cerradas.

Precisiones (respuestas 1a–1g):
- **Todo se mide con cierres** de vela (no mechas).
- **Superar b** = una vela **cierra** por encima de b. **Perforar a** = una vela **cierra** por debajo de a.
- **Fin del impulso (alcista):** la primera vela que cierra **roja** *después* de que el impulso haya
  roto (cerrado por encima de) el máximo anterior. Las velas rojas que aparecen **antes** de romper el
  máximo anterior **no** terminan el impulso. Un impulso es una seguidilla de velas que rompen el
  máximo anterior, aunque haya alguna roja en medio.
- **Si la corrección cierra por debajo de a:** el módulo se anula y el cierre más bajo pasa a ser el nuevo a.
- **Punto c = punto de control (PC)**: es el pivote que se protege con el stop y con el trailing.
- **Encadenamiento:** al confirmarse el módulo, **c pasa a ser el nuevo a** y **d el nuevo b**.
- Velas interiores / doji: se tratan solo por su color y su cierre (ver 1a).

### Algoritmo propuesto (alcista) — pendiente de validar con el ejemplo numérico
1. Se conocen a y b (cierres).
2. Mientras no haya un cierre > b: c = cierre más bajo desde b. Si algún cierre < a → módulo anulado (nuevo a = ese cierre más bajo).
3. Primer cierre > b → módulo **confirmado**.
4. El impulso sigue hasta la primera vela que cierra roja; d = cierre más alto del impulso.
5. Nuevo a = c, nuevo b = d. Volver al paso 2.

### Validación con gráfico (02/12/2026)
El trader marcó un ejemplo (puntos 1–11) que confirma el algoritmo:
- Alcista: módulos 1-2-3(-4), 3-4-5(-6), 5-6-7(-8). Las velas rojas y verdes mezcladas dentro de una
  corrección (2→3, 4→5) son **la misma corrección** hasta que un impulso cierre por encima del b anterior.
- Giro: 8→9 es la corrección alcista y a la vez el **primer impulso bajista**; 9→10 corrección bajista
  (no supera 8); 10→11 cierra por debajo de 9 → **módulo bajista confirmado** (a=8, b=9, c=10, d=11).
- El módulo bajista es el espejo exacto del alcista.

### Estados de la estructura (respuesta 1k)
- Para que haya estructura (alcista o bajista) hace falta **al menos un módulo mínimo** confirmado en esa dirección.
- Si se **rompe (cierre) el punto de control** de la estructura vigente y todavía no hay un módulo mínimo
  en la dirección contraria → **sin estructura definida**.
- Máquina de estados: EA → (cierre bajo el PC alcista) → SIN ESTRUCTURA → (módulo bajista confirmado) → EB.
  (y el espejo para EB → EA).

- **Sin estructura definida no se opera.**
- Para pasar a la estructura contraria hacen falta **las dos condiciones**: cierre que rompe el PC vigente
  **y** un módulo mínimo confirmado en la nueva dirección (el módulo puede usar puntos anteriores a la rotura,
  como 8-9-10-11 en el ejemplo). Interpretación: no importa cuál ocurra primero; la estructura cambia cuando
  se cumplen ambas.
- Desde "sin estructura" se puede volver a la misma dirección si se confirma un módulo nuevo en esa dirección.
- Anular un módulo (cierre bajo a) equivale a romper el PC, porque en el encadenamiento a = PC.
- Vela que cierra igual que abre: el trader dice que no es relevante. Criterio por defecto para el test:
  no termina un impulso ni una corrección (se trata como neutra).
- **Las reglas del módulo son iguales en todas las temporalidades (W1, M30, M3).**

**Definición de módulo mínimo y estructura: CERRADA.**

### Desequilibrio W1
- Se marca cuando se **confirma un módulo mínimo semanal** (cierre semanal por encima de b / por debajo en bajista).
- Nivel = **apertura de la primera vela del impulso c→d** (la vela semanal siguiente a c).
- Deja de valer cuando una **vela semanal cierra al otro lado**.
- Se mantienen los **2 más cercanos por encima y los 2 más cercanos por debajo** del precio (si existen).

### Aperturas cash (M30)
- Apertura cash = **open de la vela M30 de las 9:30 de Nueva York** (15:30 CET).
- **Rota** = una vela M30 **cierra** al otro lado. Una rotura el mismo día de su formación no cuenta.
- **Testear** = alcanzar el nivel (tocarlo o perforarlo con la mecha) pero cerrar del mismo lado.
- **Apertura de hoy**: con EA solo se toman largos con el precio por encima (cortos por debajo con EB).
  También es el objetivo de las operaciones de giro, que deben darse sobre una apertura cash anterior no rota.

### Hipótesis / filtro de recorrido
- Con EA y el precio por debajo de la apertura de hoy: no se opera (espejo con EB).
- **Filtro de recorrido**: el nivel objetivo debe dejar entrar **al menos el primer target** (R2) del stop del día.
- **R se mide sobre el stop del día** (fijado antes de la sesión por ATR), no sobre la distancia real.
  Ej.: stop del día 60 ticks → 2:1 = 120 ticks, 3:1 = 180 ticks desde la entrada.
- Si el objetivo (apertura no rota / desequilibrio W1) está **antes del 2:1** → no se entra.
- Si el objetivo está entre 2:1 y 3:1 (ej. 2,5:1) → el contrato del 2:1 sale en 2:1 y el del 3:1 se
  coloca **justo en el objetivo** (2,5:1).

### Horario
- El trader anota en **hora de Buenos Aires (UTC−3, sin horario de verano)**.
- Ventana = 9:30–11:00 de Nueva York → **11:30–13:00 Buenos Aires** cuando EE. UU. está en horario de invierno
  (noviembre–marzo) y **10:30–12:00** cuando está en horario de verano (marzo–noviembre).
- Lectura del ATR M30: 1 h antes del cash → 10:30 BA (invierno EE. UU.) / 9:30 BA (verano EE. UU.).

## Ronda 2 — Patrones en M3

### ESTRUC (estructura)
- La corrección d→e solo debe **no cerrar más allá de c** (el nuevo a); no hay otro límite.
- Requiere un **módulo mínimo M3 confirmado** (a-b-c-d) **en la misma dirección que la estructura M30**.
- La entrada se busca **al inicio del impulso siguiente E→F**: tras la corrección d→e, con el gatillo (VC o FV).

### FACIL (facilidad)
- **Eliminado del plan** (decisión del trader, 04/12/2026). Solo se opera ESTRUC y giros.

## Stop y targets (respuestas 22–23)
- El stop es **siempre la distancia exacta del stop del día** (40 / 60 / 120 ticks) desde la entrada.
- Targets sobre el stop del día: 2:1 y 3:1 (y el 3.er contrato a la apertura no rota − 1 tick).
- Si el objetivo queda entre 2:1 y 3:1, **todos los contratos restantes** (2.º y 3.º) van al objetivo.

### Giros (Wyckoff)
- **SP (spring)**: solo alcista. **UT (upthrust)**: solo bajista. **Fll**: doble piso / doble techo (test de Wyckoff).
- Referencia Wyckoff: el SP perfora el soporte y vuelve a cerrar dentro; el UT es el espejo; el test vuelve
  al mínimo/máximo anterior, normalmente con menos volumen, sin superarlo.
- **SP / UT**: es un **conjunto de velas** (corrige la respuesta inicial "a", validado con captura 04/12/2026):
  el precio **cierra al otro lado del nivel** durante una o varias velas M3 y después **vuelve a cerrar del
  lado original** (SP: cierra por debajo y vuelve a cerrar por encima; UT: espejo).
  - Tiempo máximo cerrando al otro lado: **1 hora (20 velas M3)**. Pasado ese tiempo el nivel cuenta como roto.
  - Profundidad máxima: **15 % del rango de la sesión cash del día hasta ese momento**.
- **Fll (doble piso, alcista)**: el precio llega al nivel y rebota; vuelve a bajar y hace un segundo mínimo
  **sin cerrar por debajo del primero**. Espejo = doble techo.
  - El segundo mínimo debe quedar a **≤ 15 % del rango de la sesión cash del día hasta ese momento** del primero.
  - **Sin requisito de volumen.**
  - Entre los dos mínimos: **máximo 1 hora** (20 velas M3).
  - **Test y retesteo del nivel** (corrección del 10/12/2026 sobre el giro del 31-01-2022): los **dos** mínimos
    tienen que llegar al nivel (a ≤ 2 % del rango de la sesión o perforándolo con mecha y cerrando de vuelta).
    Un doble piso cuyo segundo mínimo se queda corto del nivel **no vale**. Si hay manipulación (mecha que
    perfora el nivel y vuelve) es mejor, pero no es obligatoria.
- **Entrada en giros**: con el gatillo (VC o FV) al inicio del impulso, **siempre que el precio haya vuelto
  del nivel testeado** (esté de nuevo del lado correcto).
- **SP/UT requiere dos testeos**: (1) una perforación (cierre al otro lado y vuelta) y (2) un segundo testeo que
  **toca** el mismo nivel o lo **perfora de nuevo y vuelve a entrar**. Después se busca el gatillo.
- **Los giros (SP, UT, Fll) se operan solo CONTRA la estructura M30**, en aperturas cash no rotas o
  desequilibrios W1, con **objetivo la apertura de la sesión cash de hoy**.
- La operativa A FAVOR de la estructura M30 es solo por **ESTRUC**.

## Gatillos y orden (respuestas 18–20, 29)
- **FV (falta de volumen)**: vela **en contra** del movimiento buscado (roja en un largo) con **menos volumen
  que cada una de las dos velas anteriores**.
- **VC (vela de confirmación)**: la **primera vela que cierra a favor** (verde en un largo) después de la corrección.
- **Orden**: 1 tick por encima del **máximo (mecha)** de la vela gatillo (por debajo del mínimo en cortos).
  Si **no se ejecuta en la vela siguiente, se cancela**.
- **Pivote dentro del stop**: el pivote (c, o el extremo del SP/UT/Fll) debe quedar dentro del stop del día.
  Si no, no se entra: se espera a que el precio avance y forme una **nueva corrección**.

### Detalles SP/UT (42–43)
- Entre la perforación y el segundo testeo: **máximo 1 hora**.
- "Tocar el mismo nivel": vale quedarse cerca, a **≤ 2 % del rango de la sesión cash** hasta ese momento.

## Ronda 3 — Gestión y casos límite
- **Break-even**: cuando sale el 1.er contrato, el stop de los demás pasa a la entrada.
- **Trailing**: luego el stop se mueve al **pivote c de cada nuevo módulo M3 confirmado**, con **1 tick de margen**.
- **Última entrada**: hasta **1 minuto antes de cumplirse 2 horas desde la apertura cash** (11:29 NY).
  (Cambia la ventana del plan de 90 min a 2 h.)
- **Una vez dentro, la operación se gestiona sola** (stop, targets, BE, trailing) aunque termine la ventana.
  **Cierre forzoso a las 17:00 de Buenos Aires** (= 20:00 UTC; 15:00 NY en invierno de EE. UU., 16:00 NY en verano).
- **Noticias**: no se entra desde 3 min antes. El mercado está **estabilizado** cuando el rango medio (ticks)
  de las velas M3 posteriores a la noticia vuelve a ser como el de antes, **hasta un 20 % mayor como máximo**.
- **Pérdida diaria**: si una operación completa ($150) superaría los −$300 del día, **no se entra**.
- **Una sola operación abierta** a la vez.
- Tras un stop, **no se reentra en el mismo patrón**: hay que esperar un patrón nuevo.
- Datos: el trader tiene algunos datos de NinjaTrader para pasar.
