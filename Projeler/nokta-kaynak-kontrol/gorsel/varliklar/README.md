# Nokta kaynak KONTROL kartı

Elektronik Akademi yolu: `Projeler/nokta-kaynak-kontrol/`

Bu kart, [nokta kaynak makinesi](../../blogger-arsiv/Arsiv/yayinlar/409.html) yazısındaki
kondansatörlü darbe devresinin **kontrol kısmını** taşır. Yüksek akım yolu (kondansatör
bankası, MOSFET'ler, elektrotlar) bu kartta değildir.

## Ne yapar

- **7812** regülatör 24 V girişi 12 V'a indirir.
- **NE555** monostable devresi, buton basışında yaklaşık **24 ms** bir darbe üretir.
- Darbe, **100 Ω** kapı direnci üzerinden dış MOSFET'lere (JG) gider.
- Kart üzerinde **LED** güç durumunu gösterir.

## Dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `GERBER.zip` | JLCPCB'ye yüklenecek baskı devre dosyaları (bakır, maske, kenar, delik) |
| `FAB.txt` | Baskı için kart özellikleri ve dosya listesi |
| `bom.csv` | Malzeme listesi (Refs, değer, paket, adet) |
| `malzeme_yuzu.png` / `.svg` | Malzeme yüzünün (üstten) görünümü |

## Bağlantılar

| Konnektör | Pin | Bağlantı |
|---|---|---|
| J1 (VIN) | 1 / 2 | +24 V / GND |
| JB (buton) | 1 / 2 | TRIG / GND (buton NO) |
| JG (kapı) | 1 / 2 | GATE / GND (MOSFET kapısı) |

## Malzeme

Ayrıntılı liste `bom.csv` dosyasındadır. Özet: NE555, 7812, 2 elektrolitik (100 µF/35 V ve 2,2 µF/35 V),
2 seramik (100 nF, 10 nF), 4 direnç (10 kΩ × 2, 100 Ω, 1 kΩ), LED, 3 bağlantı konnektörü.

## Uyarılar

- Eğitim amaçlı prototip. Lityum hücre veya kondansatör bankasıyla çalışırken yangın ve kısa devre riski vardır.
- Baskı dosyaları yalnızca tasarım scripti ile doğrulandı. Siparişten önce JLCPCB'nin Gerber görüntüleyicisinde kontrol edin.
- Kart üzerinde sigorta yok; 24 V girişinde harici sigorta kullanın.
