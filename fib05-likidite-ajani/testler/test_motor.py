"""Testler. Çalıştır:  python -m pytest testler -q
(Gerçek veri testleri için FIB05_VERI=<EURUSD.csv yolu> ortam değişkeni.)

Senaryo testindeki fiyatlar EL İLE KURULMUŞ YAPAY verilerdir; yalnızca
kod doğruluğunu sınar, piyasa performansı hakkında hiçbir şey söylemez."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fib05_ajan import Ayarlar, Fib05Ajan, csv_yukle
from fib05_ajan.backtest import islem_simule
from fib05_ajan.gostergeler import pivotlar


def _df(bars):
    idx = pd.date_range("2020-01-01", periods=len(bars), freq="h")
    return pd.DataFrame(bars, columns=["open", "high", "low", "close"], index=idx)


def ders_kitabi_long():
    """Düşüş -> 100'de eşit dipler (konsolidasyon) -> 99'a süpürme ->
    BOS'lu yükseliş 112'ye -> 0.5'e (105.5) çekiliş, çekiç -> MSS -> hedef."""
    b = []
    p = 112.0
    for _ in range(10):                       # düşüş
        b.append((p, p + 0.3, p - 1.2, p - 1.0)); p -= 1.0
    kons = [101.0, 101.8, 102.4, 101.6, 100.6, 100.0, 100.7, 101.5, 102.3, 101.7, 100.8,
            100.02, 100.9, 101.6, 102.45, 101.8, 100.9, 100.05, 100.8, 101.5, 102.2, 101.4, 100.7, 100.03,
            100.8, 101.4, 101.9]
    prev = p
    for x in kons + kons:                            # konsolidasyon, dipler ~100.0
        lo = min(prev, x) - 0.05 if x > 100.1 else x
        b.append((prev, max(prev, x) + 0.1, lo, x)); prev = x
    b.append((prev, prev + 0.1, 99.0, 100.4))  # süpürme: 100'ün altı, geri kapanış
    p = 100.4
    for _ in range(8):                        # displacement / BOS
        b.append((p, p + 1.55, p - 0.1, p + 1.45)); p += 1.45
    tepe = p + 0.2                            # ~112.2
    b.append((p, tepe, p - 0.3, p - 0.2)); p -= 0.2
    for _ in range(5):                        # geri çekiliş
        b.append((p, p + 0.2, p - 1.2, p - 1.1)); p -= 1.1
    orta = 99.0 + (tepe - 99.0) / 2
    b.append((p, p + 0.1, orta - 0.25, orta + 0.45))         # çekiç bölgede
    b.append((orta + 0.45, orta + 2.5, orta + 0.3, orta + 2.4))  # MSS: 107.6 mikro tepesinin üstünde kapanış
    p = orta + 2.4
    for _ in range(12):
        b.append((p, p + 0.9, p - 0.2, p + 0.7)); p += 0.7
    return _df(b), tepe, orta


def test_ders_kitabi_long_valid():
    df, tepe, orta = ders_kitabi_long()
    s = [x for x in Fib05Ajan(df, Ayarlar(), "SENTETIK", "1h").calistir() if x["yon"] == "LONG"]
    assert s, "kurulum bulunamadı"
    k = s[0]
    assert k["extreme_low"] == pytest.approx(99.0)
    assert k["extreme_high"] == pytest.approx(tepe)
    assert k["fib_0_5"] == pytest.approx(orta)
    assert k["likidite_skoru"] >= Ayarlar().min_likidite_skoru
    assert k["durum"] == "VALID", k["gecmis"]
    assert k["stop_loss"] < k["giris"] < k["take_profit"]
    assert k["risk_odul"] >= Ayarlar().min_rr
    assert k["gecersizlik_seviyesi"] is not None


def test_sadece_yakin_dipler_likidite_sayilmaz():
    """Sadece iki yakın dip (başka kanıt yok) eşiği geçmemeli."""
    b, p = [], 110.0
    for i in range(60):
        x = 100 + 5 * abs(np.sin(i / 6))
        b.append((p, max(p, x) + 0.2, min(p, x) - 0.2, x)); p = x
    df = _df(b)
    s = Fib05Ajan(df, Ayarlar(), "SENTETIK", "1h").calistir()
    assert all(x["likidite_skoru"] >= Ayarlar().min_likidite_skoru for x in s)


def test_ayna_simetri():
    """Fiyat aynalanınca LONG kurulum SHORT olarak, aynı seviyelerle çıkmalı."""
    df, _, _ = ders_kitabi_long()
    ayna = pd.DataFrame({"open": -df.open, "high": -df.low, "low": -df.high, "close": -df.close}, index=df.index)
    l = [x for x in Fib05Ajan(df).calistir() if x["yon"] == "LONG"][0]
    s = [x for x in Fib05Ajan(ayna).calistir() if x["yon"] == "SHORT"][0]
    assert s["extreme_high"] == pytest.approx(-l["extreme_low"])
    assert s["fib_0_5"] == pytest.approx(-l["fib_0_5"])
    assert s["durum"] == l["durum"]


def test_pivot_gelecegi_kullanmaz():
    rng = np.random.default_rng(0)
    h = np.cumsum(rng.normal(size=300)) + 100
    l = h - 1
    ph, pl = pivotlar(h, l, 3, 3)
    for k in (50, 120, 250):
        ph2, pl2 = pivotlar(h[:k], l[:k], 3, 3)
        # k anında bilinen pivotlar (i <= k-1-3) iki hesapta aynı olmalı
        assert (ph[:k - 3] == ph2[:k - 3]).all() and (pl[:k - 3] == pl2[:k - 3]).all()


def test_backtest_ayni_bar_sl_once():
    df = _df([(10, 10.5, 9.5, 10), (10, 12, 8, 10)])
    r = islem_simule(df, "LONG", 1, sl=9, tp=11, maliyet=0, max_tutma=10)
    assert r["sonuc"] == "SL" and r["R"] == pytest.approx(-1)


@pytest.mark.skipif(not os.environ.get("FIB05_VERI"), reason="gerçek veri yolu verilmedi")
def test_repaint_yok_gercek_veri():
    """Veri t'de kesilerek çalıştırılan ajan, t'den önce yayınlanmış her kurulum
    için tam veriyle çalıştırılanla AYNI ekstremleri, Fib'i ve t'ye kadarki
    olay geçmişini vermeli."""
    df = csv_yukle(os.environ["FIB05_VERI"])
    ay = Ayarlar(min_likidite_skoru=35, gerekli_onaylar=("ret",))
    tam = {s["id"]: s for s in Fib05Ajan(df, ay).calistir()}
    for kes in (1500, 2600, 3900):
        kismi = Fib05Ajan(df.iloc[:kes], ay).calistir()
        sinir = str(df.index[kes - 2])
        for s in kismi:
            t = tam[s["id"]]
            for alan in ("extreme_high", "extreme_low", "fib_0_5", "olusma_zamani", "likidite_skoru"):
                assert s[alan] == t[alan], (kes, s["id"], alan)
            ev_k = [e for e in s["gecmis"] if e[0] <= sinir]
            ev_t = [e for e in t["gecmis"] if e[0] <= sinir]
            assert ev_k == ev_t, (kes, s["id"])
