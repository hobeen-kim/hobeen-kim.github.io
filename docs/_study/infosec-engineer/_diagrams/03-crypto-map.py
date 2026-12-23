"""CH3 3절 암호 기술의 지도: 키를 몇 개 쓰는지로 나누고, 칸마다 지키는 것과 배우는 장을 적는다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 10, 41.5
NODE_H, GAP, TOP = 8.4, 1.8, 33.6      # 칸의 높이와 사이, 맨 위 칸의 위쪽

# (칸의 이름, 배우는 장, 지키는 것, 색). 색은 하는 일로 가른다: 감추기 blue, 확인하기 green, 키 나누기 purple
COLUMNS = [
    ("키를 쓰지 않는다", 1, 28, [("해시 함수", "10장", "무결성", "green")]),
    ("같은 키를 나눠 갖는다", 31, 33.5, [
        ("블록 암호", "5장, 6장, 7장", "기밀성", "blue"),
        ("스트림 암호", "7장", "기밀성", "blue"),
        ("메시지 인증 코드", "11장", "무결성, 인증", "green")]),
    ("짝이 되는 키 둘을 쓴다", 66.5, 32.5, [
        ("공개키 암호", "9장", "기밀성", "blue"),
        ("디피-헬먼 키 교환", "8장", "키 나누기", "purple"),
        ("전자서명", "12장, 13장", "무결성, 인증, 부인방지", "green")]),
]


def draw(d):
    P = d.P
    for name, x, w, nodes in COLUMNS:
        d.box(x, 1, w, YMAX - 2, P["chip"])
        d.text(x + w / 2, 37, name, size=12, weight="bold")
        for i, (label, chapter, keeps, color) in enumerate(nodes):
            y = TOP - NODE_H - i * (NODE_H + GAP)
            d.box(x + 2, y, w - 4, NODE_H, P[color])
            d.text(x + 3.6, y + 5.7, label, size=12, ha="left", weight="bold")
            d.text(x + w - 3.6, y + 5.7, chapter, size=9.5, ha="right")
            d.text(x + 3.6, y + 2.5, keeps, size=9.5, ha="left")


diagram("03-crypto-map", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
