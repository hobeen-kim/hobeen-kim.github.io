"""52장 3절: 노드를 맡기는 정도에 따라 누가 무엇을 맡는지 (light/dark PNG)."""
from _common import diagram

ME, AWS, NONE = "내가", "AWS가", "노드가 없다"
OS_BOTH, ADDON_BOTH = "이미지는 AWS가\n갈아 끼우기는 내가", "CNI는 AWS가\nDNS는 내가"
COLS = ["직접 세운\n클러스터", "관리형\n노드 그룹", "Auto Mode", "Fargate"]
ROWS = [
    ("앱과 파드", [ME, ME, ME, ME]),
    ("애드온\n(CNI, DNS, 디스크)", [ME, ME, AWS, ADDON_BOTH]),
    ("노드 늘리고 줄이기", [ME, ME, AWS, NONE]),
    ("노드의 운영체제", [ME, OS_BOTH, AWS, AWS]),
    ("컨트롤 플레인", [ME, AWS, AWS, AWS]),
]
X0, CW, RH, TOP = 21.5, 19.2, 7.6, 40.5


def draw(d):
    P = d.P
    fill = {ME: P["gray"], AWS: P["purple"], NONE: P["purple"], OS_BOTH: P["brown"], ADDON_BOTH: P["brown"]}
    for c, name in enumerate(COLS):
        d.text(X0 + c * CW + CW / 2 - 0.4, TOP + 4, name, size=10.5)
    for r, (row, cells) in enumerate(ROWS):
        y = TOP - (r + 1) * RH
        d.text(X0 - 1.5, y + RH / 2 - 0.4, row, size=10, ha="right")
        for c, who in enumerate(cells):
            d.box(X0 + c * CW, y, CW - 1, RH - 1, fill[who])
            d.text(X0 + c * CW + CW / 2 - 0.5, y + RH / 2 - 0.5, who, size=9 if "\n" in who else 10)


diagram("52-node-options", draw, w=10.5, h=5.1, ymax=48)
