"""CH14 2절 민지가 로그인할 때 가지마다 결과가 위로 올라가는 모습 (light/dark PNG)."""
from _common import diagram

W, H = 11, 6.5


def draw(d):
    P, ax = d.P, d.ax

    def node(cx, cy, w, h, title, requirement, color, gone=False):
        d.box(cx - w / 2, cy - h / 2, w, h, P["bg"] if gone else P[color], ec=P["edge"], lw=1.3)
        if gone:
            ax.patches[-1].set_linestyle((0, (4, 3)))
        c = P["dim"] if gone else P["text"]
        d.text(cx, cy + (1.5 if "\n" in title else 1.2), title, size=10.4 if "\n" not in title else 9.6, color=c)
        d.text(cx, cy - (2.7 if "\n" in title else 1.9), requirement, size=8.8, color=P["dim"])

    def up(x1, y1, x2, y2, label, passed, lx=0, ha="center"):
        """자식의 결과가 부모로 올라가는 화살표"""
        d.arrow(x1, y1, x2, y2, color=P["accent"] if passed else P["edge"],
                lw=2.4 if passed else 1.3, ls="-" if passed else "--")
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2, label, fontsize=9.6, ha=ha, va="center", zorder=6,
                color=P["accent"] if passed else P["dim"], fontweight="bold" if passed else "normal",
                bbox=dict(boxstyle="square,pad=0.18", fc=P["bg"], ec="none"))

    def rule(y, name, text):
        d.box(0.3, y - 5.3, 99.4, 10.6, P["chip"], ec=P["chip"], lw=0)
        d.text(1.0, y + 1.3, name, size=10, ha="left")
        d.text(1.0, y - 1.5, text, size=9.4, ha="left", color=P["dim"])

    # 층
    root, l1, l2, l3 = 61, 42.5, 24, 5.8
    d.box(52, root - 3.4, 20, 6.8, P["purple"])
    d.text(62, root, "로그인 성공", size=11)

    rule(l1, "Alternative끼리", "하나만 통과하면 된다")
    node(31, l1, 14, 8, "Cookie", "Alternative", "gray")
    node(48.5, l1, 17, 8, "Identity Provider\nRedirector", "Alternative", "gray")
    node(67, l1, 16, 8, "Organization", "Alternative", "gray")
    node(87.5, l1, 18, 8, "forms", "Alternative", "purple")
    up(31, l1 + 4.4, 54, root - 3.8, "해당 없음", False)
    up(48.5, l1 + 4.4, 58.5, root - 3.8, "해당 없음", False)
    up(67, l1 + 4.4, 65, root - 3.8, "해당 없음", False)
    up(87.5, l1 + 4.4, 70, root - 3.8, "통과", True)

    rule(l2, "Required끼리", "모두 통과해야 한다")
    node(58, l2, 25, 8, "Username Password Form", "Required", "purple")
    node(87.5, l2, 23, 8, "Browser - Conditional 2FA", "Conditional", "purple", gone=True)
    up(58, l2 + 4.4, 83, l1 - 4.6, "통과", True)
    up(87.5, l2 + 4.4, 89.5, l1 - 4.6, "없는 셈", False)

    rule(l3, "Conditional", "조건이 어긋나면 없는 셈이다")
    d.box(76, l3 - 3.4, 23, 6.8, P["bg"])
    d.text(87.5, l3, "OTP를 등록했나", size=10.2)
    up(87.5, l3 + 3.8, 87.5, l2 - 4.6, "아니요", False)


diagram("14-tree-results", draw, w=W, h=H, ymax=65.5)
