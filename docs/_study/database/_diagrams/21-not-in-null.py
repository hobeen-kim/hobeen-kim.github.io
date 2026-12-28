"""21장 3절: 기획(4번)이 NOT IN에서는 모름이 되어 빠지고, NOT EXISTS에서는 짝이 없어 남는 과정 (light/dark PNG)."""
from _common import diagram

TERMS = [("4 <> NULL", "모름", True), ("4 <> 1", "참", False), ("4 <> 2", "참", False), ("4 <> 3", "참", False)]
STAFF = [("유진", "NULL"), ("소라", "1"), ("준호", "2"), ("하은", "1"), ("도윤", "2"), ("서연", "3"), ("지우", "3"), ("민서", "2")]
H = 6.0  # 상자 높이. 축 한 단위는 0.1인치다


def verdict(d, x, y, head, value, last, fc, ink):
    """전체의 답과, 그래서 기획이 어떻게 되는지."""
    P = d.P
    d.arrow(x, y, x + 4.6, y, color=P["edge"], lw=1.5)
    d.box(x + 5.1, y - H / 2, 11, H, P[fc], ec=P[ink], lw=2.0)
    d.text(x + 10.6, y + 1.3, head, size=10.5)
    d.text(x + 10.6, y - 1.4, value, size=10.5, color=P[ink])
    d.arrow(x + 16.7, y, x + 21.3, y, color=P["edge"], lw=1.5)
    d.text(x + 22, y, last, size=10.5, ha="left")


def draw(d):
    P = d.P
    d.text(1, 27.4, "4 NOT IN (NULL, 1, 2, 3)", size=10.5, ha="left")
    x, y, w = 1, 21.6, 13
    for k, (expr, val, bad) in enumerate(TERMS):
        d.box(x, y - H / 2, w, H, P["brown" if bad else "gray"], ec=P["orange"] if bad else None, lw=2.0 if bad else 1.2)
        d.text(x + w / 2, y + 1.3, expr, size=10.5)
        d.text(x + w / 2, y - 1.4, val, size=10.5, color=P["orange"] if bad else None)
        if k < len(TERMS) - 1:
            d.text(x + w + 2.1, y, "AND", size=9, color=P["dim"])
        x += w + 4.2
    verdict(d, 67.2, y, "전체", "모름", "기획이\n빠진다", "brown", "orange")

    d.ax.plot([1, 99], [15.2, 15.2], color=P["edge"], lw=1.0, ls=":")

    d.text(1, 11.6, "NOT EXISTS (dept_id가 4인 직원)", size=10.5, ha="left")
    x, y, w = 1, 5.8, 7.4
    for name, dept in STAFF:
        d.box(x, y - H / 2, w, H, P["blue"], lw=1.2)
        d.text(x + w / 2, y + 1.3, name, size=10)
        d.text(x + w / 2, y - 1.4, dept, size=10, color=P["dim"])
        x += w + 0.88
    verdict(d, 67.2, y, "짝이 없다", "참", "기획이\n남는다", "green", "accent")


diagram("21-not-in-null", draw, w=10, h=2.95, xmax=100, ymax=29.5)
