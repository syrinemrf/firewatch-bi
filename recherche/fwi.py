"""Fire Weather Index canadien (Van Wagner 1987), calcul quotidien à partir de Tmax, humidité minimale, vent maximal et pluie sur 24 h."""
import math

# ---------------------------------------------------------------- FWI canadien (Van Wagner 1987 ; Wang et al. 2015)
EL = [6.5, 7.5, 9.0, 12.8, 13.9, 13.9, 12.4, 10.9, 9.4, 8.0, 7.0, 6.0]
FL = [-1.6, -1.6, -1.6, 0.9, 3.8, 5.8, 6.4, 5.0, 2.4, 0.4, -1.6, -1.6]

def ffmc_j(f0, T, H, W, r):
    mo = 147.2 * (101 - f0) / (59.5 + f0)
    if r > 0.5:
        rf = r - 0.5
        mo += 42.5 * rf * math.exp(-100 / (251 - mo)) * (1 - math.exp(-6.93 / rf)) + (0.0015 * (mo - 150) ** 2 * math.sqrt(rf) if mo > 150 else 0)
        mo = min(mo, 250)
    ed = 0.942 * H ** 0.679 + 11 * math.exp((H - 100) / 10) + 0.18 * (21.1 - T) * (1 - math.exp(-0.115 * H))
    if mo > ed:
        ko = 0.424 * (1 - (H / 100) ** 1.7) + 0.0694 * math.sqrt(W) * (1 - (H / 100) ** 8)
        m = ed + (mo - ed) * 10 ** (-ko * 0.581 * math.exp(0.0365 * T))
    else:
        ew = 0.618 * H ** 0.753 + 10 * math.exp((H - 100) / 10) + 0.18 * (21.1 - T) * (1 - math.exp(-0.115 * H))
        if mo < ew:
            k1 = 0.424 * (1 - ((100 - H) / 100) ** 1.7) + 0.0694 * math.sqrt(W) * (1 - ((100 - H) / 100) ** 8)
            m = ew - (ew - mo) * 10 ** (-k1 * 0.581 * math.exp(0.0365 * T))
        else:
            m = mo
    return min(max(59.5 * (250 - m) / (147.2 + m), 0), 101)

def dmc_j(p0, T, H, r, mois):
    T = max(T, -1.1)
    rk = 1.894 * (T + 1.1) * (100 - H) * EL[mois - 1] * 1e-4
    if r > 1.5:
        rw = 0.92 * r - 1.27
        wmi = 20 + math.exp(5.6348 - p0 / 43.43)
        b = 100 / (0.5 + 0.3 * p0) if p0 <= 33 else (14 - 1.3 * math.log(p0) if p0 <= 65 else 6.2 * math.log(p0) - 17.2)
        wmr = wmi + 1000 * rw / (48.77 + b * rw)
        pr = max(43.43 * (5.6348 - math.log(wmr - 20)), 0)
    else:
        pr = p0
    return max(pr + rk, 0)

def dc_j(d0, T, r, mois):
    T = max(T, -2.8)
    pe = max((0.36 * (T + 2.8) + FL[mois - 1]) / 2, 0)
    if r > 2.8:
        rw = 0.83 * r - 1.27
        dr = max(d0 - 400 * math.log(1 + 3.937 * rw / (800 * math.exp(-d0 / 400))), 0)
    else:
        dr = d0
    return max(dr + pe, 0)

def isi_bui_fwi(ffmc, dmc, dc, W):
    fm = 147.2 * (101 - ffmc) / (59.5 + ffmc)
    isi = 19.115 * math.exp(-0.1386 * fm) * (1 + fm ** 5.31 / 4.93e7) * math.exp(0.05039 * W)
    if dmc == 0 and dc == 0:
        bui = 0
    elif dmc <= 0.4 * dc:
        bui = 0.8 * dc * dmc / (dmc + 0.4 * dc)
    else:
        bui = max(dmc - (1 - 0.8 * dc / (dmc + 0.4 * dc)) * (0.92 + (0.0114 * dmc) ** 1.7), 0)
    bb = 0.1 * isi * (0.626 * bui ** 0.809 + 2 if bui <= 80 else 1000 / (25 + 108.64 * math.exp(-0.023 * bui)))
    fwi = bb if bb <= 1 else math.exp(2.72 * (0.434 * math.log(bb)) ** 0.647)
    return isi, bui, fwi


def serie_fwi(g):
    """g : lignes d'une zone triées par date (colonnes tmax_c, humidite_min_pct, vent_max_kmh, pluie_mm, date_jour). Rend la liste des FWI."""
    f, p, c = 85.0, 6.0, 15.0                     # valeurs de démarrage standard
    out = []
    for r in g.itertuples():
        H = min(max(r.humidite_min_pct, 0), 100)
        f = ffmc_j(f, r.tmax_c, H, r.vent_max_kmh, r.pluie_mm)
        p = dmc_j(p, r.tmax_c, H, r.pluie_mm, r.date_jour.month)
        c = dc_j(c, r.tmax_c, r.pluie_mm, r.date_jour.month)
        out.append(isi_bui_fwi(f, p, c, r.vent_max_kmh)[2])
    return out
