"""AEF 부록 1절: 표준의 파트와 AEF 기능이 어떻게 이어지는지 (light/dark PNG)."""
from _common import diagram

PARTS = [  # (번호, 맡은 일, y)
    ("Part 6", "화면", 60), ("Part 7", "트랙터와 작업기 메시지", 48), ("Part 9", "트랙터 ECU", 39),
    ("Part 10", "작업 관리", 28), ("Part 11", "값의 번호", 19), ("Part 13", "파일 서버", 10), ("Part 14", "조작 순서", 2),
]
FUNCS = [  # (이름, y, 색 키, 이어지는 파트)
    ("UT", 63, "blue", ["Part 6"]), ("AUX-N, AUX-O", 56, "blue", ["Part 6"]),
    ("ISB", 49, "brown", ["Part 7"]), ("TIM", 42, "brown", ["Part 7"]), ("TECU", 35, "brown", ["Part 7", "Part 9"]),
    ("TC-BAS, TC-GEO,\nTC-SC, LOG", 23.5, "green", ["Part 10", "Part 11"]),
    ("FS", 10, "purple", ["Part 13"]), ("SQC", 2, "purple", ["Part 14"]),
]
H = 6


def draw(d):
    P = d.P
    d.text(20, 71, "표준의 파트", size=11.5, weight="bold")
    d.text(80, 71, "AEF의 기능", size=11.5, weight="bold")
    ys = {}
    for no, job, y in PARTS:
        ys[no] = y + H / 2
        d.box(2, y, 36, H, P["gray"])
        d.text(5, y + H / 2, no, size=10.5, weight="bold", ha="left")
        d.text(15.5, y + H / 2, job, size=10, color=P["dim"], ha="left")
    for name, y, key, parts in FUNCS:
        h = 9 if "\n" in name else H
        d.box(66, y, 28, h, P[key])
        d.text(80, y + h / 2, name, size=10.5, weight="bold")
        for i, p in enumerate(parts):
            off = (0.5 - i) * 2.4 if len(parts) > 1 else 0
            d.arrow(38, ys[p], 66, y + h / 2 + off, lw=1.5, style="-")


diagram("appendix-aef-parts", draw, w=10.5, h=6.6, xmax=96, ymax=74)
