# Havya ucuna termokupl bağlantısı — K tipi + MAX6675

Bu belge, 30 W / 220 V havyanın **ucuna K tipi termokuplun nasıl takılacağını**, kablosunun nasıl
çekileceğini, MAX6675'e ve Uno'ya nasıl bağlanacağını, ilk denemede nelere bakılacağını anlatır.
Görsel özet: `termokupl_montaj.png`.

> **Kısa cevap:** Boncuk, ucun **tabanındaki paslanmaz kılıfın altına** yaylı kelepçe ile
> bastırılır; K tipi kablosu 200 °C fiberglas kılıf içinde, şebeke kablosundan ayrı, bükümlü çift
> olarak tutamaktan çıkarılır; MAX6675'e **kendi K tipi konnektörüyle** girilir. Ama bunlardan önce
> **uç izolasyonu ve PE sürekliliği ölçülür**; geçmiyorsa termokupl bağlanmaz.

---

## 0) Neden bu kadar dikkat?

Havyanın rezistansı 220 V ile besleniyor. Uç ile rezistans arasında izolasyon zayıfsa veya uç
topraklanmamışsa, uca değen **metal kılıflı bir termokupl** üzerinden MAX6675'e, oradan Uno'nun
GND'sine ve USB kabloğuna kadar şebeke gerilimi taşınabilir. Bu, hem ölçüm cihazını hem de dokunan
kişiyi öldürebilecek bir kaçak demektir.

Bu projede kural nettir:

- **Uç PE'ye bağlı olacak** (3 telli kablo, topraklı fiş, topraklı metal kutu).
- **Isıtıcı ile uç arasında galvanik izolasyon** olacak.
- **İkisinden biri yoksa termokupl bağlanmaz**; açık çevrim % güç modunda kalınır.

Termokuplun kendi gövdesi izole (ungrounded junction) olsa bile bu kural değişmez: izolasyon
yalnızca normal çalışmada yalıtım sağlar, arıza anında (rezistans sargısı uca değerse) korumaz.

---

## 1) Gerekli malzemeler

| Malzeme | Not |
|---|---|
| K tipi termokupl, **topraklı (grounded) junction**, 1 m | BOM'daki `TC1`; uç PE'de olduğu için topraklı jonksiyon daha hızlı yanıt verir |
| Mini K tipi konnektör (erkek/dişi) | Polariteyi karıştırmamak için; pinler geniş/dar |
| MAX6675 modülü | SPI, 0,25 °C çözünürlük, soğuk uç telafili |
| 200 °C fiberglas / silikon kılıf, 4–6 mm | Kablo koruması |
| Ferrit boncuk (klipsli, 5 mm) | TRIAC anahtarlama gürültüsü için |
| Paslanmaz mini kelepçe veya yaylı klips | Yöntem 1 |
| 1,6 mm matkap, M2 setskur + küçük bilezik | Yöntem 2 |
| 1200 °C seramik yapıştırıcı (sodyum silikat / fırın çimentosu) | Yöntem 3 |
| Kapton bant, ısı tabancası, pens, keski | Montaj |

K tipi **uzatma kablosu** kullanın; araya bakır kablo eklemeyin. Bakır ek, ölçüm noktasında yeni
bir termoelektrik jonksiyon oluşturur ve okumayı onlarca derece kaydırır. Konnektör de K tipi
olmalı (sarı/kırmızı gövde).

---

## 2) Önce ölç: uç izolasyonu ve PE

Havya **fişten çekik** ve **soğuk** olacak. Ölçümleri uç ile şebeke kabloları arasında yapın.

| # | Ölçüm | Alet | Geçme ölçütü |
|---|---|---|---|
| 1 | Uç ↔ L, uç ↔ N | Dijital multimetre, direnç/continuity | **OL / sonsuz** (hiçbir zaman 0 Ω veya birkaç kΩ değil) |
| 2 | Uç ↔ ısıtıcı uçları | 500 V megohmmetre (izolasyon test cihazı) | **≥ 100 MΩ** (en az 10 MΩ). Düşükse uç izole değil |
| 3 | Uç ↔ PE, gövde ↔ PE | Multimetre süreklilik | **0 Ω** (topraklı uç). Kutu metal ise kutu da PE'de |

Ek olarak:

- Fişte **toprak pini** var mı, kablo 3 telli mi? Yalnızca 2 telli (L-N) havyada uç topraklı olamaz.
- Uç, gövdeye göre **sallanınca** direnç değişiyor mu? Değişiyorsa iç tesisat gevşek; havya açılmaz.
- İlk enerji: **30 mA RCD** + **seri lamba** (60–100 W) üzerinden verin. Seri lamba parlak yanıyorsa
  kaçak vardır; devam etmeyin.

**Karar:** 1, 2 ve 3 birlikte geçmiyorsa termokupl **bağlanmaz**. Bu durumda cihaz açık çevrim
% güç modunda kullanılır; bu modda termokupl ve MAX6675 hiç takılmayabilir.

---

## 3) K tipi termokupl ve polarite

- K tipi = **kromel (+)** / **alumel (−)**. IEC renkleri: **+ sarı**, **− kırmızı** (bazı Çin
  ürünlerinde + kırmızı olabilir; konnektördeki geniş pin genelde +'dır, yine de ölçerek doğrulayın).
- Sıcaklık **artarken okuma düşüyorsa** teller ters bağlıdır. Hemen düzeltin; PID ters çalışır.
- Yalnızca **K tipi** kullanın. J, T, PT100, NTC vb. MAX6675 ile uyumlu değildir.
- MAX6675 0–1024 °C aralığında okur, 0,25 °C adım verir; 30 W havyanın 100–400 °C bandı için fazlasıyla yeterlidir.

---

## 4) Boncuk uca nasıl tutturulur? Üç yöntem

Hepsinin ortak noktası: **boncuk, ısıtıcı sargısının üzerinde değil, ucun kendisinde** olacak.
Uç ile boncuk arasına giren hava/gevşek temas, ölçümü 20–60 °C aşağı çeker ve PID'i yanıltır.

### Yöntem 1 — Yaylı kelepçe / mini paslanmaz klips (önerilen ilk deneme)

Ucun tabanındaki paslanmaz kılıfın altına boncuğu bastırır. Sökülebilir, uç değişince taşınabilir.

1. Havya soğuk ve fişten çekik.
2. Ucu tutan somunu/kılıfı sökün (model bazlı; bazılarında yaylı klips, bazılarında vidalı bilezik).
3. Boncuğu ucun **taban omzuna** yerleştirin; uç yüzeyine değdiğinden emin olun.
4. Paslanmaz mini kelepçeyi boncuğun arkasından geçirip sıkın. Kelepçe **termokupl tellerine
   baskı yapmasın**; tellerin çıkışı için 1–2 mm boşluk bırakın.
5. İnce bir Kapton bant veya seramik yapıştırıcı damlası ile boncuğu sabitleyin (kelepçe gevşerse
   boncuk kaymasın).
6. Kılıfı/somunu geri takın; boncuk kılıfın altında kalmalı, dışarı taşmamalı.
7. Kabloyu tutamak yönünde, gövdeye temas etmeyecek şekilde yatırın.
8. Direnç ölçün: boncuk gövdesi ile uç arasında **0 Ω** (topraklı jonksiyon) veya izole jonksiyonda
   **> 100 MΩ** olmalı; ara değer varsa gevşek/yarı temas var, düzeltin.

**Artı:** geri dönüşü kolay, ucu bozmaz. **Eksi:** ±10–25 °C sapma, kelepçe zamanla gevşeyebilir.

### Yöntem 2 — Delik + setskur (kalıcı, iyi temas)

Ucun tabanına 1,6 mm delik açıp boncuğu gömme. Ucun çalışma ucundan **en az 8–10 mm geride** delin;
aksi hâlde uç zayıflar ve lehim yüzeyi bozulur.

1. Ucu sökün, temizleyin, mengeneye **hafifçe** bağlayın (bakır yumuşaktır, ezmeyin).
2. Uç tabanına, boncuk çapına uygun **1,6 mm** delik açın; derinlik boncuğu içine alacak kadar
   (yaklaşık 2–2,5 mm). Çapakları havşa ile alın.
3. Deliği basınçlı hava ve alkol ile temizleyin.
4. Boncuğu deliğe yerleştirin; gerekirse arkasından **M2 setskur** ile sıkın (setskur doğrudan
   seramik izolasyona baskı yapmasın; küçük bir seramik pul kullanın).
5. Boncuk oturduktan sonra üzerine bir damla 1200 °C seramik yapıştırıcı sürün.
6. Ucu yerine takın, kabloyu kılıf altından çıkarın.
7. Isıtıp soğuttuktan sonra direnç/izolasyon ölçümünü **tekrarlayın**.

**Artı:** iyi ve kalıcı temas, ±15–30 °C. **Eksi:** delme becerisi ister, uç değişince yeni delik gerekir.

### Yöntem 3 — Seramik yapıştırıcı ile gömme

Ucun omzuna boncuğu yüksek sıcaklık seramiğiyle sabitleme. Delik açmadan iyi temas sağlar.

1. Uç yüzeyini zımpara + alkol ile temizleyin (yağ, oksit kalmasın).
2. Boncuğu uç omzuna yerleştirin; Kapton bant ile geçici olarak sabitleyin.
3. 1200 °C seramik yapıştırıcıyı **ince** bir tabaka hâlinde boncuğun çevresine sürün; jonksiyonu
   tamamen gömmeyin, sadece sabitleyin.
4. Üreticinin talimatına göre kademeli kurutun (oda sıcaklığı → 100 °C → 200 °C; ani ısıtma
   çatlatır).
5. Bandı sökün, kabloyu kılıf altından çıkarın.
6. İlk ısıtmada seramiğin dumanını çekmeyin; havalandırın. Soğuduktan sonra ölçümü tekrarlayın.

**Artı:** deliksiz, uca çok yakın, ±5–15 °C. **Eksi:** sökülemez, kırılgandır; yanlış konumda
yapışırsa uçla birlikte gider.

### Karşılaştırma

| Yöntem | Tipik sapma | Tepki | Sökülebilir | Risk |
|---|---|---|---|---|
| Yaylı kelepçe | 10–25 °C | iyi | evet | kelepçe gevşemesi |
| Delik + setskur | 15–30 °C | iyi | zor | ucu delme hatası |
| Seramik yapıştırma | 5–15 °C | iyi | hayır | kırılgan, kalıcı |
| Uçtan ≥10 mm geride | 30–60 °C | yavaş | — | hedefi şişirir, önerilmez |

---

## 5) Kablo güzergâhı ve ekranlama

- K tipi kabloyu **bükümlü çift** olarak çekin; iki tel ayrı ayrı gitmesin.
- Kablo, **ısıtıcı/sıcak gövdeye** değmesin: 200 °C fiberglas kılıf kullanın; tutamak içinde
  Kapton ile sabitleyin.
- Kablo, **220 V kablosuyla aynı kanaldan** geçmesin; mümkünse karşı taraftan çıkarın.
- Tutamak çıkışında **gerilme boşaltma** yapın (kablo çekilince boncuğa yük binmesin).
- Ekranlı kablo varsa ekranı **yalnızca MAX6675 tarafında GND'ye** bağlayın. Ekranı uca veya PE'ye
  bağlamayın: toprak döngüsü oluşur, okuma zıplar.
- Kabloyu MAX6675'e girmeden önce **klipsli ferritten** 1–2 tur geçirin.

---

## 6) MAX6675 bağlantısı (Uno)

| MAX6675 | Uno | Not |
|---|---|---|
| VCC | **5 V** | HLK-PM01'den gelen 5 V (Uno 5V pini); 3,3 V modül olsa bile besleme 5 V |
| GND | **GND** | Sinyal GND; **PE'ye bağlamayın** |
| SCK | **D13** | SPI clock (onboard LED ile ortak) |
| CS | **D10** | Chip select |
| SO | **D12** | MISO |
| Klemens + | K tipi **+** (sarı) | Mini konnektör geniş pini |
| Klemens − | K tipi **−** (kırmızı) | Ters bağlanırsa sıcaklık düşer |

- Modülün yanına **100 nF** seramik kondansatör (VCC–GND) koyun; SPI hattı uzunsa 100 Ω seri
  direnç ekleyebilirsiniz.
- MAX6675 ile Uno arasındaki teller 20 cm'yi geçmesin.
- MAX6675 **soğuk uç telafisi** yapar; bu, modülün kendi sıcaklığını telafi eder, uç ile boncuk
  arasındaki farkı **telafi etmez**. O fark kalibrasyonla düzeltilir.

---

## 7) Yazılım tarafı

- `yazilim/havya_kontrol.ino` içinde `HAVE_THERMOCOUPLE 1` olmalı.
- Açılışta termokupl okunur; okunamazsa cihaz **açık çevrim** modunda başlar ve kısa basışla PID'e
  geçmez.
- MAX6675'in **açık termokupl biti** (D2) okunur; kopuk/kırık termokupl `HATA TC` verir.
- PID modunda 60 s içinde %50 üzeri güçte 10 °C artış yoksa `HATA TC` verilir (boncuk uçtan ayrıldı
  veya ısıtıcı arızalı).
- Sıcaklık > 420 °C ise `ASIRI SICAK`; çıkış kapanır, 350 °C altına inince temizlenir.

**Ölçüm sapması düzeltmesi (isteğe bağlı):** `termokuplOku()` fonksiyonunda

```cpp
return c;
```

satırını

```cpp
return c + TC_OFFSET_C;   // örn. -25.0f
```

yapın ve dosyanın başına `#define TC_OFFSET_C 0.0f` ekleyin. En basit yol ise hedef sıcaklığı
enkoderle sapma kadar yükseltmektir (aşağıdaki kalibrasyon).

---

## 8) Kalibrasyon — boncuk nerede, hata ne kadar?

1. Havya uç takılı, kapalı kutuda, **termokupl bağlı** şekilde 300 °C hedefe oturtun (PID).
2. Uç sıcaklığını **bağımsız** bir termometre/termokupl ile uçtan ölçün (temas yüzeyi aynı nokta).
3. **Sapma = gerçek uç sıcaklığı − ekrandaki değer.**
   Örnek: ekran 295 °C, gerçek uç 320 °C → sapma **+25 °C**.
4. Hedefi 25 °C yukarı alın (325 °C) veya koda `TC_OFFSET_C 25.0f` yazın.
5. Aynı kontrolü **250, 320 ve 380 °C**'de tekrarlayın. Sapma sabit değilse tek bir offset yerine
   küçük bir düzeltme tablosu kullanın.

Notlar:

- İlk ısıtmada uç ile boncuk arasında 30–40 °C fark normaldir; kararlı hâlde 10–25 °C'ye iner.
- Fan/tezgâh hava akımı, uç geometrisi ve lehim teli beslemesi ölçümü etkiler.
- MAX6675'in kendi doğruluğu ±2 °C mertebesindedir; asıl hata montajdan gelir.

---

## 9) İlk çalıştırma ve test

| Adım | Yapılacak | Beklenen |
|---|---|---|
| 1 | Termokupl takılı değilken aç | Ekran `--` / güç modu; `HATA TC` yok |
| 2 | Termokupl tak, soğukken aç | Oda sıcaklığı ±3 °C |
| 3 | Hedef 150 °C | Yavaş yükseliş, aşırı sıçrama yok |
| 4 | Hedef 320 °C | 2–4 dk içinde oturur; sürekli %100 gitmez |
| 5 | Boncuğu uçtan hafifçe ayır (test) | Okuma düşer / `HATA TC` (60 s) |
| 6 | Termokupl fişini çıkar | `HATA TC`, TRIAC kapalı, LED hızlı yanıp söner |
| 7 | Enkoderle hedefi 50 °C'ye indir | Güç kesilir, sıcaklık düşer |
| 8 | 10 dk kararlı hâl | Ekran ±2–3 °C bantta; sapma kalibre edilmiş |

---

## 10) Sorun giderme

| Belirti | Olası neden | Çözüm |
|---|---|---|
| Okuma hep 0 °C / 1024 °C | CS yanlış, SPI hattı kopuk, modül beslenmiyor | D10–CS, D13–SCK, D12–SO ve 5 V/GND kontrol |
| Isınınca okuma **düşüyor** | K tipi polarite ters | + / − telleri değiştir |
| Okuma zıplıyor, PID titriyor | Toprak döngüsü, ekran PE'de, uzun düz kablo | Ekranı sadece MAX6675 GND'sine al, bükümlü çift + ferrit |
| Oda sıcaklığında bile 60–80 °C | Boncuk ısıtıcı sargısına yakın / kısa devre | Boncuğu uç omzuna taşı, kabloyu ayır |
| Hedefe ulaşmıyor, sürekli %100 | Boncuk uçtan ayrık, sapma büyük, uç aşınmış | Teması düzelt, kalibre et, ucu değiştir |
| `HATA TC` hemen | Termokupl kopuk, konnektör oturmamış | Klemens ve konnektörü sık, süreklilik ölç |
| PID kararsız, salınım | PI çok agresif veya gecikme büyük | Kp/Ki düşür (0,15 / 0,002), hedefi kademeli artır |

---

## 11) Montaj kontrol listesi

- [ ] Uç ↔ L/N: OL; uç ↔ ısıtıcı: ≥ 100 MΩ; uç ↔ PE: 0 Ω.
- [ ] Fiş 3 telli, kutu topraklı, 30 mA RCD + seri lamba ile ilk test.
- [ ] Boncuk uç omzunda, kılıfın altında, gevşek değil.
- [ ] K tipi kablo bükümlü çift, fiberglas kılıf içinde, şebeke kablosundan ayrı.
- [ ] Ekran yalnız MAX6675 GND'sinde; PE'ye köprü yok.
- [ ] MAX6675 VCC = 5 V, GND = sinyal GND; 100 nF dekuplaj.
- [ ] Polarite doğru: ısıtınca okuma **artıyor**.
- [ ] 150 °C ve 320 °C'de sapma ölçüldü, hedef/offset düzeltildi.
- [ ] Termokupl çıkarılınca `HATA TC` ve çıkış kapalı.
- [ ] Ölçüm sonuçları ve kalibrasyon değerleri not edildi (KONU_NOTU.md).

---

## 12) Sınırlar

- Bu bir eğitim/deney projesidir; **CE/UL onayı yoktur**.
- Termokupl montajı havyanın garantisini geçersiz kılar.
- Uç izolasyonu ve PE sürekliliği her uç değişiminde **yeniden ölçülmelidir**.
- 220 V ölümcüldür; kapalı, topraklı kutu ve RCD olmadan enerji vermeyin.
