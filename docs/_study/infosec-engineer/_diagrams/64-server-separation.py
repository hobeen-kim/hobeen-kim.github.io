"""CH64 3절 서버 기반 망분리의 두 방식. 서버로 옮긴 것이 인터넷인가 업무인가 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 44


def draw(d):
    P = d.P
    for x, name in ((1, "인터넷망 가상화"), (51.5, "업무망 가상화")):
        d.box(x, 1.2, 47.5, 41.4, P["chip"])
        d.text(x + 2, 39.8, name, size=SIZE + 0.5, color=P["dim"], ha="left")

    # 인터넷망 가상화: 웹이 서버에서 돈다
    d.box(3, 12, 14.5, 10, P["gray"])
    d.text(10.25, 17, "내 PC\n업무 프로그램", size=SIZE)
    d.box(31, 22, 15.5, 9, P["blue"])
    d.text(38.75, 26.5, "서버의 가상 PC\n웹 브라우저", size=SIZE)
    d.box(31, 35.4, 15.5, 5.4, P["bg"])
    d.text(38.75, 38.1, "인터넷", size=SIZE)
    d.box(31, 4, 15.5, 8, P["green"])
    d.text(38.75, 8, "업무 서버", size=SIZE)
    d.arrow(38.75, 31.2, 38.75, 35.2, color=P["orange"])
    d.path([(10.25, 22.2), (10.25, 26.5), (30.8, 26.5)], ls="--")
    d.text(20.5, 28.4, "화면과 입력만", size=SIZE - 0.5)
    d.path([(10.25, 11.8), (10.25, 8), (30.8, 8)])
    d.text(20.5, 9.9, "업무 자료", size=SIZE - 0.5)
    d.text(38.75, 19.6, "감염돼도 여기서 그친다", size=SIZE - 0.5, color=P["orange"])

    # 업무망 가상화: 업무가 서버에서 돈다
    d.box(53.5, 22, 14.5, 10, P["gray"])
    d.text(60.75, 27, "내 PC\n웹 브라우저", size=SIZE)
    d.box(81.5, 16, 15.5, 9, P["blue"])
    d.text(89.25, 20.5, "서버의 가상 PC\n업무 프로그램", size=SIZE)
    d.box(81.5, 35.4, 15.5, 5.4, P["bg"])
    d.text(89.25, 38.1, "인터넷", size=SIZE)
    d.box(81.5, 4, 15.5, 6.6, P["green"])
    d.text(89.25, 7.3, "업무 서버", size=SIZE)
    d.path([(66, 32.2), (66, 38.1), (81.3, 38.1)], color=P["orange"])
    d.path([(60.75, 21.8), (60.75, 18.4), (81.3, 18.4)], ls="--")
    d.text(71, 20.3, "화면과 입력만", size=SIZE - 0.5)
    d.arrow(89.25, 15.8, 89.25, 10.8)
    d.text(80, 7.3, "자료가 서버에 모인다", size=SIZE - 0.5, color=P["accent"], ha="right")


diagram("64-server-separation", draw, w=11.4, h=YMAX * 0.108, ymax=YMAX)
