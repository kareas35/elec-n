# PIC16F84A Seri Port Programlayıcı (KiCad 10)

2010 tarihli arşiv yayınındaki PIC16F84 programlama devresinin, görünen
parça değerleri ve tipik JDM benzeri bağlantı şeması esas alınarak yeniden
çizilmiş üretim varyantıdır. Orijinal yayın ve görsel değiştirilmemiştir.

## Dosyalar

| Dosya | Açıklama |
|---|---|
| `design.py` | Tek kaynak: bileşenler, ayak izleri, netler, şema notları |
| `gen_sch.py` | `design.py`'den KiCad şeması üretir |
| `gen_pcb.py` | PCB'yi, yerleşimi, GND dolgusunu ve izleri üretir |
| `pin_helpers.py`, `wires.py` | Sembol pin okuma / tel yardımcıları |
| `pic16f84_programlayici.kicad_sch` | KiCad 10 şeması |
| `pic16f84_programlayici.kicad_pcb` | KiCad 10 PCB'si (100 × 70 mm, 2 katman) |
| `export_assets.ps1` | Şema, bakır, 3B render ve dönen kart karelerini üretir |
| `make_webp.py` | Render PNG'lerini web için WebP'ye çevirir |

## Üretim

```powershell
& 'C:\Program Files\KiCad\10.0\bin\python.exe' gen_sch.py
& 'C:\Program Files\KiCad\10.0\bin\python.exe' gen_pcb.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch erc --severity-all `
    --output erc.rpt pic16f84_programlayici.kicad_sch
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb drc --severity-all `
    --output drc.rpt pic16f84_programlayici.kicad_pcb
powershell -ExecutionPolicy Bypass -File export_assets.ps1
```

Doğrulama sonucu: **ERC 0 hata / 0 uyarı**, **DRC 0 ihlal / 0 bağlanmamış**.

## Bağlantı özeti

- DB9 dişi: 5 = GND, 4 = DTR (VPP pompası), 3 = TXD (Q1 üzerinden PGD),
  2 = RXD (PGD'yi doğrudan okur), 7 = RTS (R3 üzerinden PGC),
  9 = +5 V (özel kablo / harici 5 V).
- U1 PIC16F84A: 4 = VPP/MCLR, 5 = VSS, 14 = VDD, 12 = PGC/RB6,
  13 = PGD/RB7.
- VPP = VDD + 8,2 V ≈ 13,2 V (DTR pompası + 8,2 V zener).
- Q1 BC547B, TXD'yi TTL seviyesine çevirir; R2 PGD'yi +5 V'a çeker.
- D1 PGC'yi +5 V'a kelepçeler; D2/D3 pompa diyotlarıdır; D4 8,2 V zenerdir.
- C1 100 nF pompa kondansatörü, C2 10 µF VPP deposu, C3 100 nF VDD dekuplajı.

## Uyarı

Gerçek RS-232 portu ±12 V seviyeleri kullanır. Bu tarihsel devreyi doğrudan
anakart COM portuna bağlamak risklidir. USB-TTL dönüştürücü veya 5 V çıkışı
olan güvenli bir arayüz kullanın. Yalnızca PIC16F84A'nın ICSP bacaklarına
(VPP, VDD, VSS, PGC, PGD) bağlantı yapın; diğer bacakları boş bırakın.
