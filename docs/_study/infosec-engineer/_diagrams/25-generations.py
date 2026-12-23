"""CH25 2절 감염된 파일 둘을 나란히 놓고, 바이러스마다 무엇이 그대로이고 무엇이 바뀌는지 견준 그림 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 48
H, STEP = 7.4, 10.8
LEFT = [15.5, 46.0]
# (이름, 첫 파일의 조각, 둘째 파일의 조각, 백신이 붙잡는 곳). 조각은 (글자, 폭, 색, 붙잡는 곳인가)
ROWS = [
    ("원시형", [("본체", 17.4, "brown", True)], [("본체", 17.4, "brown", True)], "본체가 늘 같다"),
    ("암호화형", [("푸는\n코드", 7.4, "brown", True), ("잠긴 본체\n가", 9.6, "chip", False)],
     [("푸는\n코드", 7.4, "brown", True), ("잠긴 본체\n나", 9.6, "chip", False)], "푸는 코드가 늘 같다"),
    ("다형성", [("푸는\n코드 가", 7.4, "chip", False), ("잠긴 본체\n가", 9.6, "chip", False)],
     [("푸는\n코드 나", 7.4, "chip", False), ("잠긴 본체\n나", 9.6, "chip", False)], "돌려서 푼 본체가 같다"),
    ("변형", [("본체 가", 17.4, "chip", False)], [("본체 나", 17.4, "chip", False)], "하는 행동이 같다"),
]


def draw(d):
    P = d.P
    d.text(LEFT[0] + 13.5, YMAX - 2.6, "감염된 파일 하나", size=SIZE, color=P["dim"])
    d.text(LEFT[1] + 13.5, YMAX - 2.6, "감염된 파일 또 하나", size=SIZE, color=P["dim"])
    d.text(87, YMAX - 2.6, "백신이 붙잡는 곳", size=SIZE, color=P["dim"])
    for i, (name, first, second, catch) in enumerate(ROWS):
        y = YMAX - 5.4 - H - i * STEP
        d.text(7.5, y + H / 2, name, size=SIZE + 1, weight="bold")
        for x0, parts in zip(LEFT, (first, second)):
            d.box(x0, y, 9.2, H, P["gray"])
            d.text(x0 + 4.6, y + H / 2, "원래\n프로그램", size=SIZE - 0.5)
            x = x0 + 9.6
            for label, w, color, hot in parts:
                d.box(x, y, w, H, P[color], ec=P["accent"] if hot else None, lw=2.6 if hot else 1.4)
                d.text(x + w / 2, y + H / 2, label, size=SIZE - 0.5)
                x += w + 0.4
        d.text(87, y + H / 2, catch, size=SIZE)


diagram("25-generations", draw, w=10.6, h=4.98, ymax=YMAX)
