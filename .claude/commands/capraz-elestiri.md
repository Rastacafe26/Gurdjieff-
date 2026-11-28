---
description: ANCIENT CODEX — Var olan bir heykel klasöründe çapraz eleştiri turunu (Faz 3) çalıştırır
argument-hint: <slug, ör. dikilitas-43-akbaba>
---

# ANCIENT CODEX Çapraz Eleştiri: $ARGUMENTS

`arastirma/heykeller/$ARGUMENTS/` klasöründeki uzman raporları için `ANCIENT-CODEX.md` protokolünün **Faz 3** adımını uygula.

1. Klasördeki raporları listele. Eksik uzman raporu varsa kullanıcıya bildir.
2. `elestirel-arastirmaci` ajanını çalıştır. Ajan bütün raporları denetlesin ve `elestirel-arastirmaci.md` dosyasını yazsın ya da güncellesin.
3. Protokoldeki akran eşleşmelerine göre beş uzmanı eleştiri modunda **paralel** çalıştır. Her biri yalnızca eleştirisini döndürsün, başka dosyaları düzenlemesin.
4. Bütün akran eleştirilerini `capraz-elestiri.md` dosyasında "Eleştiren → Eleştirilen" başlıklarıyla birleştir.
5. Denetçinin geri dönüş sorularını ilgili uzmanlara ilet. Uzmanlar kendi dosyalarını "Düzeltme notu" bölümüyle güncellesin.
6. `RAPOR.md` dosyası varsa, etiketi değişen iddiaları sentezde güncelle.

Kullanıcıya Türkçe bir özet ver: etiketi değişen iddialar, KRİTİK İHLALLER ve çözülemeyen çelişkiler. Commit ya da push **yapma**.
