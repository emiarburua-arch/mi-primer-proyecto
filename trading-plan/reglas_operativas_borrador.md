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

Pendiente: operativa sin estructura; si un módulo contrario puede confirmarse antes de romper el PC;
si el módulo contrario puede usar puntos previos a la rotura (como 8-9-10-11); 1h; 1i; temporalidad.
