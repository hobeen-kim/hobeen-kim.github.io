"""CH13 4절 신뢰 모델: 계층형, 네트워크형, 복합형 (light/dark PNG)."""
from _common import diagram

W, YMAX = 12.6, 40
PANELS = [("계층형", 0.8, 31), ("네트워크형", 32.6, 28), ("복합형", 61.4, 37.8)]
ROOT_Y, SUB_Y, USER_Y = 29, 18, 6


def draw(d):
    P = d.P

    def node(x, y, s, color, w=6.6, h=4.6, ec=None, lw=1.4):
        d.box(x - w / 2, y - h / 2, w, h, P[color], ec=ec, lw=lw)
        d.text(x, y, s, size=10.5)

    def issue(a, b, up=2.6, down=2.6):
        d.arrow(a[0], a[1] - up, b[0], b[1] + down, color=P["edge"], lw=1.6)

    def cross(x1, y1, x2, y2):
        d.arrow(x1, y1, x2, y2, style="<|-|>", lw=2.0)

    for name, left, width in PANELS:
        d.box(left, 0.8, width, YMAX - 1.6, P["chip"])
        d.text(left + width / 2, YMAX - 4, name, size=13, weight="bold")

    def tree(cx, gap=7.4):
        root = (cx, ROOT_Y)
        node(*root, "루트\nCA", "purple", w=7.2, h=5.4, ec=P["accent"], lw=2.2)
        for x in (cx - gap / 2 * 1.05, cx + gap / 2 * 1.05):
            node(x, SUB_Y, "CA", "purple", w=5.6)
            node(x, USER_Y, "사용자", "gray", w=6.6)
            issue(root, (x, SUB_Y), up=3)
            issue((x, SUB_Y), (x, USER_Y))

    # 계층형: 루트 하나에서 아래로 뻗는다
    tree(16.3, gap=13)

    # 네트워크형: 인증기관끼리 서로 인증서를 발급한다
    left, right, top = 39, 54, (46.5, ROOT_Y)
    node(*top, "CA", "purple", w=5.6)
    for x in (left, right):
        node(x, SUB_Y, "CA", "purple", w=5.6)
        node(x, USER_Y, "사용자", "gray", w=6.6)
        issue((x, SUB_Y), (x, USER_Y))
    cross(left + 3.2, SUB_Y, right - 3.2, SUB_Y)
    cross(top[0] - 2.4, ROOT_Y - 2.6, left + 1.2, SUB_Y + 2.6)
    cross(top[0] + 2.4, ROOT_Y - 2.6, right - 1.2, SUB_Y + 2.6)

    # 복합형: 계층형 둘의 루트가 서로 인증한다
    tree(71, gap=8.6)
    tree(89.6, gap=8.6)
    cross(71 + 4, ROOT_Y, 89.6 - 4, ROOT_Y)


diagram("13-trust-models", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
