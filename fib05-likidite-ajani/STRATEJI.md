# Likidite Tabanlı Fibonacci 0.5 Ajanı: Kural Seti

> **Bu belge ve kod yalnızca analiz ve backtest içindir. Canlı işlem yapılmaz, emir gönderilmez.**
> Yatırım tavsiyesi değildir.

## 0. Temel ilke: sıralama zorunludur

```
LİKİDİTE (havuz + skor)  →  SÜPÜRME  →  BOS  →  EKSTREMLER  →  FIB 0.5  →  ONAY  →  RİSK  →  SİNYAL
```

Bir adım sağlanmadan sonraki adıma geçilmez. Fibonacci **asla** keyfi bir swing çiftine çizilmez.
Kuralların tamamı yön bakımından simetriktir. SHORT kurulumlar, fiyat serisi aynalanarak (tepe ↔ dip)
aynı LONG kurallarıyla bulunur. Aşağıda LONG anlatılmıştır.

Bütün mesafe eşikleri **ATR(14)** cinsindendir. Bu sayede kurallar farklı piyasa ve zaman dilimlerinde ölçeklenir.

---

## 1. Swing tespiti (repaint yok)

- `i` barı **swing dibi** sayılır, eğer `low[i]` soldaki 3 barın hepsinden **kesin** düşükse ve sağdaki 3 bara eşit ya da onlardan düşükse.
- Swing tepe tanımı simetriktir.
- Bir pivot ancak `i + 3` barında **onaylanır**. Ajan `t` anında yalnızca `i ≤ t − 3` pivotlarını görür.
- Onaylanmış bir pivot bir daha silinmez ya da taşınmaz.

## 2. Likidite tespiti

**Havuz:** Onaylı swing diplerinden oluşur.

- Yeni bir dip, mevcut bir havuzun seviyesine `0.15 × ATR` mesafe içindeyse ve son dokunuştan en az 3 bar sonra geldiyse o havuza **dokunuş** olarak eklenir.
- Aksi halde yeni bir havuz açılır.
- En az 2 dokunuşu olan havuz **geçerli** sayılır.
- Havuz seviyesi, dokunuşların en düşüğüdür. Stoplar bu seviyenin altında birikir.

**Likidite kalite skoru (0–100).** Yalnızca `0..t` verisiyle hesaplanır ve süpürme anında dondurulur.

| Bileşen | Puan | Ölçüt |
|---|---|---|
| Dokunuş sayısı | 0–30 | 2 dokunuş = 10, 3 = 20, 4+ = 30 |
| Sıkılık | 0–15 | Dokunuşların yayılımı / tolerans |
| Reddetme fitilleri | 0–15 | Seviyeye ±tolerans içinde inip uzağa kapanan, pivot olmayan barlar (5+ = tam puan) |
| Süre | 0–15 | İlk ile son dokunuş arası (30+ bar = tam puan) |
| Konsolidasyon | 15 | Son 20 bar aralığı ≤ 3 × ATR ise |
| Belirginlik | 10 | Seviye, öncesindeki 30 barın en düşük noktası ise (herkesin gördüğü dip) |

**Eşik: 50.** Sadece iki dibin birbirine yakın olması en fazla 10 + 15 = **25** puan eder ve tek başına **likidite sayılmaz**.
Eşiği geçmek için ek kanıt gerekir: reddetmeler, süre, konsolidasyon ya da belirginlik.

Buy-side havuzlar (tepelerin üstü) aynı yöntemle bulunur. Bu havuzlar "iç likidite" ve hedef bilgisi için raporlanır.

## 3. Ekstrem High / Low seçimi

1. **Süpürme:** Skoru ≥ 50 olan geçerli bir sell-side havuzun seviyesinin altına fiyat iner (`low[t] < seviye`). Skoru düşük havuzların süpürülmesi **dikkate alınmaz**.
2. **Extreme Low (EL):** Süpürmeden sonraki en düşük dip.
3. **BOS / MSS:** En geç 40 bar içinde, EL'den önceki son onaylı swing tepenin **üstünde kapanış** olmalıdır. BOS yoksa aday düşer.
4. **Extreme High (EH):** EL'den sonraki en yüksek tepe. EH, pivot olarak onaylandığında, yani 3 bar boyunca aşılmadığında sabitlenir.
5. **Baskın aralık:** `EH − EL ≥ 3 × ATR` olmalıdır. Aradaki küçük iç swingler bu tanım gereği yok sayılır, çünkü yalnızca bacağın uç noktaları kullanılır.

Bu yapı tamamlandığında kurulum yayınlanır (durum **WAITING**) ve EL/EH **dondurulur**.

## 4. Fibonacci

- Çizim **EL → EH** yönündedir (yükseliş bacağı): 0 = EH, 1 = EL.
- **0.5 = (EH + EL) / 2.** Değerlendirme bölgesi 0.45–0.55 arasıdır.
- 0.5'e gelmek tek başına **işlem değildir**.

## 5. Kurulumun yaşam döngüsü ve giriş onayı

| Olay | Sonuç |
|---|---|
| Fiyat 0.5'e gelmeden EH aşıldı | **INVALID** ("yeni bacak"). Aynı EL ile **yeni kimlikli** kurulum açılabilir (en çok 3 kez); eski kurulum değiştirilmez. |
| 0.786 altında kapanış ya da EL kırılımı | **INVALID** (geri çekilme çok derin) |
| EH'den sonraki 60 bar içinde 0.5'e gelmedi | **INVALID** (süre doldu) |
| İlk temastan sonraki 8 bar içinde onaylar tamamlanmadı | **INVALID** (onaysız) |
| Gerekli onayların hepsi oluştu ve R:R ≥ 1.5 | **VALID** |

**Onaylar** (`gerekli_onaylar` ile seçilir):

- `ret` (reddetme mumu): Bölgeye dokunan, bölgenin altına kapanmayan bir **çekiç** (alt fitil ≥ mum aralığının %50'si, kapanış aralığın üst %40'ında) ya da **yutan boğa** mumu.
- `mss` (market structure shift): Geri çekilme dibinden önceki **yakın** mikro yapı tepesinin üstünde kapanış. Referans, dipten önceki en çok 5 bar içindeki son 1-1 pivot tepedir. Böyle bir pivot yoksa önceki barın tepesi kullanılır.
- `disp` (displacement): Gövdesi ≥ 1 × ATR olan boğa mumu. Varsayılan olarak yalnızca bilgi amaçlıdır.
- `ltf` (alt zaman dilimi MSS): LTF verisi verilirse, HTF temas penceresinde LTF bölgede dip yapmalı ve ardından son LTF mikro tepenin üstünde kapanış görülmelidir. HTF barı kapanmadan sonraki LTF verisi kullanılmaz.

Varsayılan: `ret + mss`. LTF verisi verildiğinde buna `ltf` de eklenir.

## 6. Risk yönetimi

| Alan | Kural |
|---|---|
| Giriş | Onay barının kapanışı. Backtest'te bir **sonraki barın açılışı** kullanılır. |
| Stop-loss | İlk temastan onaya kadarki en düşük dip − 0.1 × ATR |
| Geçersizlik | İşlem için stop seviyesi; yapı için EL. Tanımlı geçersizlik olmadan sinyal **üretilmez**. |
| Take-profit | EH (tepenin üstündeki buy-side likidite). İsteğe bağlı `tp_modu="likidite"` ile EH'nin üstündeki ilk süpürülmemiş havuz hedeflenir. |
| R:R | `(TP − giriş) / (giriş − SL)`. 1.5'in altındaysa **INVALID**. |

## 7. Sinyal çıktısı

Her kurulum için şu alanlar raporlanır: sembol, zaman dilimi, yön, Extreme High/Low (zamanlarıyla), Fib 0.5 ve bölge,
likidite yapısı, kalite skoru ve bileşenleri, BOS, iç likidite, onay durumu (✔/✘), giriş, SL, TP, R:R, geçersizlik seviyeleri
ve durum (**VALID / WAITING / INVALID**). Her durum değişikliği zaman damgasıyla `gecmis` alanına yazılır.

- **WAITING** = potansiyel sinyal (henüz işlem yok).
- **VALID** = onaylı sinyal.

## 8. Backtest yöntemi

- Olay tabanlıdır, bar bar ilerler. Canlı analizle **aynı motor** kullanılır.
- Giriş, onaydan sonraki barın açılışındadır. Aynı barda hem SL hem TP görülürse **SL kabul edilir** (muhafazakâr varsayım).
- Maliyet her işlemde fiyat birimi olarak düşülür (EURUSD için 1 pip).
- Veri ilk %60 / son %40 olarak bölünür. Kurallar son %40'a bakılarak ayarlanmamıştır.
- Karşılaştırma için **saf Fib 0.5** stratejisi de çalıştırılır: her onaylı swing bacağında 0.5'e limit emir, likidite şartı ve onay olmadan.
- `testler/test_motor.py::test_repaint_yok_gercek_veri` testi şunu doğrular: veri 1500, 2600 ve 3900. barlarda kesildiğinde, o ana kadar yayınlanan her kurulumun ekstremleri, Fib seviyeleri ve olay geçmişi tam veriyle çalıştırılanla **birebir aynıdır**.

## 9. Backtest sonuçları (gerçek veri, 2026-12-04'te çalıştırıldı)

**Veri:** Herkese açık `kernc/backtesting.py` test verileri.

- EURUSD 1 saatlik, 5000 bar (2017-04-19 → 2018-02-07)
- GOOG günlük, 2148 bar (2004-08-19 → 2013-03-01)
- EURUSD 4 saatlik veri, 1 saatlik veriden türetildi.

Varyantlar sonuca bakılmadan **önceden tanımlandı**. Bu bir optimizasyon değildir.

| Veri | Min skor | Varyant | İşlem | Kazanma % | Ort. R | Toplam R | PF | Max DD (R) | OOS işlem / ort. R |
|---|---|---|---|---|---|---|---|---|---|
| EURUSD 1h | 50 | A ret+mss (varsayılan) | 0 | — | — | — | — | — | 0 / — |
| EURUSD 1h | 50 | B yalnız ret | 5 | 60.0 | 0.99 | 4.95 | 3.3 | 1.09 | 2 / 0.68 |
| EURUSD 1h | 50 | C yalnız mss | 1 | 0.0 | −1.05 | −1.05 | 0.0 | 1.05 | 0 / — |
| EURUSD 1h | 35 | A ret+mss | 1 | 0.0 | −1.04 | −1.04 | 0.0 | 1.04 | 1 / −1.04 |
| EURUSD 1h | 35 | B yalnız ret | 10 | 50.0 | 0.62 | 6.16 | 2.16 | 3.21 | 4 / 0.59 |
| EURUSD 1h | 35 | C yalnız mss | 3 | 0.0 | −1.04 | −3.13 | 0.0 | 3.13 | 1 / −1.04 |
| EURUSD 1h | — | **Saf Fib 0.5** | 96 | 45.8 | **−0.13** | −12.54 | 0.77 | 15.37 | 42 / −0.19 |
| EURUSD 4h (+1h LTF) | 50 | B yalnız ret | 2 | 50.0 | 0.67 | 1.33 | 2.3 | 1.03 | 0 / — |
| EURUSD 4h (+1h LTF) | 50 | D ret+ltf | 2 | 50.0 | 0.66 | 1.32 | 2.28 | 1.04 | 0 / — |
| EURUSD 4h (+1h LTF) | 35 | B yalnız ret | 5 | 40.0 | 0.14 | 0.71 | 1.23 | 3.12 | 2 / 0.22 |
| EURUSD 4h (+1h LTF) | — | **Saf Fib 0.5** | 27 | 48.1 | **−0.08** | −2.01 | 0.86 | 7.23 | 11 / −0.13 |
| GOOG 1d | 50 | B yalnız ret | 1 | 100 | 4.64 | 4.64 | — | 0 | 1 / 4.64 |
| GOOG 1d | 35 | B yalnız ret | 8 | 25.0 | −0.14 | −1.15 | 0.81 | 6.0 | 3 / 1.28 |
| GOOG 1d | — | **Saf Fib 0.5** | 35 | 48.6 | **−0.05** | −1.85 | 0.9 | 5.06 | 15 / −0.23 |

Tablodan çıkarılan varyantların tamamı 0 işlem verdi. Bunlar: 4h'de A, C ve E varyantları; GOOG'da A ve C varyantları.
Tam çıktıyı yeniden üretmek için `python duyarlilik.py` kullanılabilir.

### Yorum (dürüst okuma)

1. **Saf Fib 0.5 (her swing'e Fib) üç veri setinin hepsinde ve örneklem dışında negatif beklenti verdi.**
   Bu, "her swing'e Fib çizme" kuralının gerekçesini bu veriler üzerinde destekliyor.
2. **Varsayılan kural seti (ret + mss) bu verilerde neredeyse hiç işlem üretmedi.** Nedeni şudur:
   aynı zaman diliminde MSS çoğunlukla hareketin büyük kısmı bittikten sonra oluşuyor ve R:R filtresi (≥ 1.5) bu girişleri reddediyor.
   Gerekçe budur: MSS onayı **alt zaman diliminde** aranmalıdır.
3. "Yalnız reddetme mumu" varyantı EURUSD 1h'de pozitif görünüyor (5–10 işlem). Ancak bu örneklem **istatistiksel olarak anlamsız** derecede küçüktür.
   Kazanmaların ve kayıpların birkaçının yön değiştirmesi sonucu tersine çevirebilir. GOOG'da skor 35 ile aynı varyant negatiftir.
4. **Sonuç:** Strateji şu an **canlı kullanım için önerilemez.** Şunlar gerekir:
   - Çok yıllı ve çok sembollü veri, gerçek LTF verisi (örneğin 4h/1h + 15m/5m).
   - Kayan pencere (walk-forward) testi.
   - Kurulum başına en az birkaç yüz işlem.
   - Gerçekçi spread ve kayma modeli.

## 10. Bilinen sınırlamalar

- **Bar içi sıra bilinmiyor.** Aynı barda SL ve TP görülürse SL varsayılır, bu da sonuçları kötümser yapar.
- **Hafta sonu boşlukları** SL'nin ötesinde açılışa yol açabilir. Bu durumda çıkış açılış fiyatından yapılır.
- **Hedef seçimi basit:** Kısmi kâr alma ya da trailing stop yok.
- **Eşzamanlı işlem sınırı yok.** Her kurulum bağımsız simüle edilir.
- **Hacim kullanılmıyor.** Likidite yalnızca fiyat yapısından çıkarılıyor; gerçek emir defteri verisi yok.
