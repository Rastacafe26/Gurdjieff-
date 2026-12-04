# Likidite Tabanlı Fibonacci 0.5 Analiz Ajanı

Kural tabanlı bir analiz ve backtest aracıdır. Sırası şöyledir:
likidite → süpürme → BOS → ekstremler → Fib 0.5 → onay → risk.

**Canlı işlem yapmaz.**

Kuralların tamamı ve backtest sonuçları: [STRATEJI.md](STRATEJI.md)

## Kurulum

```bash
pip install pandas numpy pytest
./veri_indir.sh                       # gerçek örnek veri (EURUSD 1h, GOOG 1d)
```

## Kullanım

```bash
# Son 5 kurulumun raporu (VALID / WAITING / INVALID)
python calistir.py analiz --csv veri/EURUSD.csv --sembol EURUSD --zd 1h --son 5

# Backtest: strateji ve saf Fib 0.5 karşılaştırması, ilk %60 / son %40 bölmeli
python calistir.py backtest --csv veri/EURUSD.csv --sembol EURUSD --zd 1h --maliyet 0.0001

# 4h HTF + 1h LTF onayı
python calistir.py backtest --csv veri/EURUSD.csv --htf 4h --ltf-ile --onaylar ret,ltf

# Kendi verinle: CSV sütunları zaman, open, high, low, close
python calistir.py analiz --csv benim.csv --ltf-csv benim_15m.csv --sembol XAUUSD --zd 1h

# Önceden tanımlı varyant tablosu
python duyarlilik.py veri/EURUSD.csv veri/GOOG.csv

# Testler (repaint testi gerçek veriyle)
FIB05_VERI=veri/EURUSD.csv python -m pytest testler -q
```

Parametrelerin tamamı `fib05_ajan/ayarlar.py` dosyasındadır.

## Dosyalar

| Dosya | Görev |
|---|---|
| `fib05_ajan/gostergeler.py` | ATR, onaylı pivotlar |
| `fib05_ajan/likidite.py` | Havuz tespiti, kalite skoru, süpürme |
| `fib05_ajan/motor.py` | Bar bar durum makinesi (aday → kurulum → onay → plan) |
| `fib05_ajan/ajan.py` | Veri yükleme, iki yön (aynalama), çıktı alanları |
| `fib05_ajan/backtest.py` | Muhafazakâr simülasyon, saf Fib 0.5 kıyası, metrikler |
| `fib05_ajan/rapor.py` | Türkçe sinyal raporu |
