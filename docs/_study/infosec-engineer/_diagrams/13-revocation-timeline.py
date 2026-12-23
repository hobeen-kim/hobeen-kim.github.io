"""CH13 5절 폐지가 알려지는 때: 하루에 한 번 나오는 CRL과 그때그때 묻는 OCSP (light/dark PNG)."""
from _common import diagram

W, YMAX = 11, 32
X0, HOUR = 14, 2.62          # 0시의 자리와 한 시간의 폭
REVOKED, VISIT = 5 + 20 / 60, 9


def at(hour):
    return X0 + HOUR * hour


def draw(d):
    P, ax = d.P, d.ax
    top, crl_y, ocsp_y, h = 25, 15, 5, 5.6

    ax.plot([at(0), at(31.5)], [top, top], color=P["edge"], lw=1.6, zorder=2)
    for hour, label in ((0, "0시"), (24, "다음 날 0시")):
        ax.plot([at(hour)] * 2, [top - 0.8, top + 0.8], color=P["edge"], lw=1.6, zorder=2)
        d.text(at(hour), top + 2.8, label, size=10.5, color=P["dim"])
    for hour, label, color in ((REVOKED, "5시 20분\n폐지", "orange"), (VISIT, "9시\n민지가 접속", "accent")):
        x = at(hour)
        ax.plot([x, x], [ocsp_y - h / 2 - 1, top], color=P[color], lw=1.8, ls=(0, (4, 3)), zorder=6)
        ax.plot([x], [top], "o", color=P[color], ms=7, zorder=7)
        d.text(x + (-0.8 if color == "orange" else 0.8), top + 3.6, label, size=10.5,
               ha="right" if color == "orange" else "left")

    def bar(y, start, end, s, color, size=10.5):
        d.box(at(start) + 0.15, y - h / 2, HOUR * (end - start) - 0.3, h, P[color], r=0.02)
        return d.text(at((start + end) / 2), y, s, size=size)

    d.text(X0 - 1.6, crl_y, "CRL로\n확인", size=11.5, ha="right")
    d.text(X0 - 1.6, ocsp_y, "OCSP로\n확인", size=11.5, ha="right")
    bar(crl_y, 0, 24, "", "gray")
    d.text(at(16.5), crl_y, "0시에 나온 목록: 번호가 없다", size=10.5)
    bar(crl_y, 24, 31.5, "새 목록:\n번호가 있다", "brown")
    bar(ocsp_y, 0, REVOKED, "good", "gray", size=11.5)
    bar(ocsp_y, REVOKED, 31.5, "", "brown")
    d.text(at(16.5), ocsp_y, "revoked", size=11.5)


diagram("13-revocation-timeline", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
