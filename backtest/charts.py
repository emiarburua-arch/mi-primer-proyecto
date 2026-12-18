"""Gráficos M3 de operaciones del backtest para validarlas visualmente.
Uso: python3 charts.py idx1 idx2 ...  (índices de results/trades.csv)
Cada gráfico numera las velas respecto a la de entrada (E = 0, +1, +2… / −1, −2…)."""
import sys, os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mes_backtest as mb

NY = mb.NY
df = pd.read_csv("results/trades.csv")
m1 = mb.load_minutes()
m3 = mb.resample(m1, 3)
m3["ny"] = m3.index.tz_convert(NY)
os.makedirs("results/charts", exist_ok=True)

for idx in map(int, sys.argv[1:]):
    t = df.iloc[idx]
    d = pd.Timestamp(t.fecha).date()
    day = m3[(m3.ny.dt.date == d) & (m3.ny.dt.hour * 60 + m3.ny.dt.minute >= 8 * 60 + 30)
             & (m3.ny.dt.hour * 60 + m3.ny.dt.minute < max(11 * 60 + 33, int(t.hora_salida_NY[:2]) * 60 + int(t.hora_salida_NY[3:]) + 15))]
    fig, ax = plt.subplots(figsize=(15, 6.5), dpi=110)
    for x, r in enumerate(day.itertuples()):
        col = "#2ca02c" if r.close > r.open else ("#d62728" if r.close < r.open else "#777")
        ax.vlines(x, r.low, r.high, color=col, lw=0.8)
        ax.add_patch(plt.Rectangle((x - 0.35, min(r.open, r.close)), 0.7, max(abs(r.close - r.open), 0.05), color=col))
    times = list(day.ny.dt.strftime("%H:%M"))
    step = max(5, len(times) // 25)
    ax.set_xticks(range(0, len(times), step)); ax.set_xticklabels(times[::step], rotation=45, fontsize=8)
    cash = times.index("09:30") if "09:30" in times else 0
    ax.axvline(cash, color="#888", ls=":", lw=1)
    op = day.iloc[cash].open
    ent_t = pd.Timestamp(t.fecha + " " + t.hora_entrada_NY)
    sd = t.stop_dia * 0.25; dirn = 1 if t.direccion == "L" else -1
    lines = [(op, "Apertura hoy", "#1f77b4", "-"), (t.entrada, "Entrada", "black", "-"),
             (t.stop, "Stop", "#d62728", "--"), (t.entrada + dirn * 2 * sd, "2R", "#2ca02c", "--"),
             (t.entrada + dirn * 3 * sd, "3R", "#2ca02c", ":")]
    if not pd.isna(t.nivel_giro):
        lines.append((t.nivel_giro, "Nivel giro", "#ff7f0e", "-"))
    xs = [i for i, s in enumerate(times) if s == t.inicio_patron_NY]
    xg = [i for i, s in enumerate(times) if s == t.vela_gatillo_NY]
    if xs and xg:
        ax.axvspan(xs[0] - 0.5, xg[0] + 0.5, color="#ffd54f", alpha=0.18)
        ax.text(xs[0], ax.get_ylim()[0], " patrón", fontsize=8, color="#8a6d00", va="bottom")
        ax.axvline(xg[0], color="#8a6d00", lw=0.8)
    if not pd.isna(t.objetivo):
        lines.append((t.objetivo, "Objetivo", "#9467bd", "-"))
    for y, lab, c, ls in lines:
        ax.axhline(y, color=c, ls=ls, lw=1)
        ax.text(len(times) - 0.5, y, f" {lab} {y:.2f}", va="center", fontsize=8, color=c)
    hh = t.hora_entrada_NY
    xe = max(i for i, s in enumerate(times) if s <= hh)
    ax.annotate("entrada", (xe, t.entrada), xytext=(xe - 6, t.entrada + dirn * 4 * sd),
                arrowprops=dict(arrowstyle="->"), fontsize=9)
    # numeración de velas respecto a la vela de entrada (0) para que el feedback sea preciso
    ylo = ax.get_ylim()[0]
    for x in range(max(0, xe - 12), min(len(times), xe + 21)):
        n = x - xe
        ax.text(x, ylo, "E" if n == 0 else f"{n:+d}", ha="center", va="bottom", fontsize=6.5,
                color="black" if n == 0 else "#555", weight="bold" if n == 0 else "normal")
    ax.set_title(f"#{idx}  {t.fecha}  {t.patron}+{t.gatillo}  {'Largo' if dirn == 1 else 'Corto'}  "
                 f"stop {t.stop_dia} t  ·  {t.salidas}  ·  {t.neto_usd:+.2f} $ ({t.R:+.2f} R)", fontsize=10)
    ax.set_xlim(-1, len(times) + 12)
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(f"results/charts/op_{idx:03d}.png")
    plt.close(fig)
    print("ok", idx)
