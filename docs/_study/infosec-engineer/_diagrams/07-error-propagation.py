"""CH7 4절 오류 전파: 셋째 암호문 블록의 한 비트가 뒤집혔을 때 CBC와 CFB의 복호화 (light/dark PNG)."""
from matplotlib.patches import Circle

from _common import diagram

W, YMAX = 12.4, 46.5
C_Y, F_Y, X_Y, P_Y = 35.5, 25.5, 15.8, 5.6
GAP = 15
PANELS = [("CBC 복호화", 1, "cbc"), ("CFB 복호화", 51, "cfb")]


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, s, color, w, h, hot=False, size=10.8):
        d.box(x - w / 2, y - h / 2, w, h, P[color], ec=P["orange"] if hot else None, lw=2.2 if hot else 1.4)
        d.text(x, y, s, size=size)

    def line(points, hot):
        """꺾은선. 마지막 토막에 화살촉을 붙인다."""
        color, lw = (P["orange"], 2.4) if hot else (P["edge"], 1.6)
        (x1, y1), (x2, y2) = points[-2:]
        xs, ys = zip(*points[:-1], ((x1 + x2) / 2, (y1 + y2) / 2))
        ax.plot(xs, ys, color=color, lw=lw, zorder=4 if hot else 3, solid_joinstyle="round")
        d.arrow(*points[-2], *points[-1], color=color, lw=lw)

    def xor(x, y, r=1.4):
        ax.add_patch(Circle((x, y), r, facecolor=P["bg"], edgecolor=P["text"], lw=1.4, zorder=6))
        ax.plot([x - r, x + r], [y, y], color=P["text"], lw=1.4, zorder=7)
        ax.plot([x, x], [y - r, y + r], color=P["text"], lw=1.4, zorder=7)

    for title, left, mode in PANELS:
        d.box(left, 0.8, 48, YMAX - 1.6, P["chip"])
        d.text(left + 24, YMAX - 3.6, title, size=13, weight="bold")
        cols = [left + 9 + GAP * i for i in range(3)]
        for i, x in enumerate(cols):
            block = 3 + i
            broken = (block == 3) == (mode == "cbc") and block < 5  # 블록 암호를 지난 오류가 닿는 블록
            result = "멀쩡하다" if block == 5 else ("전체가 깨진다" if broken else "한 비트만 틀린다")
            node(x, C_Y, f"암호문 {block}" + ("\n한 비트 뒤집힘" if block == 3 else ""), "brown" if block == 3 else "blue",
                 10.4, 6.4, hot=block == 3)
            node(x, P_Y, f"평문 {block}\n{result}", "green" if block == 5 else ("brown" if broken else "gray"),
                 12.4, 6.6, hot=block < 5)
            xor(x, X_Y)
            line([(x, X_Y - 1.4), (x, P_Y + 3.4)], hot=block < 5)
            # 곧게 내려오는 길: CBC는 복호화 상자를 지나고, CFB는 바로 XOR로 간다
            if mode == "cbc":
                node(x, F_Y, "복호화 D", "purple", 8.6, 5)
                line([(x, C_Y - 3.3), (x, F_Y + 2.6)], hot=block == 3)
                line([(x, F_Y - 2.6), (x, X_Y + 1.4)], hot=block == 3)
            else:
                line([(x, C_Y - 3.3), (x, X_Y + 1.4)], hot=block == 3)
            # 다음 블록으로 가는 길: CFB는 암호화 상자를 지나고, CBC는 바로 XOR로 간다
            if i < 2:
                mid, nxt = x + GAP / 2, cols[i + 1]
                if mode == "cbc":
                    line([(x + 5.3, C_Y), (mid, C_Y), (mid, X_Y), (nxt - 1.5, X_Y)], hot=block == 3)
                else:
                    node(mid, F_Y, "암호화\nE", "purple", 5.8, 5.6)
                    line([(x + 5.3, C_Y), (mid, C_Y), (mid, F_Y + 2.9)], hot=block == 3)
                    line([(mid, F_Y - 2.9), (mid, X_Y), (nxt - 1.5, X_Y)], hot=block == 3)
        # 첫 칸으로 들어오는 앞 블록의 길
        line([(left + 1.2, X_Y), (cols[0] - 1.5, X_Y)], hot=False)
        d.text(left + 3.8, X_Y + (2.6 if mode == "cbc" else 3.4), "암호문 2" if mode == "cbc" else "E를 지난\n암호문 2",
               size=9.2, color=P["dim"])


diagram("07-error-propagation", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
