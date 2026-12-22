"""모의해킹이 찾은 문제가 사고가 되기까지: 두 회사에서 찾은 일과 사고 사이에 남은 틈 (light/dark PNG)."""
from _common import diagram

FONT = 10.8
W, H, YMAX = 11, 4.1, 41

LEFT, BW, GAP = 9.5, 26.5, 4.6
ROWS = [
    # 회사, 찾았다, 그 사이, 사고가 됐다, 사이를 메울 것
    ("티빙", "2024년 모의해킹이\n코드에 적힌 키를 찾는다", "고쳐지지 않은 채\n두 해가 지난다",
     "2026년, 코드에 적힌 키로\n운영 환경에 들어온다", "맡은 사람과 고칠 날"),
    ("쿠팡", "모의해킹이\n로그인 토큰의 문제를 찾는다", "찾은 자리만 고치고\n관문의 확인은 그대로 둔다",
     "2025년, 만들어 낸 토큰이\n그 관문을 지나간다", "같은 뿌리에서 난 다른 자리"),
]


def draw(d):
    P = d.P
    xs = [LEFT + i * (BW + GAP) for i in range(3)]
    for x, title in zip(xs, ("찾았다", "그 사이", "사고가 됐다")):
        d.text(x + BW / 2, YMAX - 2.4, title, size=FONT + 0.6, weight="bold")

    for r, (name, found, between, broken, plank) in enumerate(ROWS):
        y = YMAX - 13.2 - r * 18.6
        h = 8.2
        d.text(LEFT - 5.0, y + h / 2, name, size=FONT + 0.4, weight="bold")
        for x, body, color in zip(xs, (found, between, broken), ("gray", "chip", "brown")):
            d.box(x, y, BW, h, P[color])
            d.text(x + BW / 2, y + h / 2, body, size=FONT)
        for x in xs[:2]:
            d.arrow(x + BW + 0.4, y + h / 2, x + BW + GAP - 0.4, y + h / 2, color=P["orange"])
        # 사이를 메울 것
        cx = xs[1] + BW / 2
        d.ax.plot([cx, cx], [y - 2.2, y], color=P["accent"], lw=1.6, zorder=2)
        d.box(xs[1] + 0.8, y - 6.8, BW - 1.6, 4.6, P["bg"], ec=P["accent"], lw=1.7)
        d.text(cx, y - 4.5, plank, size=FONT - 0.4)


diagram("30-found-not-fixed", draw, w=W, h=H, ymax=YMAX)
