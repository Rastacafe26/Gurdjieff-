"""Kural tabanlı Likidite + Ekstrem + Fibonacci 0.5 motoru.

Motor yalnızca LONG mantığını içerir. SHORT kurulumlar, fiyat serisi
negatiflenerek (tepe <-> dip) aynı motorla bulunur ve sonra gerçek
fiyatlara çevrilir. Böylece iki yön için kurallar birebir simetriktir.

Repaint yok: motor bar bar ilerler, t anında yalnızca 0..t verisini
kullanır; yayınlanan bir kurulumun ekstremleri ve Fibonacci seviyeleri
bir daha DEĞİŞTİRİLMEZ. Fiyat ekstremin ötesine geçerse eski kurulum
INVALID olur ve gerekirse YENİ kimlikle yeni kurulum açılır.
"""
from dataclasses import dataclass, field
from typing import List, Optional
import numpy as np

from .gostergeler import atr as _atr, pivotlar
from .likidite import HavuzYoneticisi

BEKLIYOR, GECERLI, GECERSIZ = "WAITING", "VALID", "INVALID"


@dataclass
class Kurulum:
    id: str
    yon: str
    olusma_t: int
    el_idx: int            # ekstrem (dip uzayında) dip
    el: float
    eh_idx: int            # ekstrem (dip uzayında) tepe
    eh: float
    bos_t: int
    bos_seviye: float
    tetik_havuzlar: list
    ic_likidite: list
    hedef_likidite: Optional[float]
    likidite_skoru: float
    yer_degistirme_atr: float
    durum: str = BEKLIYOR
    gecmis: list = field(default_factory=list)   # (t, durum, neden)
    ilk_temas: Optional[int] = None
    onaylar: dict = field(default_factory=dict)  # ad -> bar
    karar_t: Optional[int] = None
    giris: Optional[float] = None
    sl: Optional[float] = None
    tp: Optional[float] = None
    rr: Optional[float] = None
    yeniden_capa_kaynagi: Optional[str] = None

    def seviye(self, r):
        """r geri çekilme seviyesi (0 = EH, 1 = EL)."""
        return self.eh - r * (self.eh - self.el)


class LongMotor:
    def __init__(self, o, h, l, c, zaman, ay, onek="L", ltf=None):
        self.o, self.h, self.l, self.c = o, h, l, c
        self.zaman = zaman
        self.ay = ay
        self.onek = onek
        self.n = len(c)
        self.atr = _atr(h, l, c, ay.atr_periyot)
        self.ph, self.pl = pivotlar(h, l, ay.pivot_sol, ay.pivot_sag)
        # sell-side havuzlar (diplerin altı) ve buy-side havuzlar (tepelerin üstü)
        self.alt = HavuzYoneticisi(o, h, l, c, self.atr, ay)
        self.ust = HavuzYoneticisi(-o, -l, -h, -c, self.atr, ay, kimlik_baslangic=100000)
        self.swing_tepe: List[int] = []
        self.kurulumlar: List[Kurulum] = []
        self.aday = None
        self._kid = 0
        self.ltf = ltf  # dict(zaman, o, h, l, c) aynı uzayda
        self.bar_suresi = np.median(np.diff(zaman)) if len(zaman) > 1 else None

    # ==================================================================
    def calistir(self, son=None):
        son = self.n if son is None else son
        for t in range(son):
            self._bar(t)
        return self.kurulumlar

    def _bar(self, t):
        ay = self.ay
        i = t - ay.pivot_sag
        if i >= ay.pivot_sol:
            if self.pl[i]:
                self.alt.pivot_ekle(i, t)
            if self.ph[i]:
                self.ust.pivot_ekle(i, t)
                self.swing_tepe.append(i)
        supurulen = self.alt.bar_isle(t)
        self.ust.bar_isle(t)

        for k in self.kurulumlar:
            if k.durum == BEKLIYOR:
                self._kurulum_guncelle(k, t, t)

        self._aday_isle(t, supurulen)

    # ==================================================================
    # Aday: süpürme -> BOS -> ekstrem tepe onayı -> kurulum yayını
    def _aday_isle(self, t, supurulen):
        ay = self.ay
        anlamli = [hv for hv in supurulen if hv.skor >= ay.min_likidite_skoru]
        a = self.aday

        if a is not None and a["faz"] in ("bacak", "yayinlandi") and self.l[t] < a["el"]:
            # ekstrem dip kırıldı: yapı bozuldu
            a = self.aday = None

        if anlamli:
            if a is None or a["faz"] == "bos_bekle":
                if a is None:
                    a = self.aday = {"faz": "bos_bekle", "havuzlar": [], "sup_t": t,
                                     "low_idx": t, "capa": 0, "kaynak": None}
                a["havuzlar"].extend(anlamli)
                a["sup_t"] = t
        if a is None:
            return

        if a["faz"] == "bos_bekle":
            if self.l[t] < self.l[a["low_idx"]]:
                a["low_idx"] = t
            onceki = [j for j in self.swing_tepe if j < a["low_idx"]]
            if not onceki:
                if t - a["sup_t"] > ay.bos_bekleme:
                    self.aday = None
                return
            seviye = self.h[onceki[-1]]
            if self.c[t] > seviye:
                a.update(faz="bacak", bos_t=t, bos_seviye=seviye, el=self.l[a["low_idx"]],
                         eh_idx=int(a["low_idx"] + np.argmax(self.h[a["low_idx"]:t + 1])))
                govde = np.abs(self.c[a["low_idx"]:t + 1] - self.o[a["low_idx"]:t + 1])
                a["yer_deg"] = float(np.max(govde / self.atr[a["low_idx"]:t + 1]))
            elif t - a["sup_t"] > ay.bos_bekleme:
                self.aday = None
                return

        if a["faz"] == "bacak":
            if self.h[t] > self.h[a["eh_idx"]]:
                a["eh_idx"] = t
            if t - a["bos_t"] > ay.bacak_bekleme:
                self.aday = None
                return
            eh_idx = a["eh_idx"]
            if t - eh_idx >= ay.pivot_sag and eh_idx > a["low_idx"]:
                aralik = self.h[eh_idx] - a["el"]
                if aralik >= ay.min_bacak_atr * self.atr[t]:
                    self._yayinla(a, t)

        elif a["faz"] == "yayinlandi":
            k = a["kurulum"]
            if k.durum == GECERSIZ and k.gecmis[-1][2].startswith("0.5 test edilmeden") \
                    and a["capa"] < ay.max_yeniden_capa:
                a["capa"] += 1
                a["faz"] = "bacak"
                a["bos_t"] = t
                a["kaynak"] = k.id
                a["eh_idx"] = t
            elif k.durum != BEKLIYOR:
                self.aday = None

    # ------------------------------------------------------------------
    def _yayinla(self, a, t):
        self._kid += 1
        el_idx, eh_idx = a["low_idx"], a["eh_idx"]
        el, eh = a["el"], self.h[eh_idx]
        ic = []
        for hv in self.ust.havuzlar:  # bacak sırasında alınan buy-side likidite
            sev = -hv.seviye
            if hv.alindi_t is not None and el_idx <= hv.alindi_t <= eh_idx and el < sev < eh:
                ic.append({"seviye": float(sev), "skor": hv.skor, "alindi_t": hv.alindi_t,
                           "dokunus": len(hv.dokunuslar)})
        hedef = None
        for hv in self.ust.havuzlar:  # ekstremin üstünde bekleyen likidite (TP2 adayı)
            sev = -hv.seviye
            if hv.aktif and hv.gecerli and hv.alindi_t is None and sev > eh:
                hedef = sev if hedef is None else min(hedef, sev)
        havuzlar = [{"id": hv.id, "seviye": float(hv.seviye), "skor": hv.skor,
                     "alindi_t": hv.alindi_t, "detay": hv.detay, "tur": self.alt.tur(hv)}
                    for hv in a["havuzlar"]]
        k = Kurulum(
            id=f"{self.onek}{self._kid}", yon="LONG", olusma_t=t,
            el_idx=el_idx, el=float(el), eh_idx=eh_idx, eh=float(eh),
            bos_t=a["bos_t"], bos_seviye=float(a.get("bos_seviye", np.nan)),
            tetik_havuzlar=havuzlar, ic_likidite=ic, hedef_likidite=hedef,
            likidite_skoru=max(h["skor"] for h in havuzlar),
            yer_degistirme_atr=round(a.get("yer_deg", 0.0), 2),
            yeniden_capa_kaynagi=a.get("kaynak"),
        )
        k.gecmis.append((t, BEKLIYOR, "Likidite süpürüldü + BOS + ekstrem tepe onaylandı; Fib yayınlandı"))
        self.kurulumlar.append(k)
        a["faz"] = "yayinlandi"
        a["kurulum"] = k
        # yayın anına kadar olan geri çekilme barlarını işle (karar zamanı = t)
        for j in range(eh_idx + 1, t + 1):
            if k.durum != BEKLIYOR:
                break
            self._kurulum_guncelle(k, j, t)

    # ==================================================================
    def _gecersiz(self, k, t, neden):
        k.durum = GECERSIZ
        k.gecmis.append((t, GECERSIZ, neden))

    def _kurulum_guncelle(self, k, j, karar_t):
        """j barının verisiyle kurulumu güncelle. karar_t = kararın verildiği an
        (yayın öncesi 'yakalama' barlarında yayın anıdır)."""
        ay = self.ay
        o, h, l, c = self.o, self.h, self.l, self.c
        R = k.eh - k.el
        z_ust = k.seviye(0.5 - ay.bolge_yari_genislik)
        z_alt = k.seviye(0.5 + ay.bolge_yari_genislik)
        f786 = k.seviye(ay.gecersiz_seviye)
        t = max(j, karar_t)

        if h[j] > k.eh:
            if k.ilk_temas is None:
                return self._gecersiz(k, t, "0.5 test edilmeden ekstrem tepe aşıldı (yeni bacak)")
            return self._gecersiz(k, t, "0.5 tepkisi onaysız kaldı; ekstrem aşıldı")
        if l[j] < k.el or c[j] < f786:
            return self._gecersiz(k, t, f"Geri çekilme çok derin ({ay.gecersiz_seviye} altında kapanış / ekstrem kırıldı)")

        if k.ilk_temas is None:
            if l[j] <= z_ust:
                k.ilk_temas = j
            elif j - k.eh_idx > ay.max_bekleme:
                return self._gecersiz(k, t, "Süre doldu: fiyat 0.5 bölgesine gelmedi")
            else:
                return
        if j - k.ilk_temas > ay.onay_penceresi:
            return self._gecersiz(k, t, "Onay penceresinde gerekli teyitler oluşmadı")

        # 1) Reddetme mumu (bölgede)
        if "ret" not in k.onaylar and l[j] <= z_ust and c[j] >= z_alt and self._reddetme(j):
            k.onaylar["ret"] = j
        # 2) Market structure shift (aynı TF mikro yapı)
        rl = k.eh_idx + 1 + int(np.argmin(l[k.eh_idx + 1:j + 1]))
        mikro = self._mikro_tepe(k.eh_idx, rl)
        if "mss" not in k.onaylar and j > rl and mikro is not None and c[j] > mikro:
            k.onaylar["mss"] = j
            k.onaylar["mss_seviye"] = float(mikro)
        # 3) Displacement (bilgi amaçlı; gerekli_onaylar'a eklenebilir)
        if "disp" not in k.onaylar and c[j] > o[j] and (c[j] - o[j]) >= ay.yer_degistirme_atr * self.atr[j] \
                and j >= k.ilk_temas:
            k.onaylar["disp"] = j
        # 4) Alt zaman dilimi MSS
        gerekli = list(ay.gerekli_onaylar)
        if self.ltf is not None:
            if ay.ltf_zorunlu:
                gerekli.append("ltf")
            if "ltf" not in k.onaylar and self._ltf_mss(k.ilk_temas, j, z_ust):
                k.onaylar["ltf"] = j

        if all(g in k.onaylar for g in gerekli):
            self._islem_plani(k, karar_t if karar_t > j else j)

    # ------------------------------------------------------------------
    def _islem_plani(self, k, t):
        ay = self.ay
        giris = float(self.c[t])
        sl = float(self.l[k.ilk_temas:t + 1].min() - ay.sl_tampon_atr * self.atr[t])
        tp = k.eh
        if ay.tp_modu == "likidite" and k.hedef_likidite is not None:
            tp = k.hedef_likidite
        k.karar_t, k.giris, k.sl, k.tp = t, giris, sl, float(tp)
        if giris >= tp:
            return self._gecersiz(k, t, "Fiyat onay anında hedefe ulaşmış")
        k.rr = round((tp - giris) / (giris - sl), 2)
        if k.rr < ay.min_rr:
            return self._gecersiz(k, t, f"Risk/ödül yetersiz ({k.rr} < {ay.min_rr})")
        k.durum = GECERLI
        k.gecmis.append((t, GECERLI, "Onaylar tamamlandı: " + ", ".join(
            x for x in k.onaylar if not x.endswith("_seviye"))))

    def _reddetme(self, j):
        o, h, l, c = self.o[j], self.h[j], self.l[j], self.c[j]
        rng = h - l
        if rng <= 0:
            return False
        cekic = (min(o, c) - l) / rng >= self.ay.fitil_oran and (c - l) / rng >= 0.6
        yutan = False
        if j > 0:
            po, pc = self.o[j - 1], self.c[j - 1]
            yutan = pc < po and c > o and c >= po and o <= pc
        return bool(cekic or yutan)

    def _mikro_tepe(self, eh_idx, rl):
        """Geri çekilme dibinden (rl) önceki YAKIN mikro yapı tepesi.
        rl'den önceki `mikro_bakis` bar içindeki son 1-1 pivot tepe; yoksa
        (merdiven gibi düz düşüşte) son 'daha düşük tepe' = h[rl-1].
        Uzak (EH'ye yakın) tepeler referans alınmaz; aksi halde onay
        hareket bittikten sonra gelir."""
        h = self.h
        bas = max(eh_idx + 1, rl - self.ay.mikro_bakis)
        if rl - 1 < bas:
            return None
        for j in range(rl - 1, bas - 1, -1):
            if j - 1 >= 0 and h[j] > h[j - 1] and h[j] >= h[j + 1]:
                return h[j]
        return float(h[rl - 1])

    def _ltf_mss(self, ilk_temas, j, z_ust):
        L = self.ltf
        bas = self.zaman[ilk_temas]
        bit = self.zaman[j + 1] if j + 1 < self.n else self.zaman[j] + self.bar_suresi
        m = (L["zaman"] >= bas) & (L["zaman"] < bit)
        idx = np.nonzero(m)[0]
        if len(idx) < 3:
            return False
        lo, hi, cl = L["l"][idx], L["h"][idx], L["c"][idx]
        r = int(np.argmin(lo))
        if lo[r] > z_ust:
            return False
        # dipten önceki son LTF mikro tepe (pencere başlangıcından da önceye bakılabilir)
        g = idx[r]
        mikro = None
        for q in range(g - 1, max(0, g - 50), -1):
            if L["h"][q] > L["h"][q - 1] and L["h"][q] >= L["h"][q + 1]:
                mikro = L["h"][q]
                break
        if mikro is None:
            return False
        return bool(np.any(cl[r + 1:] > mikro))
