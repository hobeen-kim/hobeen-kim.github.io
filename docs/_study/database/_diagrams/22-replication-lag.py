"""22장 3절: 글을 쓰자마자 레플리카에서 목록을 읽어 내 글이 없는 문제와, 쓰기 직후 읽기를 프라이머리로 보내는 해결."""
from _common import diagram


def ev(d, x1, x2, yc, label, fc, ec, lw=1.2, size=8.0):
    d.box(x1, yc - 2.5, x2 - x1, 5.0, fc, ec=ec, lw=lw)
    d.text((x1 + x2) / 2, yc, label, size=size)


def draw(d):
    P = d.P
    panels = [(61.0, "문제: 쓰자마자 레플리카에서 읽는다", False),
              (30.0, "해결: 쓰기 직후의 읽기는 프라이머리로 보낸다", True)]
    for top, title, fixed in panels:
        d.box(1, top - 29.5, 98, 29.5, P["gray"], lw=1.0)
        d.ax.patches[-1].set_zorder(0.1)
        d.text(2.5, top - 2.6, title, size=10, weight="bold", ha="left",
               color=P["accent"] if fixed else P["orange"])
        yu, yp, yr = top - 9.0, top - 17.0, top - 25.0
        for y, name in ((yu, "사용자(앱)"), (yp, "프라이머리"), (yr, "레플리카")):
            d.text(2.5, y, name, size=8.4, ha="left", color=P["dim"])
            d.ax.plot([13, 97], [y, y], color=P["edge"], lw=0.8, zorder=1)

        # 사용자 동작
        ev(d, 14, 26, yu, "① 글 저장", P["blue"], P["edge"])
        ev(d, 33, 46, yu, "② 목록 보기", P["blue"], P["edge"])
        # 쓰기는 프라이머리로
        ev(d, 16, 30, yp, "INSERT 커밋", P["brown"], P["orange"])
        d.arrow(20, yu - 2.6, 20, yp + 2.6, lw=1.4)
        # 복제는 나중에 레플리카에 적용
        ev(d, 74, 92, yr, "INSERT 적용(지연 뒤)", P["purple"], P["violet"])
        d.arrow(30.3, yp - 2.4, 73.7, yr + 0.5, color=P["violet"], lw=1.2, ls="--")
        d.text(84, (yu + yp) / 2, "복제 지연 동안\n레플리카에는 아직 없다", size=7.8, color=P["violet"])

        if not fixed:
            ev(d, 35, 50, yr, "SELECT 목록", P["chip"], P["edge"])
            d.arrow(40, yu - 2.6, 40, yr + 2.6, lw=1.4, color=P["violet"])
            ev(d, 55, 70, yu, "③ 내 글이 없다", P["chip"], P["orange"], lw=2.0)
            d.arrow(50.3, yr + 1.5, 56.0, yu - 2.6, lw=1.4, color=P["orange"])
        else:
            ev(d, 35, 50, yp, "SELECT 목록", P["chip"], P["accent"])
            d.arrow(40, yu - 2.6, 40, yp + 2.6, lw=1.4)
            ev(d, 55, 70, yu, "③ 내 글이 있다", P["green"], P["accent"], lw=2.0)
            d.arrow(50.3, yp + 1.5, 56.0, yu - 2.6, lw=1.4)


diagram("22-replication-lag", draw, w=12, h=6.6, xmax=100, ymax=62)
