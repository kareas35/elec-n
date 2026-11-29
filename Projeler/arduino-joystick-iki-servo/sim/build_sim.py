"""sketch.ino dosyasını doğrular ve birebir metnini çevrimdışı HTML içine gömer.

HTML tamamen kendi kendinedir (CDN / ağ yok). JavaScript, gömülü sketch
metninden pinleri, map aralığını ve delay süresini okuyarak aynı davranışı
canlı olarak canlandırır. Ayrıca build/_check.js içine gömülü metnin bir
kopyası yazılır; statik doğrulama için kullanılabilir.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SKETCH_PATH = os.path.join(HERE, "sketch.ino")
OUT_HTML = os.path.join(HERE, "simulasyon.html")
CHECK_JS = os.path.join(HERE, "build", "_check.js")

YER_TUTUCU = "/*__SKETCH__*/"

ZORUNLU = (
    "#include <Servo.h>",
    "Servo servo1;",
    "Servo servo2;",
    "xPin = A0",
    "yPin = A1",
    "Serial.begin(9600)",
    "servo1.attach(3)",
    "servo2.attach(5)",
    "analogRead(xPin)",
    "analogRead(yPin)",
    "map(xValue, 0, 1023, 0, 180)",
    "map(yValue, 0, 1023, 0, 180)",
    "servo1.write(mappedX)",
    "servo2.write(mappedY)",
    "Serial.println(mappedY)",
    "delay(30)",
)

HTML = r"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Analog Joystick + İki Servo - Çevrimdışı Simülasyon</title>
<style>
:root{--bg:#0d1117;--card:#161b22;--line:#30363d;--txt:#e6edf3;--mut:#8b949e;
      --red:#f85149;--green:#3fb950;--blue:#58a6ff;--yellow:#d29922}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);font:14px/1.5 Segoe UI,Arial,sans-serif}
header{padding:18px 24px;border-bottom:1px solid var(--line);background:#11161d}
h1{margin:0;font-size:19px}
h1 small{font-weight:400;color:var(--mut);font-size:13px}
.wrap{display:grid;grid-template-columns:320px 1fr 360px;gap:16px;padding:16px;max-width:1600px;margin:auto}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;margin-bottom:14px}
.card h2{margin:0 0 10px;font-size:14px;color:var(--blue)}
.badge{border:1px solid var(--line);border-radius:6px;padding:3px 8px;font:12px Consolas,monospace;color:var(--mut)}
.pad{position:relative;width:190px;height:190px;margin:0 auto;background:radial-gradient(circle at center,#1b2430,#0d1117);border:1px solid var(--line);border-radius:14px}
.cross{position:absolute;background:#21262d}
.cross.h{left:8px;right:8px;top:50%;height:2px}
.cross.v{top:8px;bottom:8px;left:50%;width:2px}
.knob{position:absolute;width:34px;height:34px;border-radius:50%;background:var(--blue);
      box-shadow:0 0 16px rgba(88,166,255,.55);left:95px;top:95px;transform:translate(-50%,-50%);transition:.12s}
.ctrl{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:12px}
button{background:#21262d;color:var(--txt);border:1px solid var(--line);border-radius:6px;padding:7px 6px;cursor:pointer;font-size:12px}
button:hover{border-color:var(--blue)}
button.primary{background:#1f6feb;border-color:#1f6feb;font-weight:600}
.pinrow{display:flex;gap:5px;margin-top:12px;flex-wrap:wrap}
.pin{flex:1;min-width:72px;text-align:center;border:1px solid var(--line);border-radius:6px;padding:6px 2px;font:11px Consolas,monospace;background:#0d1117;color:var(--mut)}
.pin b{display:block;color:var(--txt);font-size:12px}
.vals{display:flex;justify-content:space-between;margin-top:10px;font:12px Consolas,monospace;color:var(--mut)}
.vals b{color:var(--green)}
.servo h2{display:flex;align-items:center;justify-content:space-between}
.gauge{position:relative;height:96px}
.arc{width:100%;height:96px;display:block}
.arc-bg{fill:none;stroke:#30363d;stroke-width:9;stroke-linecap:round}
.arc-fg{fill:none;stroke-width:9;stroke-linecap:round;transition:stroke-dasharray .12s linear}
.blue{stroke:var(--blue)} .green{stroke:var(--green)}
.angle{position:absolute;left:0;right:0;top:42px;text-align:center;font:26px Consolas,monospace}
.angle span{color:var(--mut);font-size:15px}
.bar{height:8px;background:#0d1117;border:1px solid var(--line);border-radius:5px;overflow:hidden;margin-top:2px}
.bar i{display:block;height:100%;width:50%;background:var(--blue);transition:width .12s linear}
.bar i.g{background:var(--green)}
.not{color:var(--mut);font-size:12px;margin:0}
.not b{color:var(--yellow)}
#mon{width:100%;height:260px;resize:vertical;background:#070a0e;border:1px solid var(--line);border-radius:7px;color:var(--txt);padding:9px;font:12px/1.45 Consolas,monospace}
#kod{max-height:340px;overflow:auto;background:#070a0e;border:1px solid var(--line);border-radius:7px;padding:10px;margin:0;color:#79c0ff;font:12px/1.5 Consolas,monospace;white-space:pre-wrap;word-break:break-word}
footer{max-width:1600px;margin:auto;padding:0 16px 24px;color:var(--mut);font-size:12px}
code{color:#79c0ff}
@media(max-width:1200px){.wrap{grid-template-columns:1fr}}
</style>
</head>
<body>
<header><h1>Analog Joystick + İki Servo <small>· Arduino Uno · çevrimdışı simülasyon · sketch.ino gömülü</small></h1></header>
<div class="wrap">
  <div>
    <div class="card">
      <h2>JOYSTICK (ANALOG GİRİŞ)</h2>
      <div class="pad">
        <div class="cross h"></div><div class="cross v"></div>
        <div class="knob" id="knob"></div>
      </div>
      <div class="ctrl">
        <span></span><button id="yukari">↑ Y=1023</button><span></span>
        <button id="sola">← X=1023</button><button id="merkez" class="primary">Merkez 512/512</button><button id="saga">→ X=0</button>
        <span></span><button id="asagi">↓ Y=0</button><span></span>
      </div>
      <div class="pinrow">
        <div class="pin"><b>A0</b>HORZ (X) · xPin</div>
        <div class="pin"><b>A1</b>VERT (Y) · yPin</div>
        <div class="pin"><b>SEL</b>bağlı değil</div>
      </div>
      <div class="vals"><span>A0 = <b id="xval">512</b></span><span>A1 = <b id="yval">512</b></span></div>
    </div>
    <div class="card">
      <h2>WOKWI KULLANIMI</h2>
      <p class="not">Bu sayfa <b>çevrimdışı</b> çalışır; ağ/CDN kullanmaz. Donanım simülasyonu için
      <code>sim/sketch.ino</code> ve <code>sim/diagram.json</code> dosyalarını <b>wokwi.com</b>
      adresine yapıştırın (bu sayfa hiçbir şey indirmez). <code>wokwi.toml</code>
      yalnızca yerel derleme dosyaları varsa gerekir.</p>
      <p class="not" style="margin-top:8px">Bu projede kullanıcı pin haritası korunur:
      <b>HORZ (X) → A0 (sketch xPin)</b>, <b>VERT (Y) → A1 (sketch yPin)</b>; SEL bağlı değil. Wokwi servo sinyal pini <b>PWM</b>
      olarak adlandırılır (D3 / D5). Simülasyonda servolar Arduino 5V'ten, gerçek PCB'de
      <b>J5'ten ayrı 5V</b> ile beslenir; GND ortaktır.</p>
    </div>
  </div>
  <div>
    <div class="card servo">
      <h2>SERVO 1 <span class="badge" id="s1pin">D3</span></h2>
      <div class="gauge">
        <svg class="arc" viewBox="0 0 100 62" aria-hidden="true">
          <path class="arc-bg" d="M 10 52 A 40 40 0 0 1 90 52" pathLength="180"></path>
          <path class="arc-fg blue" id="s1arc" d="M 10 52 A 40 40 0 0 1 90 52" pathLength="180" stroke-dasharray="0 180"></path>
        </svg>
        <div class="angle"><b id="s1val">90</b><span>°</span></div>
      </div>
      <div class="bar"><i id="s1bar"></i></div>
    </div>
    <div class="card servo">
      <h2>SERVO 2 <span class="badge" id="s2pin">D5</span></h2>
      <div class="gauge">
        <svg class="arc" viewBox="0 0 100 62" aria-hidden="true">
          <path class="arc-bg" d="M 10 52 A 40 40 0 0 1 90 52" pathLength="180"></path>
          <path class="arc-fg green" id="s2arc" d="M 10 52 A 40 40 0 0 1 90 52" pathLength="180" stroke-dasharray="0 180"></path>
        </svg>
        <div class="angle"><b id="s2val">90</b><span>°</span></div>
      </div>
      <div class="bar"><i id="s2bar" class="g"></i></div>
    </div>
    <div class="card">
      <h2>SKETCH'TEN OKUNAN AYARLAR</h2>
      <div class="badge" id="cfg"></div>
      <p class="not" style="margin-top:9px">Orta konum 512 → 90°. Oklar analog değeri 0 veya 1023'e taşır;
      her tick <code>map(v, 0, 1023, 0, 180)</code> ile açıyı hesaplar.</p>
    </div>
  </div>
  <div>
    <div class="card">
      <h2>SERİ MONİTÖR (9600 baud)</h2>
      <textarea id="mon" readonly spellcheck="false"></textarea>
      <div style="margin-top:8px"><button id="temizle">Monitörü temizle</button></div>
    </div>
    <div class="card">
      <h2>GÖMÜLÜ SKETCH.INO</h2>
      <pre id="kod"></pre>
    </div>
  </div>
</div>
<footer>Simülasyon, <code>sketch.ino</code> metnini değiştirmeden gömer ve pinleri/map aralığını/gecikmeyi bu metinden okur. Gerçek donanım için <code>sim/diagram.json</code> dosyasını Wokwi'de açın.</footer>

<script>
const SKETCH = /*__SKETCH__*/;

// sketch.ino metninden parametreleri oku (kopya sabit değil, gerçek kaynak).
function sayi(re, varsayilan){ const m = SKETCH.match(re); return m ? parseInt(m[1], 10) : varsayilan; }
function isim(re, varsayilan){ const m = SKETCH.match(re); return m ? m[1] : varsayilan; }
const cfg = {
  baud:   sayi(/Serial\.begin\(\s*(\d+)/, 9600),
  s1Pin:  sayi(/servo1\.attach\(\s*(\d+)/, 3),
  s2Pin:  sayi(/servo2\.attach\(\s*(\d+)/, 5),
  xPin:   isim(/xPin\s*=\s*A(\d+)/, "0"),
  yPin:   isim(/yPin\s*=\s*A(\d+)/, "1"),
  inMin:  sayi(/map\([^,]+,\s*(-?\d+)/, 0),
  inMax:  sayi(/map\([^,]+,\s*-?\d+\s*,\s*(\d+)/, 1023),
  outMin: sayi(/map\([^,]+,\s*-?\d+\s*,\s*\d+\s*,\s*(-?\d+)/, 0),
  outMax: sayi(/map\([^,]+,\s*-?\d+\s*,\s*\d+\s*,\s*-?\d+\s*,\s*(\d+)/, 180),
  delayMs: sayi(/delay\(\s*(\d+)/, 30)
};
function mapVal(v){
  return Math.floor((v - cfg.inMin) * (cfg.outMax - cfg.outMin) / (cfg.inMax - cfg.inMin) + cfg.outMin);
}

const $ = (id) => document.getElementById(id);
const mon = $("mon");
let x = 512, y = 512;

$("kod").textContent = SKETCH;
$("s1pin").textContent = "D" + cfg.s1Pin;
$("s2pin").textContent = "D" + cfg.s2Pin;
$("cfg").textContent = "A" + cfg.xPin + "/A" + cfg.yPin + " · S1:D" + cfg.s1Pin +
  " · S2:D" + cfg.s2Pin + " · map " + cfg.inMin + ".." + cfg.inMax + " → " +
  cfg.outMin + ".." + cfg.outMax + " · delay " + cfg.delayMs + " ms";
mon.value = "Sketch yüklendi (" + SKETCH.length + " karakter, " + cfg.baud + " baud)\n--- SERİ MONİTÖR ---\n";

function goster(){
  const a1 = mapVal(x), a2 = mapVal(y);
  $("xval").textContent = x;
  $("yval").textContent = y;
  $("s1val").textContent = a1;
  $("s2val").textContent = a2;
  $("s1arc").setAttribute("stroke-dasharray", a1 + " 180");
  $("s2arc").setAttribute("stroke-dasharray", a2 + " 180");
  $("s1bar").style.width = (a1 / cfg.outMax * 100) + "%";
  $("s2bar").style.width = (a2 / cfg.outMax * 100) + "%";
  $("knob").style.left = (95 - (x - 512) / 1023 * 150) + "px";
  $("knob").style.top  = (95 - (y - 512) / 1023 * 150) + "px";
}
function tick(){
  const satir = "X=" + x + " Y=" + y + " S1=" + mapVal(x) + " S2=" + mapVal(y);
  mon.value += satir + "\n";
  if (mon.value.length > 40000) mon.value = mon.value.slice(-20000);
  mon.scrollTop = mon.scrollHeight;
  goster();
}
function ayarla(nx, ny){ x = nx; y = ny; tick(); }

$("yukari").onclick = () => ayarla(x, 1023);
$("asagi").onclick  = () => ayarla(x, 0);
$("sola").onclick   = () => ayarla(1023, y);
$("saga").onclick   = () => ayarla(0, y);
$("merkez").onclick = () => ayarla(512, 512);
$("temizle").onclick = () => { mon.value = ""; };

goster();
setInterval(tick, cfg.delayMs);
</script>
</body>
</html>
"""


def main():
    with open(SKETCH_PATH, encoding="utf-8") as f:
        sketch = f.read()

    eksik = [parca for parca in ZORUNLU if parca not in sketch]
    if eksik:
        raise SystemExit("DOĞRULAMA BAŞARISIZ - eksik içerik: " + ", ".join(eksik))
    if YER_TUTUCU not in HTML:
        raise SystemExit("DOĞRULAMA BAŞARISIZ - HTML yer tutucusu bulunamadı")

    # JSON.stringify eşdeğeri: metin güvenli bir JS string literal'i olarak gömülür.
    gomulu = json.dumps(sketch, ensure_ascii=False)
    html = HTML.replace(YER_TUTUCU, gomulu)
    with open(OUT_HTML, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)

    os.makedirs(os.path.dirname(CHECK_JS), exist_ok=True)
    check = (
        "// build_sim.py tarafından üretildi: gömülü sketch'in kopyası.\n"
        "const SKETCH = " + gomulu + ";\n"
        "const ZORUNLU = " + json.dumps(list(ZORUNLU), ensure_ascii=False) + ";\n"
        "function dogrula(){ return ZORUNLU.filter((s) => !SKETCH.includes(s)); }\n"
        "if (typeof module !== 'undefined' && module.exports) module.exports = { SKETCH, dogrula };\n"
    )
    with open(CHECK_JS, "w", encoding="utf-8", newline="\n") as f:
        f.write(check)

    print("DOĞRULAMA: {} zorunlu ifadenin tamamı sketch.ino içinde bulundu.".format(len(ZORUNLU)))
    print("yazıldı:", OUT_HTML, "({} karakter)".format(len(html)))
    print("yazıldı:", CHECK_JS, "({} karakter)".format(len(check)))


if __name__ == "__main__":
    main()
