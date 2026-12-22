"""CH14 2절 같은 층에 섞어 두었을 때 실행되지 않는 단계 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax

    def node(cx, cy, w, h, title, requirement, color, ignored=False):
        d.box(cx - w / 2, cy - h / 2, w, h, P["bg"] if ignored else P[color], ec=P["orange"] if ignored else P["edge"], lw=1.4)
        if ignored:
            ax.patches[-1].set_linestyle((0, (4, 3)))
        d.text(cx, cy + 1.4, title, size=10.2, color=P["dim"] if ignored else P["text"])
        d.text(cx, cy - 1.9, requirement, size=8.8, color=P["dim"])
        if ignored:
            d.text(cx, cy - h / 2 - 2.2, "실행하지 않는다", size=9.6, color=P["orange"])

    def up(x1, y1, x2, y2, label, kind):
        color = {"pass": P["accent"], "gone": P["edge"]}[kind]
        d.arrow(x1, y1, x2, y2, color=color, lw=2.4 if kind == "pass" else 1.3, ls="-" if kind == "pass" else "--")
        ax.text((x1 + x2) / 2, (y1 + y2) / 2, label, fontsize=9.6, ha="center", va="center", zorder=6,
                color=P["accent"] if kind == "pass" else P["dim"], fontweight="bold" if kind == "pass" else "normal",
                bbox=dict(boxstyle="square,pad=0.18", fc=P["bg"], ec="none"))

    top, low = 28.5, 10.5
    ax.plot([48.5, 48.5], [2, 37.5], color=P["edge"], lw=1.0, ls=":")

    # 왼쪽: forms 안에서 섞었다
    d.text(23, 37, "forms 안에 OTP Form을 Alternative로", size=10.6)
    d.box(10, top - 3.6, 26, 7.2, P["purple"])
    d.text(23, top, "forms 통과\n(번호를 묻지 않았다)", size=10)
    node(12.5, low, 22, 8, "Username Password Form", "Required", "purple")
    node(35.5, low, 18, 8, "OTP Form", "Alternative", "gray", ignored=True)
    up(12.5, low + 4.5, 19.5, top - 4.0, "통과", "pass")

    # 오른쪽: 맨 위층에서 섞었다
    d.text(74.5, 37, "맨 위층에 Operator OTP를 Conditional로", size=10.6)
    d.box(60, top - 3.6, 29, 7.2, P["bg"], ec=P["orange"], lw=2.0)
    d.text(74.5, top, "통과한 것이 없다\n(아무도 로그인하지 못한다)", size=10)
    node(57, low, 13, 8, "Cookie", "Alternative", "gray", ignored=True)
    node(72.5, low, 13, 8, "forms", "Alternative", "gray", ignored=True)
    node(90, low, 17, 8, "Operator OTP", "Conditional", "purple")
    up(90, low + 4.5, 82, top - 4.0, "없는 셈", "gone")


diagram("14-mixed-level", draw, w=11, h=4.0, ymax=40)
