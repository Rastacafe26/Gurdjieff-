"""Türkçe sinyal raporu."""

DURUM_TR = {"VALID": "VALID (onaylı)", "WAITING": "WAITING (potansiyel, onay bekliyor)",
            "INVALID": "INVALID"}


def _p(x):
    return "—" if x is None else f"{x:.6g}"


def sinyal_metni(s):
    sat = [
        f"── Kurulum {s['id']} | {s['sembol']} | {s['zaman_dilimi']} | {s['yon']} ──",
        f"Durum                 : {DURUM_TR.get(s['durum'], s['durum'])}",
        f"Yayın zamanı          : {s['olusma_zamani']}",
        f"Extreme High          : {_p(s['extreme_high'])}  ({s['extreme_high_zamani']})",
        f"Extreme Low           : {_p(s['extreme_low'])}  ({s['extreme_low_zamani']})",
        f"Fib yönü              : {s['fib_yonu']}",
        f"Fibonacci 0.5         : {_p(s['fib_0_5'])}  (bölge {_p(s['bolge_0_5'][0])} – {_p(s['bolge_0_5'][1])})",
        f"Likidite yapısı       : {s['likidite_yapisi']}",
        f"Likidite kalite skoru : {s['likidite_skoru']}/100",
        f"BOS                   : {_p(s['bos_seviyesi'])} ({s['bos_zamani']}), displacement {s['yer_degistirme_atr']} ATR",
    ]
    if s["ic_likidite"]:
        sat.append("İç likidite (bacakta alınan): " + ", ".join(_p(x["seviye"]) for x in s["ic_likidite"]))
    sat.append(f"Giriş onay durumu     : {s['onay_durumu']}")
    if s["giris"] is not None:
        sat += [
            f"Potansiyel giriş      : {_p(s['giris'])}  (onay barı kapanışı; backtest'te sonraki açılış)",
            f"Stop-loss             : {_p(s['stop_loss'])}",
            f"Take-profit           : {_p(s['take_profit'])}",
            f"Risk/ödül             : {s['risk_odul']}",
            f"Geçersizlik seviyesi  : {_p(s['gecersizlik_seviyesi'])} (işlem) / {_p(s['kurulum_gecersizlik'])} (yapı)",
        ]
    else:
        sat += [
            "Potansiyel giriş      : — (onay yok; işlem üretilmez)",
            f"Geçersizlik seviyesi  : {_p(s['fib_0_786_gecersizlik'])} (0.786 kapanış) / {_p(s['kurulum_gecersizlik'])} (yapı)",
        ]
    son = s["gecmis"][-1]
    sat.append(f"Son olay              : {son[0]} → {son[1]}: {son[2]}")
    return "\n".join(sat)
