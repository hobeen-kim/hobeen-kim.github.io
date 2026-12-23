"""CH37 1절 프로세스의 메모리 구역과, 스택에서 sign 함수의 프레임만 키워 본 모습 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 56
X, W = 10, 38
# (이름, 담는 것, 권한, 아래쪽 y, 높이)
REGIONS = [
    ("스택", "지역 변수, 돌아갈 주소", "rw-", 45.5, 7.5),
    ("공유 라이브러리", "libc 같은 것", "섞임", 30.5, 6.5),
    ("힙", "malloc으로 얻은 자리", "rw-", 17.8, 6.5),
    ("BSS", "처음 값이 없는 전역 변수", "rw-", 12.4, 5.2),
    ("데이터", "처음 값이 있는 전역 변수", "rw-", 7.0, 5.2),
    ("텍스트(코드)", "기계어 명령", "r-x", 1.6, 5.2),
]
FX, FW = 62, 27
FRAME = [
    ("main의 프레임", "gray", 40.4, 6.6),
    ("돌아갈 주소", "accent", 33.0, 7.0),
    ("저장한 프레임 포인터", "blue", 25.6, 7.0),
    ("지역 변수\nname[16]", "blue", 13.2, 12.0),
]


def draw(d):
    P = d.P
    d.text(5, 50.4, "높은\n주소", size=SIZE - 1, color=P["dim"])
    d.text(5, 4.2, "낮은\n주소", size=SIZE - 1, color=P["dim"])
    for name, what, mode, y, h in REGIONS:
        color = P["chip"] if name == "공유 라이브러리" else P["blue"]
        d.box(X, y, W, h, color)
        d.text(X + 1.6, y + h / 2, name, size=SIZE, weight="bold", ha="left")
        d.text(X + W - 7.6, y + h / 2, what, size=SIZE - 1.5, ha="right")
        d.text(X + W - 1.4, y + h / 2, mode, size=SIZE - 1.5, color=P["dim"], ha="right")

    # 자라는 방향
    cx = X + W / 2
    d.arrow(cx, 45.0, cx, 38.4, color=P["dim"])
    d.text(cx + 1.8, 41.6, "아래로 자란다", size=SIZE - 1.5, color=P["dim"], ha="left")
    d.arrow(cx, 25.2, cx, 30.0, color=P["dim"])
    d.text(cx + 1.8, 27.4, "위로 자란다", size=SIZE - 1.5, color=P["dim"], ha="left")

    # 스택에서 프레임 하나를 키운다
    top = FRAME[0][2] + FRAME[0][3]
    bottom = FRAME[-1][2]
    for y1, y2 in ((53.0, top), (45.5, bottom)):
        d.ax.plot([X + W + 0.4, FX - 0.8], [y1, y2], color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=1)
    d.text(FX + FW / 2, 50.6, "스택을 키워 보면", size=SIZE + 0.5, weight="bold")
    for name, color, y, h in FRAME:
        hot = color == "accent"
        d.box(FX, y, FW, h, P["blue" if hot else color], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
        d.text(FX + FW / 2, y + h / 2, name, size=SIZE)
    d.text(FX + FW / 2, 9.8, "여기부터는 아직 빈 스택", size=SIZE - 1.5, color=P["dim"])

    # 아래 세 칸이 sign의 프레임이다
    bx, lo, hi = FX + FW + 1.4, FRAME[-1][2], FRAME[1][2] + FRAME[1][3]
    d.ax.plot([bx, bx + 1.2, bx + 1.2, bx], [hi, hi, lo, lo], color=P["accent"], lw=1.8)
    d.text(bx + 4.8, (lo + hi) / 2, "sign의\n프레임", size=SIZE - 0.5, color=P["accent"])


diagram("37-memory-layout", draw, w=11, h=YMAX * 0.11, ymax=YMAX)
