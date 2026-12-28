"""21장 4절: 회원마다 주문의 번호를 처음부터 훑는 방법과, 번호를 한 번 모아 두고 회원마다 한 번씩 대어 보는 방법 (light/dark PNG)."""
from _common import badge, diagram

MEMBERS = ["회원 1", "회원 2", "회원 30만"]
YS = [19.6, 14.4, 4.6]
GAP = 9.5  # 가운데 줄임표의 높이


def draw(d):
    P = d.P
    # 왼쪽: 회원마다 처음부터
    d.text(1, 25.4, "적힌 대로 돌면", size=11, ha="left")
    for name, y in zip(MEMBERS, YS):
        d.box(1, y - 1.7, 11, 3.4, P["blue"], lw=1.2)
        d.text(6.5, y - 0.1, name, size=10)
        d.box(16, y - 1.7, 30, 3.4, P["gray"], lw=1.2)
        d.text(31, y + 0.35, "주문 100만 건의 번호", size=9.5, color=P["dim"])
        d.arrow(12.5, y - 1.05, 46.6, y - 1.05, color=P["orange"], lw=1.8)
    for x in (6.5, 31, 61.5):
        d.text(x, GAP, "…", size=13, color=P["dim"])

    d.ax.plot([51.5, 51.5], [1.2, 26.6], color=P["edge"], lw=1.0, ls=":")

    # 오른쪽: 한 번 모으고 한 번씩 대어 본다
    d.text(56, 25.4, "안티 조인으로 바꾸면", size=11, ha="left")
    d.box(75, 17.9, 24, 3.4, P["gray"], lw=1.2)
    d.text(87, 19.5, "주문 100만 건의 번호", size=9.5, color=P["dim"])
    d.arrow(87, 17.5, 87, 12.3, lw=1.8)
    badge(d, 87, 15.4, 1)
    d.box(75, 4.4, 24, 7.4, P["chip"], ec=P["accent"], lw=1.8)
    d.text(87, 8.1, "주문한 회원의 번호\n27만 개", size=10)
    for name, y, to in zip(MEMBERS, YS, (10.6, 8.6, 5.8)):
        d.box(56, y - 1.7, 11, 3.4, P["blue"], lw=1.2)
        d.text(61.5, y - 0.1, name, size=10)
        d.arrow(67.4, y, 74.7, to, lw=1.6)
    badge(d, 70.6, 17.6, 2)


diagram("21-scan-vs-lookup", draw, w=10, h=2.75, xmax=100, ymax=27.5)
