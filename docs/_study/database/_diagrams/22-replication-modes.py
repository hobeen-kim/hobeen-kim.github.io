"""22장 3절: 비동기, 반동기, 동기 복제에서 클라이언트에 커밋 완료를 알리는 시점."""
from _common import diagram


def ev(d, x1, x2, yc, label, fc, ec, lw=1.2):
    d.box(x1, yc - 2.6, x2 - x1, 5.2, fc, ec=ec, lw=lw)
    d.text((x1 + x2) / 2, yc, label, size=8.0)


def draw(d):
    P = d.P
    panels = [
        (59.0, "비동기 복제"),
        (39.5, "반동기 복제 (MySQL)"),
        (20.0, "동기 복제"),
    ]
    for top, title in panels:
        d.box(1, top - 18.5, 98, 18.5, P["gray"], lw=1.0)
        d.ax.patches[-1].set_zorder(0.1)
        d.text(2.5, top - 2.6, title, size=10, weight="bold", ha="left")
        yp, yr = top - 8.6, top - 14.8
        for y, name in ((yp, "프라이머리"), (yr, "레플리카")):
            d.text(2.5, y, name, size=8.4, ha="left", color=P["dim"])
            d.ax.plot([14, 97], [y, y], color=P["edge"], lw=0.8, zorder=1)

        resp_fc, resp_ec = P["green"], P["accent"]
        ev(d, 15, 31, yp, "커밋(로그 기록)", P["brown"], P["orange"])
        if title.startswith("비동기"):
            ev(d, 33, 47, yp, "완료 응답", resp_fc, resp_ec, lw=2.0)
            ev(d, 58, 70, yr, "받음", P["purple"], P["violet"])
            ev(d, 74, 86, yr, "적용", P["purple"], P["violet"])
            d.arrow(31.3, yp - 2.4, 57.7, yr + 1.0, color=P["orange"], lw=1.3, ls="--")
            d.text(64, yp + 4.0, "레플리카를 기다리지 않는다", size=8.0, color=P["dim"])
        elif title.startswith("반동기"):
            ev(d, 36, 48, yr, "받음", P["purple"], P["violet"])
            ev(d, 57, 71, yp, "완료 응답", resp_fc, resp_ec, lw=2.0)
            ev(d, 75, 87, yr, "적용", P["purple"], P["violet"])
            d.arrow(31.3, yp - 2.4, 35.7, yr + 1.0, color=P["orange"], lw=1.3)
            d.arrow(48.3, yr + 1.0, 56.7, yp - 2.4, color=P["violet"], lw=1.3)
            d.text(54.2, yr + 1.4, "ACK", size=8.0, color=P["violet"], ha="left")
            d.text(85, yp + 4.0, "받았다는 확인까지만 기다린다", size=8.0, color=P["dim"])
        else:
            ev(d, 36, 48, yr, "받음", P["purple"], P["violet"])
            ev(d, 51, 63, yr, "적용", P["purple"], P["violet"])
            ev(d, 72, 86, yp, "완료 응답", resp_fc, resp_ec, lw=2.0)
            d.arrow(31.3, yp - 2.4, 35.7, yr + 1.0, color=P["orange"], lw=1.3)
            d.arrow(63.3, yr + 1.0, 71.7, yp - 2.4, color=P["violet"], lw=1.3)
            d.text(69.0, yr + 1.4, "확인", size=8.0, color=P["violet"], ha="left")
            d.text(45, yp + 4.0, "기록이나 적용 확인까지 기다린다", size=8.0, color=P["dim"])
    d.arrow(80, 59.8, 97, 59.8, color=P["dim"], lw=1.0)
    d.text(78.5, 59.8, "시간", size=8.0, color=P["dim"], ha="right")


diagram("22-replication-modes", draw, w=12, h=6.6, xmax=100, ymax=61)
