#!/usr/bin/env python3
"""Likidite tabanlı Fibonacci 0.5 analiz ajanı — komut satırı.

CANLI İŞLEM YAPMAZ. Yalnızca analiz ve backtest.

Örnekler:
  python calistir.py analiz   --csv veri/EURUSD.csv --sembol EURUSD --zd 1h --son 5
  python calistir.py backtest --csv veri/EURUSD.csv --sembol EURUSD --zd 1h --maliyet 0.0001
  python calistir.py backtest --csv veri/EURUSD.csv --htf 4h --ltf-ile   # 1h'yi LTF, 4h'yi HTF yap
"""
import argparse
import json
import sys

from fib05_ajan import Ayarlar, Fib05Ajan, csv_yukle
from fib05_ajan.backtest import strateji_islemleri, saf_fib05_islemleri, metrikler
from fib05_ajan.rapor import sinyal_metni


def yeniden_ornekle(df, kural):
    return df.resample(kural, label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mod", choices=["analiz", "backtest"])
    p.add_argument("--csv", required=True)
    p.add_argument("--sembol", default="?")
    p.add_argument("--zd", default="?", help="zaman dilimi etiketi")
    p.add_argument("--ltf-csv", help="alt zaman dilimi CSV (onay için)")
    p.add_argument("--htf", help="CSV'yi bu kurala göre büyüt (ör. 4h); CSV LTF olur")
    p.add_argument("--ltf-ile", action="store_true", help="--htf ile birlikte LTF onayını aç")
    p.add_argument("--son", type=int, default=10, help="analizde gösterilecek son kurulum sayısı")
    p.add_argument("--maliyet", type=float, default=0.0)
    p.add_argument("--min-skor", type=float)
    p.add_argument("--min-rr", type=float)
    p.add_argument("--onaylar", help="gerekli onaylar, virgülle: ret,mss,disp,ltf (ltf ancak LTF verisiyle)")
    p.add_argument("--json")
    a = p.parse_args()

    ay = Ayarlar(maliyet_fiyat=a.maliyet)
    if a.min_skor is not None:
        ay.min_likidite_skoru = a.min_skor
    if a.onaylar:
        o = tuple(x.strip() for x in a.onaylar.split(",") if x.strip())
        ay.gerekli_onaylar = tuple(x for x in o if x != "ltf")
        ay.ltf_zorunlu = "ltf" in o
    if a.min_rr is not None:
        ay.min_rr = a.min_rr

    df = csv_yukle(a.csv)
    ltf = csv_yukle(a.ltf_csv) if a.ltf_csv else None
    if a.htf:
        ltf = df if a.ltf_ile else None
        df = yeniden_ornekle(df, a.htf)
        a.zd = a.htf

    ajan = Fib05Ajan(df, ay, a.sembol, a.zd, ltf_df=ltf)
    sinyaller = ajan.calistir()

    if a.mod == "analiz":
        print(f"{a.sembol} {a.zd}: {len(df)} bar, {df.index[0]} → {df.index[-1]}")
        say = {d: sum(1 for s in sinyaller if s["durum"] == d) for d in ("VALID", "WAITING", "INVALID")}
        print(f"Kurulumlar: {say}\n")
        for s in sinyaller[-a.son:]:
            print(sinyal_metni(s), "\n")
        if a.json:
            json.dump(sinyaller, open(a.json, "w"), ensure_ascii=False, indent=1, default=str)
        return

    # --- backtest: tüm veri + ilk %60 / son %40 ---
    st = strateji_islemleri(df, sinyaller, ay)
    sf = saf_fib05_islemleri(df, ay)
    kes = int(len(df) * 0.6)
    bol = lambda L: ([x for x in L if x["karar_t"] < kes], [x for x in L if x["karar_t"] >= kes])
    print(f"{a.sembol} {a.zd}: {len(df)} bar, {df.index[0]} → {df.index[-1]}  (bölme: {df.index[kes]})")
    print(f"Maliyet/işlem: {ay.maliyet_fiyat}\n")
    for ad, L in (("STRATEJİ (likidite+onay)", st), ("SAF FIB 0.5 (filtresiz)", sf)):
        i, o = bol(L)
        print(ad)
        print("  Tümü      :", metrikler(L))
        print("  İlk %60   :", metrikler(i))
        print("  Son %40   :", metrikler(o))
    if a.json:
        json.dump({"strateji": st, "saf": sf}, open(a.json, "w"), ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    sys.exit(main())
