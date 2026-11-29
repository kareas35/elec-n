"""Chrome headless ile simülasyonun farklı zamanlardaki LCD durumunu okur."""
import re
import subprocess

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
URL = "file:///C:/SalonAsistan/yatirim_takip/devre_esp32_role_servo_lcd/sim/simulasyon.html#auto"

for t in (300, 1300, 2500, 3400):
    out = subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", f"--virtual-time-budget={t}",
         "--dump-dom", URL], capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    ).stdout
    l1 = re.findall(r'id="l1">(.*?)</div>', out)
    l2 = re.findall(r'id="l2">(.*?)</div>', out)
    print(t, "ms |", l1[:1], "|", l2[:1])
