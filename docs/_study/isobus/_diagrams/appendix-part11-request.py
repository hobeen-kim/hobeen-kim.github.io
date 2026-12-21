"""Part 11 정리: 사전에 없는 DDI를 신청해 번호를 받기까지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    y, h = 14, 11
    d.box(1.5, y, 20, h, P["gray"])
    d.text(11.5, y + h / 2, "신청 화면\n정의, 단위, 분해능", size=10.5)
    d.box(29, y, 18, h, P["brown"])
    d.text(38, y + h / 2, "임시 번호\n(바뀔 수 있음)", size=10.5)
    d.box(54.5, y, 17, h, P["chip"], ec=P["accent"], lw=1.8)
    d.text(63, y + h / 2, "ISOBUS\n그룹의 검토", size=10.5, weight="bold")
    d.arrow(21.5, y + h / 2, 29, y + h / 2)
    d.arrow(47, y + h / 2, 54.5, y + h / 2)
    d.arrow(71.5, y + h / 2 + 2.5, 80, 29)
    d.text(73, 29, "승인", size=10, color=P["accent"])
    d.arrow(71.5, y + h / 2 - 2.5, 80, 10)
    d.text(73, 10, "거절", size=10, color=P["accent"])
    d.box(80, 24.5, 18.5, 9, P["green"])
    d.text(89.2, 29, "확정 번호", size=11, weight="bold")
    d.box(80, 5.5, 18.5, 9, P["gray"])
    d.text(89.2, 10, "등록되지 않음", size=10.5)


diagram("appendix-part11-request", draw, w=11, h=4.2, xmax=100, ymax=39)
