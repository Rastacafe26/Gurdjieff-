"""Ajan: veriyi yükler, iki yönde motoru çalıştırır, sinyalleri gerçek
fiyatlara çevirir ve raporlar. Canlı emir GÖNDERMEZ."""
import numpy as np
import pandas as pd

from .ayarlar import Ayarlar
from .motor import LongMotor, BEKLIYOR, GECERLI, GECERSIZ


def csv_yukle(yol):
    df = pd.read_csv(yol)
    ilk = df.columns[0]
    adlar = {c: c.strip().lower() for c in df.columns}
    df = df.rename(columns=adlar)
    zaman_kol = next((c for c in df.columns if c in ("date", "datetime", "time", "timestamp", "tarih", "zaman")),
                     ilk.strip().lower())
    df[zaman_kol] = pd.to_datetime(df[zaman_kol])
    df = df.set_index(zaman_kol).sort_index()
    df = df[["open", "high", "low", "close"]].astype(float).dropna()
    if not ((df.high >= df[["open", "close"]].max(axis=1)) & (df.low <= df[["open", "close"]].min(axis=1))).all():
        raise ValueError("OHLC tutarsız: high/low, open/close aralığını kapsamıyor")
    return df


def _diziler(df, ters):
    s = -1.0 if ters else 1.0
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    if ters:
        h, l = l, h
    return s * o, s * h, s * l, s * c


class Fib05Ajan:
    def __init__(self, df, ayarlar=None, sembol="?", zaman_dilimi="?", ltf_df=None):
        self.df = df
        self.ay = ayarlar or Ayarlar()
        self.sembol, self.zd = sembol, zaman_dilimi
        self.ltf_df = ltf_df
        self.zaman = df.index.asi8 if hasattr(df.index, "asi8") else np.arange(len(df))

    def _ltf(self, ters):
        if self.ltf_df is None:
            return None
        o, h, l, c = _diziler(self.ltf_df, ters)
        return {"zaman": self.ltf_df.index.asi8, "o": o, "h": h, "l": l, "c": c}

    def calistir(self, son=None):
        sonuc = []
        for ters, onek in ((False, "L"), (True, "S")):
            o, h, l, c = _diziler(self.df, ters)
            m = LongMotor(o, h, l, c, self.zaman, self.ay, onek=onek, ltf=self._ltf(ters))
            for k in m.calistir(son):
                sonuc.append(self._cevir(k, ters, m))
        sonuc.sort(key=lambda s: (s["olusma_t"], s["id"]))
        return sonuc

    # ------------------------------------------------------------------
    def _cevir(self, k, ters, m):
        s = -1.0 if ters else 1.0
        z = self.df.index
        f = lambda p: None if p is None else round(float(s * p), 6)
        if ters:
            eh, eh_i, el, el_i = f(k.el), k.el_idx, f(k.eh), k.eh_idx
        else:
            eh, eh_i, el, el_i = f(k.eh), k.eh_idx, f(k.el), k.el_idx
        tetik_tur = [h["tur"].replace("Eşit dipler", "Eşit tepeler") if ters else h["tur"]
                     for h in k.tetik_havuzlar]
        onay = {a: (str(z[v]) if not a.endswith("_seviye") else f(v)) for a, v in k.onaylar.items()}
        return {
            "id": k.id,
            "sembol": self.sembol,
            "zaman_dilimi": self.zd,
            "yon": "SHORT" if ters else "LONG",
            "durum": k.durum,
            "olusma_t": k.olusma_t,
            "olusma_zamani": str(z[k.olusma_t]),
            "extreme_high": eh, "extreme_high_zamani": str(z[eh_i]),
            "extreme_low": el, "extreme_low_zamani": str(z[el_i]),
            "fib_yonu": "Ekstrem Düşük -> Ekstrem Yüksek (yükseliş bacağı)" if not ters
                        else "Ekstrem Yüksek -> Ekstrem Düşük (düşüş bacağı)",
            "fib_0_5": f(k.seviye(0.5)),
            "bolge_0_5": sorted([f(k.seviye(0.5 - self.ay.bolge_yari_genislik)),
                                 f(k.seviye(0.5 + self.ay.bolge_yari_genislik))]),
            "fib_0_786_gecersizlik": f(k.seviye(self.ay.gecersiz_seviye)),
            "likidite_yapisi": "; ".join(tetik_tur) + " -> süpürüldü (stop avı) + BOS",
            "likidite_havuzlari": [{**h, "seviye": f(h["seviye"]),
                                    "alindi_zamani": str(z[h["alindi_t"]])} for h in k.tetik_havuzlar],
            "ic_likidite": [{**x, "seviye": f(x["seviye"]), "alindi_zamani": str(z[x["alindi_t"]])}
                            for x in k.ic_likidite],
            "hedef_likidite": f(k.hedef_likidite),
            "likidite_skoru": k.likidite_skoru,
            "bos_seviyesi": f(k.bos_seviye), "bos_zamani": str(z[k.bos_t]),
            "yer_degistirme_atr": k.yer_degistirme_atr,
            "ilk_temas": None if k.ilk_temas is None else str(z[k.ilk_temas]),
            "onaylar": onay,
            "onay_durumu": self._onay_durumu(k),
            "karar_t": k.karar_t,
            "giris": f(k.giris), "stop_loss": f(k.sl), "take_profit": f(k.tp),
            "gecersizlik_seviyesi": f(k.sl) if k.sl is not None else None,
            "kurulum_gecersizlik": f(k.el),
            "risk_odul": k.rr,
            "yeniden_capa_kaynagi": k.yeniden_capa_kaynagi,
            "gecmis": [(str(z[t]), d, n) for t, d, n in k.gecmis],
        }

    def _onay_durumu(self, k):
        gerekli = list(self.ay.gerekli_onaylar) + (["ltf"] if self.ltf_df is not None and self.ay.ltf_zorunlu else [])
        ad = {"ret": "Reddetme mumu", "mss": "MSS/BOS (mikro yapı)", "ltf": "LTF MSS", "disp": "Displacement"}
        parca = []
        for g in gerekli + (["disp"] if "disp" not in gerekli else []):
            isaret = "✔" if g in k.onaylar else "✘"
            parca.append(f"{ad.get(g, g)} {isaret}" + ("" if g in gerekli else " (bilgi)"))
        if self.ltf_df is None:
            parca.append("LTF: veri yok")
        if k.ilk_temas is None:
            return "0.5 bölgesine temas yok; " + ", ".join(parca)
        return ", ".join(parca)
