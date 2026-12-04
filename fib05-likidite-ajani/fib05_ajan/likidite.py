"""Likidite havuzu tespiti ve kalite skoru.

Tüm hesap "dip uzayında" yapılır: havuzlar swing diplerinin ALTINDA
biriken stop emirleridir (sell-side). Tepe havuzları (buy-side) için
fiyat serisi negatiflenip aynı sınıf kullanılır; bkz. motor.py.
"""
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import numpy as np


@dataclass
class Havuz:
    id: int
    dokunuslar: List[Tuple[int, float]] = field(default_factory=list)  # (bar, fiyat)
    alindi_t: Optional[int] = None      # süpürüldüğü bar
    skor: float = 0.0
    detay: dict = field(default_factory=dict)
    aktif: bool = True

    @property
    def seviye(self):
        return min(p for _, p in self.dokunuslar)

    @property
    def ilk(self):
        return self.dokunuslar[0][0]

    @property
    def son(self):
        return self.dokunuslar[-1][0]

    @property
    def gecerli(self):
        return len(self.dokunuslar) >= self._min

    _min = 2


class HavuzYoneticisi:
    def __init__(self, o, h, l, c, atr, ay, kimlik_baslangic=0):
        self.o, self.h, self.l, self.c, self.atr, self.ay = o, h, l, c, atr, ay
        self.havuzlar: List[Havuz] = []
        self._sayac = kimlik_baslangic
        Havuz._min = ay.min_dokunus

    # ------------------------------------------------------------------
    def pivot_ekle(self, i, t):
        """i'deki swing dibi t anında onaylandı."""
        p = self.l[i]
        tol = self.ay.esit_tolerans_atr * self.atr[i]
        aday = None
        for hv in self.havuzlar:
            if not hv.aktif or hv.alindi_t is not None:
                continue
            if i - hv.son < self.ay.min_ayrim_bar:
                continue
            if abs(p - hv.seviye) <= tol:
                aday = hv
                break
        if aday is None:
            self._sayac += 1
            aday = Havuz(id=self._sayac)
            self.havuzlar.append(aday)
        aday.dokunuslar.append((i, p))
        if aday.gecerli:
            self.skorla(aday, t)

    # ------------------------------------------------------------------
    def bar_isle(self, t):
        """t barında süpürülen GEÇERLİ havuzları döndürür; eski havuzları kapatır."""
        supurulen = []
        for hv in self.havuzlar:
            if not hv.aktif:
                continue
            if t - hv.son > self.ay.likidite_bakis:
                hv.aktif = False
                continue
            if hv.gecerli and hv.alindi_t is None and t > hv.son and self.l[t] < hv.seviye:
                self.skorla(hv, t)          # skor süpürme anında dondurulur
                hv.alindi_t = t
                hv.aktif = False
                supurulen.append(hv)
        return supurulen

    # ------------------------------------------------------------------
    def skorla(self, hv, t):
        """0-100 likidite kalite skoru. Yalnızca 0..t verisini kullanır.

        İki dibin yakın olması TEK BAŞINA yetmez: iki dokunuş en fazla
        10 + 15 = 25 puan getirir; eşiği (50) geçmek için reddetmeler,
        süre, konsolidasyon ya da belirginlik gibi ek kanıt gerekir."""
        ay = self.ay
        fiyatlar = [p for _, p in hv.dokunuslar]
        seviye = min(fiyatlar)
        a = self.atr[hv.son]
        tol = ay.esit_tolerans_atr * a
        n = len(fiyatlar)

        dokunus = min(n - 1, 3) / 3 * 30
        yayilim = max(fiyatlar) - seviye
        sikilik = max(0.0, 1 - yayilim / tol) * 15 if tol > 0 else 0

        bas, bit = hv.ilk, min(t, len(self.l) - 1)
        lo, cl = self.l[bas:bit + 1], self.c[bas:bit + 1]
        ret_say = int(np.sum((lo >= seviye) & (lo <= seviye + tol) & (cl > seviye + tol)))
        # pivot barlarının kendisini çıkar (onlar zaten dokunuş olarak sayıldı)
        ret_say = max(0, ret_say - n)
        ret = min(ret_say, 5) / 5 * 15

        sure = min((hv.son - hv.ilk) / 30, 1) * 15

        kb = ay.konsolidasyon_bar
        k0 = max(0, hv.son - kb + 1)
        aralik = self.h[k0:hv.son + 1].max() - self.l[k0:hv.son + 1].min()
        konsolidasyon = aralik <= ay.konsolidasyon_atr * a
        kons = 15 if konsolidasyon else 0

        b0 = max(0, hv.ilk - ay.belirginlik_bar)
        belirgin = seviye <= self.l[b0:hv.son + 1].min() + 1e-12
        belir = 10 if belirgin else 0

        hv.skor = round(dokunus + sikilik + ret + sure + kons + belir, 1)
        hv.detay = {
            "dokunus": n, "reddetme_fitili": ret_say, "sure_bar": hv.son - hv.ilk,
            "konsolidasyon": bool(konsolidasyon), "belirgin_uc": bool(belirgin),
            "yayilim_atr": round(yayilim / a, 3) if a else None,
            "puanlar": {"dokunus": round(dokunus, 1), "sikilik": round(sikilik, 1),
                        "reddetme": round(ret, 1), "sure": round(sure, 1),
                        "konsolidasyon": kons, "belirginlik": belir},
        }
        return hv.skor

    def tur(self, hv, uzay_tepe=False):
        ad = "Eşit tepeler" if uzay_tepe else "Eşit dipler"
        s = f"{ad} ({hv.detay.get('dokunus')} dokunuş"
        if hv.detay.get("konsolidasyon"):
            s += ", konsolidasyon sınırı"
        if hv.detay.get("reddetme_fitili"):
            s += f", {hv.detay['reddetme_fitili']} reddetme fitili"
        return s + ")"
