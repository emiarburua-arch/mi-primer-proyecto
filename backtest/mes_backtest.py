"""Backtest del Trading Plan MES v2 según las reglas de la entrevista
(trading-plan/reglas_operativas_borrador.md).

Uso: python3 mes_backtest.py  -> escribe results/trades.csv y results/summary.json
Datos: data/mes_1min_utc.pkl (NinjaTrader, sello = fin de la vela, UTC) y data/es_weekly.json (Yahoo).
"""
import json, math, datetime as dt
from dataclasses import dataclass, field
import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

TICK = 0.25
PT_VALUE = 5.0
RISK = 150.0
DAILY_MAX_LOSS = 300.0
COMMISSION = 1.84          # $/contrato ida y vuelta (supuesto: igual que MCL)
STOP_SLIP_TICKS = 1        # deslizamiento en salidas a mercado / stop
NY = "America/New_York"

# ---------------------------------------------------------------- datos
def load_minutes(path="data/mes_1min_utc.pkl"):
    df = pd.read_pickle(path)
    df["start"] = df["ts"] - pd.Timedelta(minutes=1)
    df = df.set_index("start").sort_index()
    return df[["open", "high", "low", "close", "volume"]]


def resample(m1, minutes):
    r = m1.resample(f"{minutes}min", label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
    r["end"] = r.index + pd.Timedelta(minutes=minutes)
    return r


def load_weekly(path="data/es_weekly.json"):
    d = json.load(open(path))["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    w = pd.DataFrame({"open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"]},
                     index=pd.to_datetime(d["timestamp"], unit="s", utc=True).tz_convert(NY).normalize())
    w = w.dropna()
    w["volume"] = 0
    return w

# ---------------------------------------------------------------- módulos mínimos (cierres)
class Tracker:
    """Módulos mínimos en una dirección (sign=+1 alcista, -1 bajista), todo con cierres.
    Bajista = misma lógica sobre x = -cierre."""

    def __init__(self, sign):
        self.s = sign
        self.phase = "search"      # search | corr | imp
        self.a = self.b = self.c = None   # (x, idx)
        self.in_imp = False
        self.hi = None
        self.active = False        # cadena confirmada y PC no roto
        self.pc = None             # (x, idx) punto de control vigente
        # info de la corrección vigente (para gatillos)
        self.corr_start = None
        self.prev_color = 0
        self.nconf = 0             # módulos confirmados seguidos (sin romper el PC)

    def color(self, o, c):
        d = self.s * (c - o)
        return 1 if d > 0 else (-1 if d < 0 else 0)

    def update(self, i, o, c):
        """Devuelve evento: None | 'confirm' | 'broken'."""
        x = self.s * c
        col = self.color(o, c)
        ev = None
        if self.phase == "search":
            if self.a is None or (self.hi is None and x < self.a[0]):
                self.a = (x, i); self.in_imp = False; self.hi = None
            elif self.hi is None:
                if x > self.a[0]:
                    self.hi = (x, i)
            else:
                if x < self.a[0]:
                    self.a = (x, i); self.hi = None
                elif col == -1:
                    self.b = self.hi; self.hi = None
                    self.phase = "corr"; self.c = (x, i); self.corr_start = i
                elif x > self.hi[0]:
                    self.hi = (x, i)
        elif self.phase == "corr":
            if x < self.a[0]:
                ev = "broken" if self.active else None
                self.nconf = 0
                self.active = False; self.pc = None
                self.phase = "search"; self.a = (x, i); self.b = self.c = None; self.hi = None
            elif x > self.b[0]:
                ev = "confirm"; self.nconf += 1
                self.confirmed = (self.a, self.b, self.c, i)
                self.active = True; self.pc = self.c
                self.phase = "imp"; self.hi = (x, i)
            elif x < self.c[0]:
                self.c = (x, i)
        elif self.phase == "imp":
            if x < self.pc[0]:
                ev = "broken"; self.active = False; self.pc = None; self.nconf = 0
                self.phase = "search"; self.a = (x, i); self.b = self.c = None; self.hi = None
            elif col == -1:
                self.a = self.pc; self.b = self.hi; self.c = (x, i); self.corr_start = i
                self.phase = "corr"; self.hi = None
            elif x > self.hi[0]:
                self.hi = (x, i)
        if col != 0:
            self.prev_color = col
        return ev


class Structure:
    """EA / EB / NONE con dos trackers."""

    def __init__(self):
        self.bull, self.bear = Tracker(1), Tracker(-1)
        self.state = "NONE"

    def update(self, i, o, c):
        eb, er = self.bull.update(i, o, c), self.bear.update(i, o, c)
        if self.state == "EA" and not self.bull.active:
            self.state = "EB" if self.bear.active else "NONE"
        elif self.state == "EB" and not self.bear.active:
            self.state = "EA" if self.bull.active else "NONE"
        if self.state == "NONE":
            if eb == "confirm":
                self.state = "EA"
            elif er == "confirm":
                self.state = "EB"
        return eb, er

# ---------------------------------------------------------------- niveles
@dataclass
class Level:
    price: float
    kind: str          # 'open' | 'w1'
    born: object       # fecha ET (open) / semana (w1)
    side: int = 0      # +1 si el precio está por encima del nivel, -1 debajo
    alive: bool = True


def weekly_levels(w):
    """Desequilibrios W1: apertura de la vela siguiente a c al confirmarse un módulo semanal.
    Devuelve lista de (fecha_disponible, Level, idx) y la serie de cierres semanales para romperlos."""
    out = []
    tr = {1: Tracker(1), -1: Tracker(-1)}
    rows = list(w.itertuples())
    for i, r in enumerate(rows):
        for s, t in tr.items():
            ev = t.update(i, r.open, r.close)
            if ev == "confirm":
                cidx = t.confirmed[2][1]
                if cidx + 1 < len(rows):
                    lvl = rows[cidx + 1].open
                    avail = r.Index + pd.Timedelta(days=7)  # usable desde la semana siguiente
                    out.append((avail, Level(lvl, "w1", r.Index, side=s), i))
    return out

# ---------------------------------------------------------------- utilidades
def atr_wilder(df, n=14):
    pc = df["close"].shift()
    tr = pd.concat([df["high"] - df["low"], (df["high"] - pc).abs(), (df["low"] - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def tier_from_atr(a):
    if a is None or np.isnan(a):
        return None
    if a > 25: return None
    if a < 15: return (40, 3)
    if a <= 20: return (60, 2)
    return (120, 1)


def news_days(start, end):
    """Proxy de noticias rojas USD a las 10:00 NY: ISM manufacturero (1.er día hábil),
    ISM servicios (3.er día hábil) y confianza del consumidor CB (último martes)."""
    hol = USFederalHolidayCalendar().holidays(start, end)
    bd = pd.bdate_range(start, end, freq="C", holidays=hol)
    s = set()
    for (y, m), g in pd.Series(bd, index=bd).groupby([bd.year, bd.month]):
        g = list(g)
        s.add(g[0].date())
        if len(g) >= 3: s.add(g[2].date())
    for d in pd.date_range(start, end, freq="ME"):
        last = d - pd.Timedelta(days=(d.weekday() - 1) % 7)
        s.add(last.date())
    return s

# ---------------------------------------------------------------- simulación
@dataclass
class Trade:
    date: object; pattern: str; trigger: str; direction: int; tier: int; contracts: int
    entry_time: object; entry: float; stop: float; targets: list; objective: object
    exits: list = field(default_factory=list); pnl: float = 0.0; r: float = 0.0; m3_idx: int = 0
    level: object = None; pat_start: object = None; trig_time: object = None


def run(minutes, weekly, use_news=True, verbose=False, m3_desde_apertura=False, sin_contraria=False, min_modulos=1):
    """m3_desde_apertura: la estructura M3 se cuenta solo con velas desde la apertura cash (9:30 NY).
    sin_contraria: no entrar a favor si en M3 hay un módulo contrario confirmado vigente.
    min_modulos: módulos M3 seguidos a favor necesarios para entrar.
    El gatillo exige además que su vela no rompa el PC (módulo vigente tras su cierre)."""
    m1 = minutes
    m3 = resample(m1, 3)
    m30 = resample(m1, 30)
    m30["atr"] = atr_wilder(m30)
    m30["end_ny"] = m30["end"].dt.tz_convert(NY)
    m3["end_ny"] = m3["end"].dt.tz_convert(NY)
    m3["start_ny"] = m3.index.tz_convert(NY)
    wlev = weekly_levels(weekly)
    wclose = weekly["close"]
    nd = news_days("2021-11-01", "2023-12-31") if use_news else set()

    # ATR M30 de la vela que termina 1 h antes del cash (8:30 NY)
    atr_day = {}
    for t, a in zip(m30["end_ny"], m30["atr"]):
        if t.hour == 8 and t.minute == 30:
            atr_day[t.date()] = a

    # índices de minutos para la ejecución
    m1_idx = m1.index
    m1_arr = m1[["open", "high", "low", "close"]].to_numpy()

    struct30 = Structure()
    s3 = Structure()                     # trackers M3 (estructura y trailing)
    opens = []                           # Level aperturas cash
    m30_rows = m30.itertuples()
    m30_list = list(zip(m30["end"], m30["open"], m30["close"], m30["end_ny"]))
    j30 = 0
    w_alive = []                         # niveles W1 vivos
    wptr = 0
    trades = []

    rows = list(m3.itertuples())
    day = None; today_open = None; sess_hi = sess_lo = None; tier = None
    day_pnl = 0.0; used_patterns = set(); pending = None; in_trade = None
    news_block = False; pre_news_rng = None
    giro_state = {}

    def m30_upto(t_end):
        nonlocal j30
        while j30 < len(m30_list) and m30_list[j30][0] <= t_end:
            e, o, c, e_ny = m30_list[j30]
            struct30.update(j30, o, c)
            # rotura de aperturas cash (cierre M30 al otro lado, desde el día siguiente)
            for L in opens:
                if not L.alive: continue
                side = 1 if c > L.price else (-1 if c < L.price else 0)
                if e_ny.date() == L.born:
                    if side: L.side = side
                elif side and L.side and side != L.side:
                    L.alive = False
            j30 += 1

    def weekly_upto(d):
        nonlocal wptr
        while wptr < len(wlev) and wlev[wptr][0].date() <= d:
            w_alive.append(wlev[wptr][1]); wptr += 1
        # rotura: cierre semanal (semanas completas antes de d) al otro lado
        done = wclose[wclose.index + pd.Timedelta(days=5) < pd.Timestamp(d, tz=NY)]
        for L in w_alive:
            if not L.alive: continue
            after = done[done.index >= L.born]
            if L.side == 1 and (after < L.price).any(): L.alive = False
            if L.side == -1 and (after > L.price).any(): L.alive = False

    def objective(price, direction):
        cands = [L.price for L in opens if L.alive and L.born != day]
        ws = sorted([L.price for L in w_alive if L.alive], key=lambda p: abs(p - price))
        above = sorted([p for p in ws if p > price])[:2]; below = sorted([p for p in ws if p < price])[-2:]
        cands += above + below
        if direction == 1:
            c = [p for p in cands if p > price]; return min(c) if c else None
        c = [p for p in cands if p < price]; return max(c) if c else None

    def giro_levels(price, direction):
        """Niveles donde buscar giros: aperturas anteriores no rotas + W1 (2 más cercanos por lado)."""
        lv = [L.price for L in opens if L.alive and L.born != day]
        ws = [L.price for L in w_alive if L.alive]
        above = sorted([p for p in ws if p > price])[:2]; below = sorted([p for p in ws if p < price])[-2:]
        return lv + above + below

    def simulate(tr, start_ts, end_ts, k3):
        """Ejecuta la operación en velas de 1 minuto desde start_ts hasta el cierre a las 11:30 NY."""
        nonlocal day_pnl
        d = tr.direction
        i0 = m1_idx.searchsorted(start_ts)
        stop = tr.stop
        remaining = list(enumerate(tr.targets))
        first_out = False
        last_conf = None
        exits = []
        i = i0
        while i < len(m1_idx) and m1_idx[i] < end_ts:
            o, h, l, c = m1_arr[i]
            t = m1_idx[i]
            # trailing: módulos M3 confirmados en la dirección (se aplican al cierre de su vela M3)
            if first_out and tr_conf:
                while tr_conf and tr_conf[0][0] <= t:
                    _, lvl = tr_conf.pop(0)
                    if d * (lvl - stop) > 0: stop = lvl
            elif tr_conf:
                while tr_conf and tr_conf[0][0] <= t: tr_conf.pop(0)
            hit_stop = (l <= stop) if d == 1 else (h >= stop)
            if hit_stop:
                px = min(o, stop) if d == 1 else max(o, stop)
                px -= d * STOP_SLIP_TICKS * TICK
                for _, _t in remaining: exits.append((t, px, "stop"))
                remaining = []
                break
            for kk, tgt in list(remaining):
                if tgt is None: continue
                if (d == 1 and h >= tgt) or (d == -1 and l <= tgt):
                    exits.append((t, tgt, "target")); remaining.remove((kk, tgt))
                    if not first_out:
                        first_out = True
                        if d * (tr.entry - stop) > 0: stop = tr.entry      # break-even
            if not remaining: break
            i += 1
        if remaining:
            px = m1_arr[max(i - 1, i0)][3] - d * STOP_SLIP_TICKS * TICK
            for _ in remaining: exits.append((end_ts, px, "time"))
        tr.exits = exits
        tr.pnl = sum(d * (px - tr.entry) * PT_VALUE for _, px, _ in exits) - COMMISSION * tr.contracts
        tr.r = tr.pnl / RISK
        day_pnl += tr.pnl
        return exits[-1][0] if exits else end_ts

    tr_conf = []          # (ts, nivel de stop) confirmaciones M3 para trailing de la operación abierta
    busy_until = None

    for k, r in enumerate(rows):
        t_end, t_ny = r.end, r.end_ny
        # actualizar M30 hasta el final de esta vela
        m30_upto(t_end)
        d_ny = r.start_ny.date()
        if d_ny != day:
            day = d_ny; today_open = None; day_pnl = 0.0; used_patterns = set(); giro_state = {}
            tier = tier_from_atr(atr_day.get(d_ny)); news_block = False
            weekly_upto(d_ny)
        hhmm = r.start_ny.hour * 60 + r.start_ny.minute
        in_window = 9 * 60 + 30 <= hhmm < 11 * 60 + 30
        # trackers M3 (antes de actualizar, guardamos fase para gatillos)
        bull3, bear3 = s3.bull, s3.bear
        pre = {1: (bull3.phase, bull3.active, bull3.prev_color, bull3.corr_start),
               -1: (bear3.phase, bear3.active, bear3.prev_color, bear3.corr_start)}
        if m3_desde_apertura and hhmm == 9 * 60 + 30:
            s3 = Structure()             # la estructura M3 empieza en la apertura cash
            bull3, bear3 = s3.bull, s3.bear
            pre = {1: ("search", False, 0, None), -1: ("search", False, 0, None)}
        eb, er = s3.update(k, r.open, r.close)
        if hhmm == 9 * 60 + 30:
            today_open = r.open
            opens.append(Level(r.open, "open", d_ny))
            sess_hi, sess_lo = r.high, r.low
            # rangos para la regla de noticias
        if today_open is None or not in_window:
            continue
        sess_hi, sess_lo = max(sess_hi, r.high), min(sess_lo, r.low)
        srange = sess_hi - sess_lo
        if busy_until is not None and t_end <= busy_until:
            continue
        in_trade = None
        if tier is None:
            continue
        # noticias (proxy 10:00 NY)
        if d_ny in nd:
            if hhmm == 9 * 60 + 54:   # vela 9:54-9:57 → bloqueo desde 9:57
                prev = rows[max(0, k - 4):k + 1]
                pre_news_rng = np.mean([x.high - x.low for x in prev]); news_block = True
            if news_block and hhmm >= 10 * 60 + 6:
                last3 = rows[k - 2:k + 1]
                if np.mean([x.high - x.low for x in last3]) <= 1.2 * pre_news_rng:
                    news_block = False
        if news_block:
            continue
        if day_pnl - RISK < -DAILY_MAX_LOSS:
            continue
        stop_ticks, n_ctr = tier
        sd = stop_ticks * TICK
        st = struct30.state
        if st == "NONE":
            continue
        cands = []
        # ---- ESTRUC a favor de la estructura M30
        dirn = 1 if st == "EA" else -1
        trk = bull3 if dirn == 1 else bear3
        ph, act, pcol, cst = pre[dirn]
        col = dirn * (r.close - r.open)
        opp = bear3 if dirn == 1 else bull3
        # estructura M3 clara: sin módulo contrario vigente ni antes ni al cierre de la vela gatillo
        # (la vela que rompe el módulo contrario tampoco sirve de gatillo)
        clara = trk.nconf >= min_modulos and not (sin_contraria and (opp.active or pre[-dirn][1]))
        if act and ph == "corr" and cst is not None and clara:
            prev2 = rows[k - 2:k]
            fv = col < 0 and all(r.volume < x.volume for x in prev2)
            vc = col > 0 and pcol == -1
            if fv or vc:
                pat = ("ESTRUC", cst)
                pivot = min(x.low for x in rows[cst:k + 1]) if dirn == 1 else max(x.high for x in rows[cst:k + 1])
                cands.append(("ESTRUC", "FV" if fv else "VC", dirn, pat, pivot))
        # ---- GIROS contra la estructura M30 (SP/UT y doble piso/techo)
        gdir = -dirn
        for L in giro_levels(r.close, gdir):
            if gdir == -1 and L <= today_open: continue
            if gdir == 1 and L >= today_open: continue
            g = giro_state.setdefault((L, gdir), {"st": "idle"})
            x = -gdir  # +1 si el nivel se perfora hacia arriba (UT), -1 hacia abajo (SP)
            beyond = x * (r.close - L) > 0
            near = (r.high >= L - 0.02 * srange) if x == 1 else (r.low <= L + 0.02 * srange)
            ext = r.high if x == 1 else r.low
            s_ = g["st"]
            if s_ == "idle":
                if beyond:
                    g.update(st="perf", k0=k, ext=ext, extc=r.close)
                elif near:
                    g.update(st="top1", k0=k, top=ext, ext=ext, pull=False)
            elif s_ in ("perf", "perf2"):
                g["ext"] = max(g["ext"], ext) if x == 1 else min(g["ext"], ext)
                if beyond:
                    g["extc"] = max(g["extc"], r.close) if x == 1 else min(g["extc"], r.close)
                    if k - g["k0"] > 20 or abs(g["extc"] - L) > 0.15 * srange:
                        g["st"] = "dead"
                else:
                    if s_ == "perf":
                        g.update(st="test1", k1=k, away=False)
                    else:
                        g.update(st="ready", kr=k, name="SP" if gdir == 1 else "UT")
            elif s_ == "test1":
                g["ext"] = max(g["ext"], ext) if x == 1 else min(g["ext"], ext)
                if k - g["k1"] > 20:
                    g["st"] = "idle"
                elif beyond:
                    g.update(st="perf2", k0=k, extc=r.close)
                elif not g["away"]:
                    if not near: g["away"] = True
                elif near:
                    g.update(st="ready", kr=k, name="SP" if gdir == 1 else "UT")
            elif s_ == "top1":
                g["ext"] = max(g["ext"], ext) if x == 1 else min(g["ext"], ext)
                if beyond or k - g["k0"] > 20:
                    g["st"] = "idle" if not beyond else "dead"
                elif not g["pull"]:
                    if gdir * (r.close - r.open) > 0: g["pull"] = True
                elif near and abs(ext - g["top"]) <= 0.15 * srange and x * (r.close - g["top"]) <= 0:
                    # retesteo: el segundo techo/piso también llega al nivel (a ≤ 2 % del rango o
                    # perforándolo con mecha y cerrando de vuelta). Con manipulación (mecha) es mejor.
                    g.update(st="ready", kr=k, name="Fll")
            if g["st"] == "ready":
                if k - g["kr"] > 20:
                    g["st"] = "idle"; continue
                back = gdir * (r.close - L) > 0
                gc = gdir * (r.close - r.open)
                prev2 = rows[k - 2:k]
                fv = gc < 0 and all(r.volume < q.volume for q in prev2)
                vc = gc > 0 and (gdir * (rows[k - 1].close - rows[k - 1].open) < 0 or k == g["kr"])
                if back and (fv or vc):
                    cands.append((g["name"], "FV" if fv else "VC", gdir, ("GIRO", L, g["k0"]), g["ext"]))
        # ---- elegir el primer candidato válido y simular
        for pat, trig, d, key, pivot in cands:
            if key in used_patterns: continue
            entry = (r.high + TICK) if d == 1 else (r.low - TICK)
            stop = entry - d * sd
            if d * (pivot - stop) <= 0:       # pivote fuera del stop
                continue
            if pat == "ESTRUC":
                if d * (entry - today_open) <= 0: continue
                obj = objective(entry, d)
            else:
                obj = today_open
            if obj is not None and d * (obj - entry) < 2 * sd:
                continue
            t1, t2 = entry + d * 2 * sd, entry + d * 3 * sd
            t3 = None
            if obj is not None:
                if d * (obj - t2) < 0: t2 = obj
                t3 = obj - d * TICK
                if d * (t3 - t2) < 0: t3 = t2
            targets = [t1, t2, t3][:n_ctr]
            # la orden vale solo durante la vela M3 siguiente
            o_start, o_end = t_end, t_end + pd.Timedelta(minutes=3)
            i0, i1 = m1_idx.searchsorted(o_start), m1_idx.searchsorted(o_end)
            fill = None
            for ii in range(i0, i1):
                o, h, l, c = m1_arr[ii]
                if (d == 1 and h >= entry) or (d == -1 and l <= entry):
                    fill = (m1_idx[ii], max(entry, o) if d == 1 else min(entry, o)); break
            if fill is None:
                continue
            ft, fpx = fill
            if (ft.tz_convert(NY).hour * 60 + ft.tz_convert(NY).minute) >= 11 * 60 + 29:
                continue
            used_patterns.add(key)
            tr = Trade(d_ny, pat, trig, d, stop_ticks, n_ctr, ft, fpx, fpx - d * sd, targets, obj, m3_idx=k)
            tr.stop = fpx - d * sd
            tr.level = key[1] if key[0] == "GIRO" else None
            tr.pat_start = rows[key[2] if key[0] == "GIRO" else key[1]].Index
            tr.trig_time = r.Index
            tr_conf.clear()
            in_trade = tr
            # cierre forzoso a las 17:00 de Buenos Aires (UTC-3 fijo) = 20:00 UTC
            end_ts = pd.Timestamp.combine(d_ny, dt.time(20, 0)).tz_localize("UTC")
            # simulamos minuto a minuto; los trailing se alimentan en el bucle M3 siguiente,
            # así que pre-calculamos las confirmaciones M3 futuras hasta el cierre
            fut = Structure(); fut.bull.__dict__.update({k_: v for k_, v in s3.bull.__dict__.items()})
            fut.bear.__dict__.update({k_: v for k_, v in s3.bear.__dict__.items()})
            for kk in range(k + 1, len(rows)):
                rr = rows[kk]
                if rr.end > end_ts: break
                e1, e2 = fut.bull.update(kk, rr.open, rr.close), fut.bear.update(kk, rr.open, rr.close)
                ev, tk = (e1, fut.bull) if d == 1 else (e2, fut.bear)
                if ev == "confirm":
                    cidx = tk.confirmed[2][1]
                    lvl = rows[cidx].low - TICK if d == 1 else rows[cidx].high + TICK
                    tr_conf.append((rr.end, lvl))
            busy_until = simulate(tr, ft, end_ts, k)
            trades.append(tr)
            in_trade = None
            break
    return trades


def summarize(trades):
    df = pd.DataFrame([{
        "fecha": t.date, "patron": t.pattern, "gatillo": t.trigger, "direccion": "L" if t.direction == 1 else "C",
        "stop_dia": t.tier, "contratos": t.contracts, "hora_entrada_NY": t.entry_time.tz_convert(NY).strftime("%H:%M"),
        "entrada": t.entry, "stop": t.stop, "objetivo": t.objective,
        "nivel_giro": t.level, "inicio_patron_NY": t.pat_start.tz_convert(NY).strftime("%H:%M"),
        "vela_gatillo_NY": t.trig_time.tz_convert(NY).strftime("%H:%M"),
        "hora_salida_NY": max(e[0] for e in t.exits).tz_convert(NY).strftime("%H:%M") if t.exits else "",
        "salidas": "; ".join(f"{e[2]}@{e[1]:.2f}" for e in t.exits), "neto_usd": round(t.pnl, 2), "R": round(t.r, 3)}
        for t in trades])
    return df


CONFIG = dict(sin_contraria=False, min_modulos=1)

if __name__ == "__main__":
    import os, sys
    os.makedirs("results", exist_ok=True)
    m1 = load_minutes(); w = load_weekly()
    use_news = "--sin-noticias" not in sys.argv
    trades = run(m1, w, use_news=use_news, **CONFIG)
    df = summarize(trades)
    df.to_csv("results/trades.csv", index=False)
    print(df.tail(10).to_string())
    print(len(df), "operaciones")
