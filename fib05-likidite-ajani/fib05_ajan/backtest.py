"""Olay tabanlı backtest + karşılaştırma için 'likidite filtresiz' saf Fib 0.5.

Kurallar (muhafazakâr):
- Giriş, onay barının KAPANIŞINDAN SONRAKİ barın AÇILIŞINDA.
- Aynı barda hem SL hem TP görülürse SL kabul edilir.
- Boşlukla (gap) SL'nin ötesinde açılışta çıkış açılış fiyatından.
- Maliyet her işlemde fiyat birimi olarak düşülür ve R'ye çevrilir.
"""
import numpy as np
import pandas as pd

from .gostergeler import atr as _atr, pivotlar


def islem_simule(df, yon, giris_bar, sl, tp, maliyet, max_tutma, limit=None):
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    s = 1 if yon == "LONG" else -1
    if giris_bar >= len(df):
        return {"sonuc": "ACIK_SINYAL"}
    giris = o[giris_bar] if limit is None else limit
    risk = s * (giris - sl)
    if risk <= 0 or s * (tp - giris) <= 0:
        return {"sonuc": "ATLANDI", "neden": "açılış SL/TP ötesinde"}
    son = min(len(df) - 1, giris_bar + max_tutma)
    for j in range(giris_bar, son + 1):
        lo, hi = (l[j], h[j]) if s == 1 else (-h[j], -l[j])
        oo = s * o[j]
        sl_s, tp_s = s * sl, s * tp
        if lo <= sl_s:
            cikis = s * min(oo, sl_s) if j > giris_bar else sl
            return _kayit(df, giris_bar, j, giris, cikis, sl, tp, s, risk, maliyet, "SL")
        if hi >= tp_s:
            return _kayit(df, giris_bar, j, giris, tp, sl, tp, s, risk, maliyet, "TP")
    if son == len(df) - 1 and son - giris_bar < max_tutma:
        return {"sonuc": "ACIK", "giris": giris, "giris_zamani": str(df.index[giris_bar])}
    return _kayit(df, giris_bar, son, giris, c[son], sl, tp, s, risk, maliyet, "SURE")


def _kayit(df, gb, cb, giris, cikis, sl, tp, s, risk, maliyet, neden):
    r = (s * (cikis - giris) - maliyet) / risk
    return {"sonuc": neden, "giris_zamani": str(df.index[gb]), "cikis_zamani": str(df.index[cb]),
            "giris": giris, "cikis": float(cikis), "sl": sl, "tp": tp, "R": round(float(r), 3),
            "tutma_bar": cb - gb}


def strateji_islemleri(df, sinyaller, ay):
    out = []
    for s in sinyaller:
        if s["karar_t"] is None or s["giris"] is None:
            continue
        # INVALID olsa bile karar anında VALID üretilmiş bir plan var mı?
        if not any(d == "VALID" for _, d, _ in s["gecmis"]):
            continue
        r = islem_simule(df, s["yon"], s["karar_t"] + 1, s["stop_loss"], s["take_profit"],
                         ay.maliyet_fiyat, ay.max_tutma_bar)
        r.update(id=s["id"], yon=s["yon"], karar_t=s["karar_t"],
                 likidite_skoru=s["likidite_skoru"], plan_rr=s["risk_odul"])
        out.append(r)
    return out


def saf_fib05_islemleri(df, ay):
    """KARŞILAŞTIRMA: likidite şartı ve giriş onayı OLMADAN, her onaylı swing
    bacağında 0.5'e limit emir; SL ekstremin ötesinde, TP diğer ekstremde.
    Aynı pivot ve min_bacak_atr parametreleri kullanılır."""
    out = []
    for ters in (False, True):
        s = -1.0 if ters else 1.0
        o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        if ters:
            h, l = l, h
        o, h, l, c = s * o, s * h, s * l, s * c
        a = _atr(h, l, c, ay.atr_periyot)
        ph, pl = pivotlar(h, l, ay.pivot_sol, ay.pivot_sag)
        son_dip = None
        n = len(c)
        for t in range(n):
            i = t - ay.pivot_sag
            if i < ay.pivot_sol:
                continue
            if pl[i]:
                son_dip = i
            if ph[i] and son_dip is not None and son_dip < i:
                el_i = son_dip + int(np.argmin(l[son_dip:i + 1]))
                el, eh = l[el_i], h[i]
                if eh - el < ay.min_bacak_atr * a[t]:
                    continue
                f05 = eh - 0.5 * (eh - el)
                sl = el - ay.sl_tampon_atr * a[t]
                if np.min(l[i + 1:t + 1], initial=np.inf) <= f05:
                    continue  # onay anında zaten dolmuş olurdu: atla (bakış yanlılığı yok)
                for j in range(t + 1, min(n, t + 1 + ay.max_bekleme)):
                    if h[j] > eh:
                        break
                    if l[j] <= f05:
                        limit = min(o[j], f05)
                        gdf = df if not ters else _ayna_df(df)
                        r = islem_simule(gdf, "LONG", j, sl, eh, ay.maliyet_fiyat, ay.max_tutma_bar, limit=limit)
                        r.update(yon="SHORT" if ters else "LONG", karar_t=t)
                        out.append(r)
                        break
    return out


def _ayna_df(df):
    return pd.DataFrame({"open": -df.open, "high": -df.low, "low": -df.high, "close": -df.close}, index=df.index)


def metrikler(islemler):
    kapali = [x for x in islemler if "R" in x]
    if not kapali:
        return {"islem": 0}
    R = np.array([x["R"] for x in kapali])
    kazanc, kayip = R[R > 0].sum(), -R[R < 0].sum()
    egri = np.cumsum(R)
    dd = float(np.max(np.maximum.accumulate(np.concatenate(([0], egri)))[1:] - egri)) if len(egri) else 0
    return {
        "islem": len(kapali),
        "kazanma_orani_%": round(100 * float(np.mean(R > 0)), 1),
        "ort_R": round(float(R.mean()), 3),
        "toplam_R": round(float(R.sum()), 2),
        "kar_faktoru": round(float(kazanc / kayip), 2) if kayip > 0 else None,
        "max_dusus_R": round(dd, 2),
        "long": int(sum(1 for x in kapali if x["yon"] == "LONG")),
        "short": int(sum(1 for x in kapali if x["yon"] == "SHORT")),
        "acik_veya_atlanan": len(islemler) - len(kapali),
    }
