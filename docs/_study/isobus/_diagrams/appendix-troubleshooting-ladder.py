"""문제 해결 부록 들머리: 아래층부터 확인하는 순서와 볼 절 (light/dark PNG)."""
from _common import diagram

STEPS = [  # 위에서부터 (층, 확인할 것, 절, 색 키)
    ("전선", "에러 프레임이 드문가", "1~4절", "gray"),
    ("주소", "자기 주소를 얻었나", "5절", "blue"),
    ("메시지", "길이가 맞고 끝까지 가나", "6, 7절", "blue"),
    ("화면과 작업", "VT와 TC가 받아들였나", "8~11절", "green"),
    ("값", "분해능과 순서가 맞나", "12절", "purple"),
]
H, GAP, TOP = 7.4, 3.6, 50


def draw(d):
    P = d.P
    for i, (layer, check, sec, key) in enumerate(STEPS):
        y = TOP - i * (H + GAP)
        d.box(3, y, 22, H, P[key])
        d.text(14, y + H / 2, layer, size=11.5, weight="bold")
        d.box(27, y, 45, H, P["chip"])
        d.text(49.5, y + H / 2, check, size=11)
        d.text(86, y + H / 2, "아니면 " + sec, size=10.5, color=P["orange"])
        d.arrow(72, y + H / 2, 77.5, y + H / 2, color=P["orange"], lw=1.5)
        if i < len(STEPS) - 1:
            d.arrow(49.5, y, 49.5, y - GAP, lw=1.6)
            d.text(53, y - GAP / 2, "그렇다", size=9, color=P["accent"], ha="left")


diagram("appendix-troubleshooting-ladder", draw, w=9.5, h=5.8, xmax=97, ymax=60)
