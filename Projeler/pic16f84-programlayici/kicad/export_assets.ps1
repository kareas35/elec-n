# PIC16F84A programlayici - KiCad cikislarini uretir (yerel arac).
# Kullanim: powershell -ExecutionPolicy Bypass -File export_assets.ps1
$ErrorActionPreference = 'Stop'

$kicad = 'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$assets = Join-Path $here '..\..\..\blogger-arsiv\assets\pic16f84-programlayici'
$assets = (Resolve-Path (New-Item -ItemType Directory -Force -Path $assets)).Path
$sch = Join-Path $here 'pic16f84_programlayici.kicad_sch'
$pcb = Join-Path $here 'pic16f84_programlayici.kicad_pcb'

foreach ($d in @('sema', 'render', 'turntable', 'bakir', 'sim')) {
    New-Item -ItemType Directory -Force -Path (Join-Path $assets $d) | Out-Null
}

Write-Host 'Sema SVG/PDF...'
& $kicad sch export svg -o (Join-Path $assets 'sema') $sch | Out-Null
& $kicad sch export pdf -o (Join-Path $assets 'sema\pic16f84_programlayici.pdf') $sch | Out-Null

Write-Host 'Bakir katmanlari...'
& $kicad pcb export svg --mode-single --page-size-mode 2 -l 'F.Cu,F.Silkscreen,Edge.Cuts' `
    -o (Join-Path $assets 'bakir\on-bakir.svg') $pcb | Out-Null
& $kicad pcb export svg --mode-single --page-size-mode 2 -l 'B.Cu,Edge.Cuts' `
    -o (Join-Path $assets 'bakir\arka-bakir.svg') $pcb | Out-Null
& $kicad pcb export svg --mode-single --page-size-mode 2 -l 'F.Cu,B.Cu,F.Silkscreen,Edge.Cuts' `
    -o (Join-Path $assets 'bakir\cift-katman.svg') $pcb | Out-Null

Write-Host '3B gorunumler...'
$views = @(
    @{ name = '3b-ust';         side = 'top';    rot = $null },
    @{ name = '3b-izometrik';   side = $null;    rot = '-55,0,35' },
    @{ name = '3b-izometrik-2'; side = $null;    rot = '-55,0,215' },
    @{ name = '3b-alcak-aci';   side = $null;    rot = '-72,0,140' },
    @{ name = '3b-arka';        side = 'bottom'; rot = $null },
    @{ name = '3b-yan';         side = 'right';  rot = $null }
)
foreach ($v in $views) {
    Write-Host ('  ' + $v.name)
    $viewArgs = @()
    if ($v.side) { $viewArgs += @('--side', $v.side) }
    if ($v.rot)  { $viewArgs += @('--rotate', $v.rot) }
    $out = Join-Path $assets ('render\' + $v.name + '.png')
    & $kicad pcb render -o $out --width 1400 --height 1000 --quality high `
        --background opaque --zoom 0.96 $viewArgs $pcb | Out-Null
}

Write-Host 'Donen kart kareleri...'
for ($i = 0; $i -lt 24; $i++) {
    $angle = $i * 15
    $out = Join-Path $assets ('turntable\frame{0:d2}.png' -f $i)
    & $kicad pcb render -o $out --width 800 --height 620 --quality basic --background opaque `
        --rotate "-28,0,$angle" --perspective --zoom 0.70 $pcb | Out-Null
    Write-Host ("  kare {0}/23" -f $i)
}

Write-Host 'WebP cevirimi...'
$kpython = 'C:\Program Files\KiCad\10.0\bin\python.exe'
& $kpython (Join-Path $here 'make_webp.py') $assets

Write-Host 'Bitti:' $assets
