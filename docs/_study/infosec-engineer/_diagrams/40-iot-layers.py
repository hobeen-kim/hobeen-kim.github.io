"""CH40 3절 농장 현장의 장치에서 서버까지 자료가 가는 길과 쓰는 프로토콜 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 46
DEVICES = [("온습도 센서", 31.4), ("밭 끝의 토양 센서", 18.6), ("카메라", 5.8)]
LINKS = ["Zigbee", "LoRaWAN", "무선랜"]


def draw(d):
    P = d.P
    for x, w, name in ((1, 23, "디바이스"), (37, 18, "네트워크"), (67, 32, "플랫폼과 서비스")):
        d.box(x, 2.4, w, 38.6, P["chip"])
        d.text(x + w / 2, 43.4, name, size=SIZE, color=P["dim"])
    for (name, y), link in zip(DEVICES, LINKS):
        d.box(2.6, y, 19.8, 7.2, P["gray"])
        d.text(12.5, y + 3.6, name, size=SIZE)
        d.arrow(22.8, y + 3.6, 38.4, 22.2 + (y - 18.6) * 0.32, color=P["dim"])
        d.text(30.2, y + 3.6 + {31.4: 1.6, 18.6: 1.9, 5.8: -0.2}[y] - (0 if y > 10 else 1.4), link,
               size=SIZE - 1, color=P["text"])
    d.box(38.8, 14.6, 14.4, 15.2, P["blue"])
    d.text(46, 22.2, "게이트웨이", size=SIZE)

    d.box(69, 14.6, 12.4, 15.2, P["blue"], ec=P["accent"], lw=2.4)
    d.text(75.2, 22.2, "MQTT\n브로커", size=SIZE)
    d.arrow(53.6, 22.2, 68.6, 22.2)
    d.text(61.1, 24.4, "발행", size=SIZE, color=P["accent"])
    d.text(61.1, 19.8, "8883 (TLS)", size=SIZE - 1.5, color=P["dim"])
    d.box(86, 29.6, 11.6, 8.4, P["green"])
    d.text(91.8, 33.8, "기록 서버", size=SIZE)
    d.box(86, 6.2, 11.6, 8.4, P["gray"])
    d.text(91.8, 10.4, "소라의\n화면", size=SIZE)
    d.arrow(80.4, 30.2, 85.6, 33.2)
    d.arrow(80.4, 14.2, 85.6, 11.0)
    d.text(90.6, 22.2, "구독", size=SIZE, color=P["accent"])


diagram("40-iot-layers", draw, w=11.5, h=YMAX * 0.115, ymax=YMAX)
