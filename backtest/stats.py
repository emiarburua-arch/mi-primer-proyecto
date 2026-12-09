"""Estadísticas de un trades.csv del backtest.

Uso: python3 stats.py [results/trades.csv]  -> imprime y escribe results/summary.json
"""
import json, sys
import numpy as np
import pandas as pd

TARGET, TRAIL_DD = 3000.0, 2500.0


def prob_pass(pnl, n_sims=20000, max_trades=2000, seed=1):
    """Monte Carlo: se sacan operaciones al azar (con reposición) hasta llegar a +$3.000
    o tocar el drawdown máximo móvil de $2.500 (medido sobre el saldo de cierre)."""
    rng = np.random.default_rng(seed)
    ok = 0
    for _ in range(n_sims):
        eq = peak = 0.0
        for x in rng.choice(pnl, max_trades):
            eq += x; peak = max(peak, eq)
            if eq >= TARGET: ok += 1; break
            if eq <= peak - TRAIL_DD: break
    return ok / n_sims


def summary(df):
    r, pnl = df["R"].to_numpy(), df["neto_usd"].to_numpy()
    gross = pnl + 1.84 * df["contratos"].to_numpy()
    eq = np.cumsum(pnl)
    month = pd.to_datetime(df["fecha"]).dt.to_period("M")
    pm = df.groupby(month)["neto_usd"].sum()
    kinds = df["salidas"].apply(lambda x: "target" if "target" in x else x.split("@")[0])   # alguna salida en target, si no la del stop/tiempo
    return {
        "operaciones": int(len(df)),
        "acierto": round(float((pnl > 0).mean()), 3),
        "esperanza_R": round(float(r.mean()), 3),
        "margen95_R": round(float(1.96 * r.std(ddof=1) / np.sqrt(len(r))), 3),
        "esperanza_bruta_R": round(float(gross.mean() / 150), 3),
        "profit_factor": round(float(pnl[pnl > 0].sum() / -pnl[pnl < 0].sum()), 2),
        "neto_usd": round(float(pnl.sum()), 2),
        "max_drawdown_usd": round(float((eq - np.maximum.accumulate(np.maximum(eq, 0))).min()), 2),
        "prob_pasar_evaluacion": round(prob_pass(pnl), 3),
        "meses_positivos": f"{int((pm > 0).sum())}/{len(pm)}",
        "salidas": {k: int(v) for k, v in kinds.value_counts().items()},
        "por_direccion_R": {k: [int(len(g)), round(float(g["R"].mean()), 3)] for k, g in df.groupby("direccion")},
        "por_patron_R": {k: [int(len(g)), round(float(g["R"].mean()), 3)] for k, g in df.groupby("patron")},
    }


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "results/trades.csv"
    s = summary(pd.read_csv(path))
    print(json.dumps(s, indent=1, ensure_ascii=False))
    if len(sys.argv) <= 1:
        json.dump(s, open("results/summary.json", "w"), indent=1, ensure_ascii=False)
