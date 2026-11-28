---
description: ANCIENT CODEX — Bir heykel/dikilitaş için 6 uzmanla tam araştırma raporu hazırlar (Faz 0–5)
argument-hint: <heykel adı, ör. "Dikilitaş 43 (Akbaba Taşı)">
---

# ANCIENT CODEX Heykel Raporu: $ARGUMENTS

`ANCIENT-CODEX.md` dosyasındaki orkestrasyon protokolünü **"$ARGUMENTS"** için baştan sona uygula. Kullanıcıya her fazın başında ve sonunda Türkçe kısa bir bilgi ver.

1. **Faz 0 — Hazırlık**
   - Heykeli tanımla ve bir slug belirle (Türkçe karakter kullanmadan, küçük harf ve tirelerle).
   - `arastirma/heykeller/<slug>/` klasörünü oluştur.
   - `arastirma/heykeller/INDEKS.md` dosyasına "devam ediyor" durumuyla bir satır ekle.
   - Heykel belirsizse (örneğin birden fazla alanda aynı ad kullanılıyorsa) kullanıcıya sor.
2. **Faz 1:** `neolitik-arkeolog` ajanını çalıştır. Çıktısı `neolitik-arkeolog.md` dosyasıdır.
3. **Faz 2:** Şu dört ajanı **tek mesajda paralel** çalıştır: `sembol-ikonografi-uzmani`, `arkeoastronom`, `ezoterizm-mitoloji-uzmani`, `jeoloji-frekans-akustik-uzmani`. Her birine heykel adını, slug'ı ve yazacağı dosya yolunu ver. Her birine şunu hatırlat: rapor şablonundaki kendi bölümlerini ayrı ayrı yazacak ve beş etiketi zorunlu olarak kullanacak.
4. **Faz 3 — Çapraz eleştiri**
   - `elestirel-arastirmaci` ajanını çalıştır.
   - Protokoldeki akran eşleşmeleriyle beş uzmanı paralel olarak eleştiri modunda çalıştır. Her biri eleştirisini döndürsün. Ana ajan bu eleştirileri `capraz-elestiri.md` dosyasında birleştirsin.
   - Denetçinin geri dönüş soruları varsa ilgili uzmanlarla tek bir düzeltme turu yap.
5. **Faz 4 — Sentez:** `arastirma/sablonlar/heykel-raporu-sablonu.md` şablonuna göre `RAPOR.md` dosyasını yaz. Sentez yeni iddia üretmez, etiketleri ve kaynakları korur.
6. **Faz 5 — Arşiv:** İndeksi "tamamlandı" olarak güncelle. Yeni kaynakları `arastirma/kaynakca/ana-kaynakca.md` dosyasına ekle.

Son olarak kullanıcıya şunları özetle: oluşturulan dosyalar, en güçlü [KANITLANMIŞ] bulgular, en önemli [BİLİNMEYEN] noktalar ve KRİTİK İHLAL varsa onlar. Commit ya da push **yapma**.
