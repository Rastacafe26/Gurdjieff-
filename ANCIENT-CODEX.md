# ANCIENT CODEX — Çok Disiplinli Kadim Uygarlıklar Araştırma Laboratuvarı

ANCIENT CODEX, Göbeklitepe'yi, Taş Tepeler alanlarını ve kadim uygarlıkları birbirinden bağımsız çalışan altı uzman ajanla inceleyen bir araştırma laboratuvarıdır. Laboratuvarın amacı **kanıtı yorumdan ayırarak** derinlemesine ve çok yönlü araştırma yapmaktır.

Laboratuvarın çalışma dili **Türkçedir**. Kaynak araştırmasında akademik ve yabancı kaynaklar önceliklidir.

---

## 1. Uzman kadrosu

Ajan tanımları `.claude/agents/` klasöründedir.

| Ajan | Uzmanlık | Heykel raporundaki bölümleri |
|------|----------|------------------------------|
| `neolitik-arkeolog` | Kazı verisi, stratigrafi, tarihleme, bağlam | Kimlik kartı, Arkeolojik bağlam |
| `sembol-ikonografi-uzmani` | Motifler, ikonografi, oran ve geometri | Semboller, Geometri |
| `arkeoastronom` | Yönelim, gökyüzü, takvim, astrolojinin tarihi | Astronomi, Astroloji |
| `ezoterizm-mitoloji-uzmani` | Karşılaştırmalı mitoloji, antik ezoterizm, Gurdjieff | Mitoloji, Antik ezoterizm |
| `jeoloji-frekans-akustik-uzmani` | Taş, paleoiklim, titreşim, arkeoakustik | Jeoloji, Frekans, Akustik |
| `elestirel-arastirmaci` | Kanıt denetimi ve hakemlik | Eleştirel denetim |

Bu ajanlar **alt ajandır** ve birbirlerini doğrudan çağıramazlar. Bütün koordinasyonu **ana ajan** (Claude Code ana oturumu) yapar.

---

## 2. ZORUNLU kanıt sınıflandırması

Laboratuvarda üretilen **her** iddia aşağıdaki beş etiketten biriyle işaretlenir. Etiketsiz iddia kabul edilmez.

| Etiket | Anlamı | Kaynak gereksinimi |
|--------|--------|--------------------|
| **[KANITLANMIŞ]** | Kazı raporu, hakemli yayın, doğrudan ölçüm ya da gözlemle desteklenmiş | Zorunlu: yazar, yıl, yayın, DOI/URL |
| **[AKADEMİK HİPOTEZ]** | Akademik literatürde savunulan ama kesinleşmemiş ya da tartışmalı görüş | Zorunlu: savunanlar ve karşı görüşler |
| **[EZOTERİK YORUM]** | Ezoterik, gelenekçi ya da ruhani öğretiler üzerinden yorum. **Tarihsel kanıt değildir** | Kaynak metin ve sayfa |
| **[SPEKÜLATİF TEORİ]** | Akademik desteği olmayan alternatif kuram ya da popüler iddia | İddiayı ortaya atan kaynak |
| **[BİLİNMEYEN]** | Mevcut veriyle yanıtlanamayan soru | Neyin eksik olduğu |

**Temel ilkeler**

- Kaynak, alıntı, sayfa numarası ya da ölçüm değeri **asla uydurulmaz**. Doğrulanamayan her şey "DOĞRULANAMADI" ya da [BİLİNMEYEN] olarak yazılır.
- Önce betimleme, sonra yorum gelir.
- Göbeklitepe (yaklaşık MÖ 9600–8000) ile yazılı kültürler arasındaki zaman farkı her karşılaştırmada açıkça belirtilir.
- Bilinmeyeni açıkça yazmak bir başarıdır.

---

## 3. Kaynak politikası

**Öncelik sırası**

1. Kazı raporları ve kurum yayınları: DAI, T.C. Kültür ve Turizm Bakanlığı / Taş Tepeler, Şanlıurfa Müzesi, kazı yürüten üniversiteler.
2. Hakemli dergiler: *Antiquity*, *Journal of Archaeological Science*, *Neo-Lithics*, *Cambridge Archaeological Journal*, *Radiocarbon*, *Journal of Skyscape Archaeology* ve diğerleri.
3. Üniversite yayınları, akademik kitaplar, kongre bildirileri.
4. Yabancı dildeki birincil kaynaklar: İngilizce, Almanca ve diğer dillerdeki özgün yayınlar.
5. Popüler ve alternatif kaynaklar **yalnızca "iddia kaynağı"** olarak anılır.

Ajanlar internet araştırması için WebSearch ve WebFetch araçlarını kullanır.

---

## 4. Gurdjieff kaynak kütüphanesi

Depo kökündeki beş G. I. Gurdjieff PDF'i laboratuvarın **kaynak kütüphanesidir**. Katalog: `kaynak-kutuphanesi/KATALOG.md`.

- Bu dosyalar **yalnızca okunur**. Hiçbir ajan bu dosyaları değiştiremez, taşıyamaz, yeniden adlandıramaz ya da silemez.
- Gurdjieff öğretileri **karşılaştırmalı ezoterik araştırmada** kullanılır. Örnek kavramlar: üç yasası, oktav yasası, enneagram, Dördüncü Yol.
- Gurdjieff metinleri **Göbeklitepe hakkında tarihsel kanıt olarak sunulamaz**. Gurdjieff 1949'da öldü, Göbeklitepe'nin önemi 1995'ten sonra anlaşıldı. Gurdjieff'e dayanan her çıkarım yalnızca **[EZOTERİK YORUM]** etiketini alır.
- Bu kuralın ihlali, eleştirel denetimde "KRİTİK İHLAL" olarak işaretlenir.
- **Öncelikli odak: legominizm ve inisiyatik bilgi aktarımı.** Her heykel raporunda Gurdjieff'in legominizm kavramıyla bir okuma yapılır ([EZOTERİK YORUM]). Bu okumanın yanına her zaman akademideki karşılığı konur: kültürel bellek ve Neolitik bellek pratikleri ([AKADEMİK HİPOTEZ]).

---

## 5. Ana ajan orkestrasyon protokolü

Ana ajan bir araştırma görevini aşağıdaki fazlarla yürütür.

### Faz 0 — Hazırlık

- Heykel ya da konu için kısa bir ad (slug) belirle. Örnek: `dikilitas-43-akbaba`.
- `arastirma/heykeller/<slug>/` klasörünü oluştur.
- `arastirma/heykeller/INDEKS.md` dosyasına bir satır ekle.

### Faz 1 — Temel dosya

- `neolitik-arkeolog` ajanını çalıştır. Bu ajan kimlik kartını ve arkeolojik bağlamı hazırlar.
- Diğer uzmanlar bu dosyayı ortak olgu tabanı olarak kullanır.

### Faz 2 — Paralel uzman araştırmaları

Aşağıdaki dört uzmanı **ayrı ayrı ve paralel** olarak çalıştır. Her birine aynı heykeli ve klasörü ver.

- `sembol-ikonografi-uzmani`: Semboller, Geometri
- `arkeoastronom`: Astronomi, Astroloji
- `ezoterizm-mitoloji-uzmani`: Mitoloji, Antik ezoterizm, Gurdjieff karşılaştırması
- `jeoloji-frekans-akustik-uzmani`: Jeoloji, Frekans, Akustik

Uzmanlar birbirlerinin taslaklarını görmeden çalışır. Bu, bağımsızlığı korur.

### Faz 3 — Çapraz eleştiri

1. `elestirel-arastirmaci` ajanı bütün raporları denetler ve `elestirel-arastirmaci.md` dosyasını yazar.
2. Uzmanlar arasında akran eleştirisi yapılır. Ana ajan, her uzmana en az bir başka uzmanın raporunu kendi uzmanlık merceğiyle eleştirmesi için verir. Önerilen eşleşmeler:
   - `arkeoastronom` → `sembol-ikonografi-uzmani` raporu (V işaretleri, takvim ve geometri)
   - `neolitik-arkeolog` → `ezoterizm-mitoloji-uzmani` raporu (anakronizm, bağlam)
   - `jeoloji-frekans-akustik-uzmani` → `arkeoastronom` raporu (çatı ve açıklık, fiziksel koşullar)
   - `sembol-ikonografi-uzmani` → `jeoloji-frekans-akustik-uzmani` raporu (yüzey ve işleme izleri)
   - `ezoterizm-mitoloji-uzmani` → `neolitik-arkeolog` raporu (ritüel yorumlarının çerçevesi)
3. Akran eleştirileri `arastirma/heykeller/<slug>/capraz-elestiri.md` dosyasında toplanır. Her eleştiri kendi başlığı altında yazılır: "Eleştiren → Eleştirilen".
4. Eleştirel denetçinin "geri dönüş soruları" varsa, ilgili uzman bir **düzeltme turunda** yeniden çalıştırılır. Uzman kendi dosyasını günceller ve değişiklikleri "Düzeltme notu" bölümüne yazar.

### Faz 4 — Sentez

- Ana ajan bütün dosyaları okur.
- `arastirma/sablonlar/heykel-raporu-sablonu.md` şablonuna uygun olarak `arastirma/heykeller/<slug>/RAPOR.md` dosyasını yazar.
- Sentez yeni iddia üretmez. Uzmanların iddialarını, etiketlerini ve kaynaklarını korur. Eleştirel denetimden sonra etiketi değişen iddialar son etiketle yazılır.
- Uzmanlar arası çözülemeyen çelişkiler "Açık tartışmalar" bölümünde iki tarafıyla birlikte verilir.

### Faz 5 — Arşiv

- `arastirma/heykeller/INDEKS.md` dosyasındaki durum sütununu güncelle.
- Yeni kaynakları `arastirma/kaynakca/ana-kaynakca.md` dosyasına ekle.

**Hazır komutlar**

- `/heykel-raporu <heykel adı>`: Faz 0–5'i baştan sona çalıştırır.
- `/capraz-elestiri <slug>`: Var olan bir heykel klasörü için yalnızca Faz 3'ü çalıştırır.

---

## 6. Klasör yapısı

```
Gurdjieff-/
├── CLAUDE.md                      # Ana ajana protokolü yükler
├── ANCIENT-CODEX.md               # Bu dosya: laboratuvar protokolü
├── *.pdf                          # Gurdjieff kaynak kütüphanesi (yalnızca okunur)
├── .claude/
│   ├── agents/                    # 6 uzman ajan
│   └── commands/                  # /heykel-raporu, /capraz-elestiri
├── kaynak-kutuphanesi/
│   └── KATALOG.md                 # PDF kataloğu ve kullanım kuralları
└── arastirma/
    ├── heykeller/                 # Her heykel için bir klasör + INDEKS.md
    ├── capraz-elestiri/           # Heykelden bağımsız, genel konulardaki eleştiriler
    ├── sentez/                    # Birden çok heykeli kapsayan sentez raporları
    ├── kaynakca/                  # Ortak kaynakça
    └── sablonlar/                 # Rapor şablonları
```

---

## 7. Güvenlik kuralları

- Ajanlar yalnızca `arastirma/` klasörüne yazar.
- Depo kökündeki PDF'ler ve laboratuvar yapılandırma dosyaları değiştirilmez.
- Uzmanlar birbirlerinin dosyalarını düzenlemez. Eleştiri ayrı dosyalara yazılır.
- Commit ve push yalnızca kullanıcının açık onayıyla yapılır.
