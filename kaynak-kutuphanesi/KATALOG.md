# ANCIENT CODEX — Gurdjieff Kaynak Kütüphanesi Kataloğu

PDF'ler **depo kökünde, özgün adlarıyla** durur. Güvenlik için taşınmamış, kopyalanmamış ve yeniden adlandırılmamışlardır. Bu klasörde yalnızca katalog bulunur.

## Okuma yolu (önemli)

Dosya adlarından üçü Unicode NFD biçiminde kaydedilmiş, bu yüzden `Read` aracı bu adlarla dosyayı açamaz. Bunun için `kaynak-kutuphanesi/pdf/` klasöründe özgün dosyaları gösteren **ASCII adlı kısayollar (symlink)** vardır. Okumak için her zaman bu yolları kullan:

| # | Okuma yolu |
|---|------------|
| 1 | `kaynak-kutuphanesi/pdf/1-olaganustu-insanlarla-karsilasmalar.pdf` |
| 2 | `kaynak-kutuphanesi/pdf/2-dorduncu-yol.pdf` |
| 3 | `kaynak-kutuphanesi/pdf/3-hepsi-ve-her-sey-1.pdf` |
| 4 | `kaynak-kutuphanesi/pdf/4-gelen-iyiligin-habercisi.pdf` |
| 5 | `kaynak-kutuphanesi/pdf/5-beelzebubtan-torununa-masallar.pdf` |

Kısayollar yalnızca okuma kolaylığı sağlar. Özgün PDF'ler depo kökünde aynen durur.

## Kullanım kuralları

1. **Yalnızca okunur.** Hiçbir ajan bu dosyaları değiştiremez, taşıyamaz, yeniden adlandıramaz ya da silemez.
2. **Kullanım amacı:** karşılaştırmalı ezoterik araştırma. Örnek kavramlar: üç yasası, oktav (yedi) yasası, enneagram, Dördüncü Yol, kozmoloji, Beelzebub alegorileri.
3. **Tarihsel kanıt değildir.** Gurdjieff 1949'da öldü, Göbeklitepe'nin önemi 1995'ten sonra anlaşıldı. Bu metinlere dayanan her iddia yalnızca **[EZOTERİK YORUM]** etiketini alır.
4. **Okuma yöntemi:** `Read` aracıyla, `pages` parametresi vererek okunur. Bir istekte en fazla 20 sayfa okunabilir. Önce içindekiler bölümü okunmalıdır.
5. **Atıf biçimi:** Gurdjieff, *Kitap adı*, çev. <çevirmen>, PDF s. <n>.

## Katalog

| # | Dosya (depo kökü) | Eser | PDF sayfası | Not |
|---|-------------------|------|-------------|-----|
| 1 | `0063_Olaghanustu_Insanlarla_Qarshilashmalar_G_I_Gurdjieff_Fuad_Seven.pdf` | *Olağanüstü İnsanlarla Karşılaşmalar* (Meetings with Remarkable Men), çev. Fuad Seven | 339 | Yarı otobiyografik ve alegorik. Sarmung Kardeşliği ve Orta Asya yolculukları anlatısı içerir. |
| 2 | `G. I. Gurdjieff - Dördüncü Yol.pdf` | *Dördüncü Yol* | 646 | Öğreti metni. Basım ve derleyici bilgisi ilk sayfalardan doğrulanmalı. |
| 3 | `G. I. Gurdjieff -1.Hepsi ve Her Şey.pdf` | *Hepsi ve Her Şey* (All and Everything), 1. kitap | 1245 | 5 numaralı dosyayla aynı sayfa sayısına sahip ama farklı bir dosya. Muhtemelen farklı bir tarama ya da baskı. |
| 4 | `G_I_Gurdjieff_Gelen_İyiliğin_Habercisi_Çağdaş_İnsanlığa_İlk_Çağrı.pdf` | *Gelen İyiliğin Habercisi: Çağdaş İnsanlığa İlk Çağrı* (The Herald of Coming Good) | 66 | Kısa bir bildiri metni. |
| 5 | `Hepsi_Her_Şey_Beelzebubtan_Torununa_Masallar_G_I_Gurdjieff.pdf` | *Hepsi ve Her Şey: Beelzebub'tan Torununa Masallar* | 1245 | Kozmoloji, Atlantis ve "kadim uygarlıklar" alegorileri, titreşim ve oktav anlatıları içerir. |

### Dosya bütünlüğü (SHA-256, laboratuvar kurulumu sırasında, 2026-11-27)

```
21547fe79ec0a80d49b5cb761bcd4a4fe15d8bac927c5b20e7e934bc11857e97  0063_Olaghanustu_Insanlarla_Qarshilashmalar_G_I_Gurdjieff_Fuad_Seven.pdf
c6715a1d69bbeb2f380cc0f48e8a575d99a07e9961d50da57380d07ccff2a56d  G. I. Gurdjieff - Dördüncü Yol.pdf
f6ddca6304edfbef84e0e14d53a1d136bc8ee62590e37112eb8cdd1d75396fc0  G. I. Gurdjieff -1.Hepsi ve Her Şey.pdf
ac381f0fce1e713a783ed5cda879092c65bd952b66e69b4342aa7bb006296027  G_I_Gurdjieff_Gelen_İyiliğin_Habercisi_Çağdaş_İnsanlığa_İlk_Çağrı.pdf
5061ac8eb59b75b42bb4b895f6758ec1160f536939e6b465564f0e381f5afa57  Hepsi_Her_Şey_Beelzebubtan_Torununa_Masallar_G_I_Gurdjieff.pdf
```

Depo kökünde şu komutla bütünlük denetlenebilir: `sha256sum *.pdf`

## Görevlendirme

- **Birincil kullanıcı:** `ezoterizm-mitoloji-uzmani`.
- **Alıntı doğrulama:** `elestirel-arastirmaci`.
- **Sınırlı karşılaştırma:** `jeoloji-frekans-akustik-uzmani` (oktav ve titreşim kavramları), `arkeoastronom` (kozmoloji), `sembol-ikonografi-uzmani` (enneagram görsel karşılaştırması).
