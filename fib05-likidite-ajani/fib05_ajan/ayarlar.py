"""Strateji parametreleri. Tüm eşikler ATR cinsindendir; böylece farklı
piyasa ve zaman dilimlerinde aynı kurallar ölçeklenebilir."""
from dataclasses import dataclass, field


@dataclass
class Ayarlar:
    # --- Swing (pivot) tespiti ---
    pivot_sol: int = 3            # pivot için solda gereken bar sayısı
    pivot_sag: int = 3            # pivot ONAYI için sağda gereken bar (onay gecikmesi)
    atr_periyot: int = 14

    # --- Likidite tespiti ---
    esit_tolerans_atr: float = 0.15   # "eşit" seviye toleransı (ATR x)
    min_dokunus: int = 2              # havuz için en az swing dokunuşu
    min_ayrim_bar: int = 3            # iki dokunuş arası en az bar
    likidite_bakis: int = 150         # havuz ömrü (son dokunuştan itibaren bar)
    min_likidite_skoru: float = 50.0  # 0-100; altındaki havuzlar tetikleyici olamaz
    konsolidasyon_bar: int = 20
    konsolidasyon_atr: float = 3.0    # pencere aralığı <= x*ATR ise konsolidasyon
    belirginlik_bar: int = 30         # seviye, öncesindeki bu kadar barın uç noktası mı?

    # --- Ekstrem / bacak seçimi ---
    bos_bekleme: int = 40             # süpürmeden sonra BOS için en çok bar
    bacak_bekleme: int = 60           # BOS'tan sonra ekstremin onayı için en çok bar
    min_bacak_atr: float = 3.0        # baskın aralık en az x*ATR
    max_yeniden_capa: int = 3         # aynı dip için en çok yeniden çapalama

    # --- Fibonacci ---
    bolge_yari_genislik: float = 0.05  # 0.5 bölgesi = [0.45, 0.55]
    gecersiz_seviye: float = 0.786     # bu seviyenin ötesinde KAPANIŞ = kurulum geçersiz
    max_bekleme: int = 60              # ekstremden sonra 0.5'e gelme süresi (bar)

    # --- Giriş onayı ---
    onay_penceresi: int = 8            # ilk temastan sonra onay için bar
    fitil_oran: float = 0.5            # reddetme mumu: fitil / mum aralığı
    mikro_bakis: int = 5               # MSS referansı: geri çekilme dibinden önceki en çok bar
    yer_degistirme_atr: float = 1.0    # displacement: gövde >= x*ATR
    gerekli_onaylar: tuple = ("ret", "mss")
    ltf_zorunlu: bool = True           # LTF verisi verilirse LTF MSS de zorunlu

    # --- Risk ---
    sl_tampon_atr: float = 0.10
    min_rr: float = 1.5
    tp_modu: str = "ekstrem"           # "ekstrem" ya da "likidite" (ekstremin ötesindeki havuz)

    # --- Backtest ---
    maliyet_fiyat: float = 0.0         # işlem başına toplam maliyet (fiyat birimi: spread+komisyon)
    max_tutma_bar: int = 200
