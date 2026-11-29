# İki Transistörlü LED Flip-Flop (Astable Multivibratör)

Kaynak: kullanıcı SimulIDE 1.1.0-SR2 `.sim1` dosyası, aynen korundu.
Eğitim sayfası: `index.html`.

## Doğrulanan parçalar (üretim)

| Ref | Parça | Not |
|---|---|---|
| Q1, Q2 | BC547B, TO-92 | Düz yüz öne, bacaklar aşağı: **1=C, 2=B, 3=E** |
| D1, D2 | 1N4148 | Katot baza, anot GND — ters B–E kelepçesi |
| C1, C2 | 100 µF **bipolar** | Kutuplu elektrolit kullanılırsa + kollektöre, en az 16 V |
| C3 | 100 nF | Besleme bypass |
| R1, R4 | 330 Ω, 1/4 W | LED seri |
| R2, R3 | 10 kΩ, 1/4 W | Baz besleme |
| LED1 / LED2 | Kırmızı / yeşil 5 mm | 330 Ω ile ~21 / ~16 mA |
| J1 | 2-pin terminal | +9 V / GND |

Kelepçesiz baz ≈ −8,1 V olduğundan BC547B'nin `V(BR)EBO = 5 V` sınırı aşılır.
1N4148 bazı ≈ −0,7 V'da sınırlar. Bu diyotlar **yalnızca üretim/KiCad
şemasındadır**; `simulide/orijinal-devre.sim1` değiştirilmemiştir.
Hesaplar ve dalga biçimleri: `dogrlama/PARCA-VE-GUVENLIK.md`,
`dogrlama/dalga_bicimi.png`, `dogrlama/dalga_bicimi.csv`.

Kelepçeli zamanlama: `τ = 1,0 s`, `t½ = 0,156 s`, `T = 0,312 s`, `f ≈ 3,2 Hz`.
SimulIDE animasyonu kelepçesiz model olduğu için daha yavaştır; bu beklenen
bir farktır.

## Üretim durumu

KiCad 10 projesi, şema ve PCB hazır. ERC = **0 ihlal**, DRC = **0 ihlal**
(şema eşleştirmesi açık), A* yönlendirici **22/22 bağlantı**. Kart 100 × 70 mm,
2 katman, THT; arka yüz GND dolgusu. Min iz 0,25 mm, min aralık 0,20 mm,
min delik 0,30 mm.

| Yol | İçerik |
|---|---|
| `kicad/flipflop_9v.kicad_pro/.sch/.pcb` | KiCad 10 kaynak projesi |
| `kicad/design.py`, `gen_sch.py`, `gen_pcb.py`, `pin_helpers.py` | Tek kaynaklı üretim betikleri |
| `kicad/erc.json`, `kicad/drc.json` | ERC/DRC raporları |
| `kicad/cikti/sema.pdf`, `sema_svg/`, `sema.png` | Şema çıktıları |
| `kicad/cikti/pcb.svg`, `pcb.png` | PCB görünümü |
| `kicad/cikti/3d_ust.png`, `3d_izometrik.png` | 3B render'lar |
| `kicad/cikti/bom.csv` | Malzeme listesi |
| `kicad/cikti/gerber/` | Gerber + Excellon drill + `flipflop_9v_GERBER.zip` + `FAB.txt` |
| `gorseller/uretim/` | Sayfanın kullandığı yerel görsel kopyaları |

**Baskıya hazır paket:** `kicad/cikti/gerber/flipflop_9v_GERBER.zip`
(üstd/alt bakır, mask, ipek, kesim, Excellon `.drl`, drill haritası, Gerber
job ve fabrikasyon notları). Fabrika notları ayrıca
`kicad/cikti/gerber/FAB.txt` içinde.

## Güvenlik

Yalnızca **9 V DC**; 230 V/şebeke bağlantısı yoktur. Bu paket tasarım
doğrulamasıdır; **fiziksel güvenlik onayı yerine geçmez**. Bacak sırası,
kapasitör tipi ve LED akımları prototipte ölçülmeli; onaydan sonra üretim/satış
yapılmalıdır.

## Yeniden üretim

```powershell
cd Projeler\iki-transistorlu-led-flipflop
& 'C:\Program Files\KiCad\10.0\bin\python.exe' kicad\gen_sch.py
& 'C:\Program Files\KiCad\10.0\bin\python.exe' kicad\gen_pcb.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch erc kicad\flipflop_9v.kicad_sch -o kicad\erc.json --format json --severity-all
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb drc kicad\flipflop_9v.kicad_pcb -o kicad\drc.json --format json --severity-all --schematic-parity --refill-zones --save-board
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export pdf kicad\flipflop_9v.kicad_sch -o kicad\cikti\sema.pdf
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' sch export svg kicad\flipflop_9v.kicad_sch -o kicad\cikti\sema_svg
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export svg kicad\flipflop_9v.kicad_pcb -o kicad\cikti\pcb.svg --layers F.Cu,B.Cu,F.SilkS,Edge.Cuts
python kicad\cikti\svg2png.py
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb render kicad\flipflop_9v.kicad_pcb -o kicad\cikti\3d_ust.png --width 1600 --height 1000 --side top --quality high --background opaque
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb render kicad\flipflop_9v.kicad_pcb -o kicad\cikti\3d_izometrik.png --width 1600 --height 1000 --rotate -35,0,35 --quality high --background opaque --perspective --floor
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export gerbers kicad\flipflop_9v.kicad_pcb -o kicad\cikti\gerber --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts,F.Fab,B.Fab --check-zones
& 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe' pcb export drill kicad\flipflop_9v.kicad_pcb -o kicad\cikti\gerber --format excellon --excellon-units mm --generate-map --generate-report --report-path kicad\cikti\gerber\drill_report.txt
python kicad\cikti\uretim.py
python gorseller\hazirla.py
```
