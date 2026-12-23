"""CH41 3절 업데이트가 만들어져 새싹농장에 오기까지의 길과 섞이는 자리. 서명이 앞뒤를 가른다 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 41
H = 8.0
Y = 17.0
# (이름, 왼쪽, 폭, 색)
NODES = [
    ("가져다 쓰는\n부품", 1.0, 13.0, "gray"),
    ("소스\n저장소", 21.0, 11.0, "blue"),
    ("빌드 서버", 37.0, 11.5, "blue"),
    ("서명", 53.5, 8.5, "purple"),
    ("업데이트\n서버", 67.0, 12.0, "blue"),
    ("새싹농장", 86.5, 12.5, "gray"),
]


def draw(d):
    P, ax = d.P, d.ax
    d.box(18.6, 11.6, 62.8, 18.0, P["chip"])
    d.text(20.4, 27.3, "프로그램을 만드는 회사", size=SIZE, color=P["dim"], ha="left")
    for i, (name, x, w, color) in enumerate(NODES):
        d.box(x, Y, w, H, P[color])
        d.text(x + w / 2, Y + H / 2, name, size=SIZE)
        if i:
            px, pw = NODES[i - 1][1], NODES[i - 1][2]
            d.arrow(px + pw + 0.3, Y + H / 2, x - 0.2, Y + H / 2, color=P["edge"], lw=1.8)

    # 공격자가 섞는 자리
    for i, label in ((0, "악성 부품"), (2, "빌드하는 동안\n끼워 넣기"), (4, "파일\n바꿔치기")):
        cx = NODES[i][1] + NODES[i][2] / 2
        d.arrow(cx, 34.4, cx, Y + H + 0.2, color=P["orange"], lw=2.2)
        d.text(cx, 37.6, label, size=SIZE, color=P["orange"], weight="bold")

    # 서명이 가르는 앞과 뒤
    sx = NODES[3][1] + NODES[3][2] / 2
    ax.plot([sx, sx], [2.6, Y - 0.4], color=P["accent"], lw=1.8, ls=(0, (4, 3)), zorder=2)
    d.text(sx - 2.0, 6.0, "서명하기 전에 섞이면\n서명도 맞아서 지나간다", size=SIZE, ha="right")
    d.text(sx + 2.0, 6.0, "서명한 뒤에 바꾸면\n서명을 확인할 때 걸린다", size=SIZE, ha="left", color=P["accent"])


diagram("41-supply-chain", draw, w=11.4, h=YMAX * 0.108, ymax=YMAX)
