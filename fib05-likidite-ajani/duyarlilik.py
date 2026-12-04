#!/usr/bin/env python3
"""ÖNCEDEN TANIMLANMIŞ varyantların karşılaştırması (optimizasyon DEĞİL).
Kullanım: python duyarlilik.py <EURUSD_1h.csv> <GOOG_1d.csv>"""
import sys
from fib05_ajan import Ayarlar, Fib05Ajan, csv_yukle
from fib05_ajan.backtest import strateji_islemleri, saf_fib05_islemleri, metrikler

def ornekle(df, k):
    return df.resample(k).agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()

eur, goog = csv_yukle(sys.argv[1]), csv_yukle(sys.argv[2])
veri = [("EURUSD 1h", eur, None, 0.0001), ("EURUSD 4h (+1h LTF)", ornekle(eur, "4h"), eur, 0.0001),
        ("GOOG 1d", goog, None, 0.0)]
varyant = [("A ret+mss (varsayılan)", dict(gerekli_onaylar=("ret", "mss"), ltf_zorunlu=False)),
           ("B yalnız ret", dict(gerekli_onaylar=("ret",), ltf_zorunlu=False)),
           ("C yalnız mss", dict(gerekli_onaylar=("mss",), ltf_zorunlu=False)),
           ("D ret+ltf", dict(gerekli_onaylar=("ret",), ltf_zorunlu=True)),
           ("E ret+mss+ltf", dict(gerekli_onaylar=("ret", "mss"), ltf_zorunlu=True))]
kol = ["islem", "kazanma_orani_%", "ort_R", "toplam_R", "kar_faktoru", "max_dusus_R"]
print("| Veri | Min skor | Varyant | " + " | ".join(kol) + " | OOS (son %40) işlem / ort_R |")
print("|" + "---|" * (len(kol) + 4))
for ad, df, ltf, mal in veri:
    kes = int(len(df) * 0.6)
    for sk in (50, 35):
        for vad, kw in varyant:
            if kw["ltf_zorunlu"] and ltf is None:
                continue
            ay = Ayarlar(maliyet_fiyat=mal, min_likidite_skoru=sk, **kw)
            st = strateji_islemleri(df, Fib05Ajan(df, ay, ltf_df=ltf if kw["ltf_zorunlu"] else None).calistir(), ay)
            m = metrikler(st); mo = metrikler([x for x in st if x["karar_t"] >= kes])
            print(f"| {ad} | {sk} | {vad} | " + " | ".join(str(m.get(k, "—")) for k in kol)
                  + f" | {mo.get('islem')} / {mo.get('ort_R', '—')} |")
    ay = Ayarlar(maliyet_fiyat=mal)
    sf = saf_fib05_islemleri(df, ay); m = metrikler(sf); mo = metrikler([x for x in sf if x["karar_t"] >= kes])
    print(f"| {ad} | — | SAF Fib 0.5 (filtresiz) | " + " | ".join(str(m.get(k, "—")) for k in kol)
          + f" | {mo.get('islem')} / {mo.get('ort_R', '—')} |")
