"""농사 비서의 안쪽: 물음 하나가 글 한 덩어리가 되어 모델에 갔다가 돌아오는 길 (light/dark PNG).

20-attack-map이 이 그림을 바탕으로 덧그린다. 상자의 자리는 BOX에 있다.
"""
from _common import diagram

SIZE = dict(w=11.6, h=5.7, ymax=49)

# 이름: (왼쪽, 아래, 폭, 높이, 색, 글자)
BOX = {
    "minji": (1.5, 25.6, 13.5, 7.4, "gray", "농장주 민지"),
    "system": (34.5, 34.4, 23, 5.2, "blue", "시스템 지시"),
    "found": (34.5, 28.2, 23, 5.2, "green", "찾은 작업 기록"),
    "question": (34.5, 22.0, 23, 5.2, "gray", "민지의 물음"),
    "model": (80, 23.6, 18.5, 11.4, "chip", "모델\n(바깥 회사의 API)"),
    "data": (31, 1.6, 30, 7.4, "green", "작업 기록과 일정\n(새싹농장 API)"),
}
ASSISTANT = (30, 18.4, 32, 29.0)   # 농사 비서의 테두리


def put(d, key):
    x, y, w, h, color, label = BOX[key]
    d.box(x, y, w, h, d.P[color])
    d.text(x + w / 2, y + h / 2, label, size=11.2)


def draw(d, steps=True):
    P = d.P
    x, y, w, h = ASSISTANT
    d.box(x, y, w, h, P["bg"], ec=P["edge"], lw=1.8, r=0.04)
    d.text(x + w / 2, y + h - 2.6, "농사 비서", size=12, weight="bold")
    d.text(x + w / 2, y + h - 5.9, "모델에 보낼 글을 모은다", size=9.6, color=P["dim"])
    for key in BOX:
        put(d, key)

    line = None if steps else P["dim"]
    d.arrow(15.6, 30.8, 29.4, 30.8, color=line)
    d.arrow(29.4, 27.6, 15.6, 27.6, color=line, ls="--")
    d.arrow(62.6, 31.0, 79.4, 31.0, color=line)
    d.arrow(79.4, 27.6, 62.6, 27.6, color=line, ls="--")
    d.arrow(40, 17.8, 40, 9.6, color=line)
    d.arrow(52, 17.8, 52, 9.6, color=line)
    if not steps:
        return

    def label(x, y, s, ha="center"):
        d.text(x, y, s, size=10.4, ha=ha)

    label(22.5, 32.8, "1 묻는다")
    label(22.5, 25.6, "6 답한다")
    label(71, 33.0, "3 글을 보낸다")
    label(71, 25.6, "4 이어 쓴 글을 받는다")
    label(39, 13.7, "2 기록을 찾는다", ha="right")
    label(53, 13.7, "5 도구로 일정을 등록한다", ha="left")


if __name__ == "__main__":
    diagram("20-assistant-structure", draw, **SIZE)
