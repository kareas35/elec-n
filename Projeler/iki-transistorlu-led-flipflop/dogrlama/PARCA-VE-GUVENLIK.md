# Flip-flop — parça seçimi ve 9 V güvenlik doğrulaması

Kaynak: `simulide/orijinal-devre.sim1` (değiştirilmedi). Bu dosya fiziksel
prototip öncesi hesapları ve alınan kararları kaydeder. Ölçüm değildir;
gerçek devre kurulup osiloskopla doğrulanmalıdır.

## Seçilen parçalar

| Ref | Parça | Kılıf / not |
|---|---|---|
| Q1, Q2 | **BC547B** NPN | TO-92, düz yüz öne, bacaklar aşağı: **1=C, 2=B, 3=E** |
| D1, D2 | **1N4148** | DO-35, katot baza, anot GND (ters B–E kelepçesi) |
| C1, C2 | **100 µF bipolar** | Kollektör tarafı "+" değil; bipolar önerilir |
| C3 | 100 nF | Besleme bypass |
| R1, R4 | 330 Ω, 1/4 W | LED seri |
| R2, R3 | 10 kΩ, 1/4 W | Baz besleme |
| LED1 / LED2 | Kırmızı / Yeşil 5 mm | SimulIDE eşikleri: 1,8 V / 3,5 V |
| J1 | 2-pin terminal | +9 V / GND |

## Ters B–E gerilimi (kritik kontrol)

Q1 açıldığında kollektörü 9 V → ~0,2 V'a düşer. Çapraz kapasitör bu
**−8,8 V**'luk adımı Q2'nin bazına taşır:

- Kelepçesiz baz ≈ 0,7 − 8,8 = **−8,1 V**
- BC547B `V(BR)EBO` = **5 V** → bu sınır aşılır. 2N3904 (6 V) de aşılır.
- 1N4148 (anot GND, katot baz) bazı **≈ −0,7 V**'ta sınırlar → 5 V sınırının altında.

Bu yüzden KiCad şemasına iki kelepçe diyotu eklendi. Orijinal SimulIDE
dosyasında diyot yoktur ve korunmuştur; eğitim animasyonu kavramsaldır.

## Kapasitör gerilimi ve polarite

Kelepçe ile kapasitör gerilimi yaklaşık **+0,9 V → −0,5 V** arasında salınır
(hesap: `dogrlama/dalga_bicimi.csv`). Küçük bir ters gerilim kaçınılmazdır;
bu nedenle **bipolar 100 µF** seçildi. Polarize elektrolit kullanılırsa "+" uç
kollektöre, "−" uç baza gelir ve en az **16 V** gerilim sınıfı olmalıdır.

## Akım ve güç

| Büyüklük | Hesap | Sonuç |
|---|---|---|
| Kırmızı LED akımı | (9 − 1,8 − 0,2)/330 | **21,2 mA** |
| Yeşil LED akımı | (9 − 3,5 − 0,2)/330 | **16,1 mA** |
| 330 Ω güç (en kötü) | 21,2 mA² × 330 | **0,149 W** → 1/4 W yeterli |
| Baz akımı | (9 − 0,7)/10 k | **0,83 mA** |
| Zorlanmış β (kırmızı) | 21,2 / 0,83 | **≈ 26** → doyum için yeterli |
| Ortalama tüketim | ~18,6 mA + baz | **≈ 20 mA** |

LED'ler SimulIDE `MaxCurrent=30 mA` sınırının altındadır.

## Zamanlama

`τ = R × C = 10 kΩ × 100 µF = 1,0 s`

- **Kelepçeli (üretim şeması):** `t½ = τ·ln(9,7/8,3) = 0,156 s`,
  tam periyot **0,312 s**, frekans **≈ 3,2 Hz**.
- **Kelepçesiz (SimulIDE modeli):** `t½ ≈ 0,723 s`, tam periyot **≈ 1,45 s**.

Diyotlar güvenlik için eklendiğinden LED yanıp sönme hızı SimulIDE
animasyonundan daha hızlıdır. Bu beklenen bir farktır; belgesel olarak
belirtildi.

Dalga biçimleri: `dogrlama/dalga_bicimi.png`, ham veri:
`dogrlama/dalga_bicimi.csv` (model `dalga_bicimi.py` ile üretildi).

## Üretim / güvenlik sınırı

- Yalnızca **9 V DC**; 230 V veya şebeke bağlantısı yoktur.
- Bacak sırası ve kapasitör tipi fiziksel prototipte ölçülmelidir.
- Bu dosya tasarım doğrulamasıdır; **fiziksel güvenlik onayı yerine geçmez**.
  Satış/üretim onayı prototip ölçümleri tamamlandıktan sonra verilir.
