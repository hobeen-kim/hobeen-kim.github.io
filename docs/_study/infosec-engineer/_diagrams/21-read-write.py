"""CH21 2절, 3절 벨-라파둘라와 비바: 읽기와 쓰기를 정보가 흐르는 쪽으로 그렸다 (light/dark PNG).

화살표는 모두 왼쪽에서 오른쪽으로 간다. 왼쪽 파일에서 준호에게 가면 읽기, 준호에게서 오른쪽 파일로 가면 쓰기다.
그래서 위로 기울면 정보가 위로, 아래로 기울면 아래로 흐른 것이다.
"""
from _common import diagram

SIZE = 11.5
YMAX = 55
BAND_H, GAP = 14.6, 1.6
BOX_H = 8.0
READ_X, WHO_X, WRITE_X = 17.0, 48.5, 78.0
FILE_W, WHO_W = 19.0, 15.0


def flow(name, levels, files, who, allowed):
    """levels와 files는 위에서 아래로. allowed는 허용하는 기울기("up"이나 "down")."""

    def draw(d):
        P, ax = d.P, d.ax
        mids = [YMAX - 6.6 - BAND_H / 2 - i * (BAND_H + GAP) for i in range(3)]
        for x, w, s in ((READ_X, FILE_W, "읽는 파일"), (WHO_X, WHO_W, "주체"), (WRITE_X, FILE_W, "쓰는 파일")):
            d.text(x + w / 2, YMAX - 2.6, s, size=SIZE, color=P["dim"])
        for mid, level, file in zip(mids, levels, files):
            d.box(1, mid - BAND_H / 2, 98, BAND_H, P["chip"])
            d.text(8.6, mid, level, size=SIZE + 1.5, color=P["accent"], weight="bold")
            for x in (READ_X, WRITE_X):
                d.box(x, mid - BOX_H / 2, FILE_W, BOX_H, P["green"])
                d.text(x + FILE_W / 2, mid, file, size=SIZE)
        d.box(WHO_X, mids[1] - BOX_H / 2, WHO_W, BOX_H, P["gray"])
        d.text(WHO_X + WHO_W / 2, mids[1], who, size=SIZE)

        def link(x1, y1, x2, y2, what):
            slope = "up" if y2 > y1 + 1 else "down" if y2 < y1 - 1 else "same"
            ok = slope in ("same", allowed)
            d.arrow(x1, y1, x2, y2, color=P["accent" if ok else "orange"], lw=2.2, ls="-" if ok else "--")
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{what} {'허용' if ok else '금지'}", fontsize=SIZE - 0.5,
                    color=P["accent" if ok else "orange"], ha="center", va="center", zorder=6,
                    bbox=dict(boxstyle="square,pad=0.22", fc=P["chip"], ec="none"))

        for i, mid in enumerate(mids):
            near = mids[1] + (1 - i) * 2.6                     # 준호의 상자에 닿는 높이
            link(READ_X + FILE_W + 0.3, mid, WHO_X - 0.4, near, "읽기")
            link(WHO_X + WHO_W + 0.3, near, WRITE_X - 0.4, mid, "쓰기")

    diagram(name, draw, w=10, h=YMAX * 0.1, ymax=YMAX)


flow("21-blp-flow", ["대외비", "내부용", "공개"], ["회원 명단", "수확 기록", "가격표"], "준호\n(내부용)", "up")
flow("21-biba-flow", ["확정", "검토", "미확인"], ["출하 장부", "수확 기록", "센서 값"], "준호\n(검토)", "down")
