"""37장 1절: 벽에 붙인 종이 석 장. 한 장이 한 해이고, 색은 4장의 지도처럼 1장의 세 걸음을 나타낸다.

온실의 서류는 2025년과 2026년 지침의 차례(전해 3~8월 컨설팅과 신청, 9~10월 예비 선정, 12월 의사 확인, 이듬해 1월 확정)를 따른다.
"""
import datetime as dt

from _common import diagram, plt

LEFT, RIGHT = 13.0, 99.3
BH, STEP = 3.3, 4.0                            # 막대의 높이, 줄 사이


def at(month, day):
    return LEFT + (RIGHT - LEFT) * (dt.date(2027, month, day) - dt.date(2027, 1, 1)).days / 364


# 줄마다 (시작, 끝, 색, 이름, 이름을 놓을 자리). 자리는 in(막대 안), right, left
GATE, TICKET = ((6, 1), (9, 15)), ((10, 1), (10, 31))
YEARS = (
    ("첫 해", "재고 적는다", (
        ("온실", ((((1, 1), (5, 31)), "blue", "동마다 딴 무게와 시간 적기", "in"), (((12, 1), (12, 31)), "blue", "적기", "in"))),
        ("", ((((1, 1), (2, 24)), "brown", "여유 폭, 경보기", "in"), (((3, 1), (8, 31)), "gray", "컨설팅과 신청서", "in"),
              (((9, 1), (10, 31)), "gray", "예비 선정", "in"), (((12, 1), (12, 31)), "purple", "할지 정함", "in"))),
        ("앞들 논", ((GATE, "blue", "물꼬 걸음 세기, 계측기 둘", "in"), (TICKET, "blue", "논마다 달기", "in"))),
        ("", ((((7, 14), (7, 27)), "brown", "1번 논 모퉁이에 이삭거름 건너뛰기", "right"),)),
        ("언덕 밭", ((((8, 1), (9, 15)), "blue", "물 장부", "in"),)),
    )),
    ("둘째 해", "작게 들여 본다", (
        ("온실", ((((1, 1), (5, 31)), "blue", "동마다 딴 무게와 시간 적기", "in"), (((12, 1), (12, 31)), "blue", "견주기", "in"))),
        ("", ((((1, 1), (1, 31)), "gray", "확정", "in"), (((6, 10), (8, 31)), "brown", "2동에만 제어기 달기", "in"))),
        ("앞들 논", ((((1, 20), (2, 24)), "gray", "저탄소 신청", "in"), (GATE, "blue", "계측기 여덟 개 더", "in"), (TICKET, "blue", "논마다 달기", "in"))),
        ("", ((((7, 14), (7, 27)), "brown", "모퉁이 건너뛰기", "right"),)),
        ("언덕 밭", ((((6, 16), (6, 24)), "brown", "자동조향 트랙터 하루 빌리기", "left"), (((8, 1), (9, 15)), "blue", "물 장부", "in"))),
    )),
    ("셋째 해", "자리마다 다르게", (
        ("온실", ((((1, 1), (5, 31)), "blue", "2동을 양옆 동과 견주기", "in"), (((12, 1), (12, 31)), "purple", "다음 계획", "in"))),
        ("", ((((6, 1), (6, 30)), "purple", "더 달지 정함", "in"), (((7, 4), (8, 31)), "gray", "신청서", "in"))),
        ("앞들 논", ((((5, 1), (7, 11)), "blue", "기준 줄 두기", "in"), (TICKET, "blue", "논마다 달기", "in"))),
        ("", ((((7, 14), (7, 27)), "brown", "이삭거름을 논마다 다르게, 6번 논은 건너뛰기", "right"),)),
        ("언덕 밭", ((((6, 16), (6, 24)), "brown", "자동조향 트랙터 하루 빌리기", "left"), (((8, 1), (9, 15)), "blue", "물 장부", "in"))),
    )),
)
TOP = 72.6
GAP = 2.4                                      # 해와 해 사이


def draw(d):
    P, ax = d.P, d.ax
    for m in range(1, 13):
        x, nxt = at(m, 1), at(m + 1, 1) if m < 12 else RIGHT
        d.text((x + nxt) / 2, TOP + 2.0, f"{m}월", size=10.5, color=P["dim"])
    y = TOP
    for year, theme, lanes in YEARS:
        height = STEP * len(lanes) + 1.0
        ax.add_patch(plt.Rectangle((0.6, y - height), RIGHT - 0.2, height, facecolor=P["chip"], edgecolor=P["edge"], lw=1.0, zorder=0))
        for m in range(2, 13):
            ax.plot([at(m, 1)] * 2, [y - height, y], color=P["edge"], lw=0.5, alpha=0.35, zorder=1)
        d.text(3.9, y - height / 2 + 1.6, year, size=13, weight="bold")
        d.text(3.9, y - height / 2 - 1.6, theme.replace(" ", "\n", 1), size=9, color=P["dim"])
        row = y - 0.9
        for place, bars in lanes:
            row -= STEP
            if place:
                span = 2 if place != "언덕 밭" else 1
                d.text(LEFT - 0.9, row + BH / 2 - (STEP / 2 if span == 2 else 0) + 0.35, place, size=10, ha="right")
            for (start, end), color, name, where in bars:
                x0, x1 = at(*start), at(*end)
                decide = color == "purple"
                ax.add_patch(plt.Rectangle((x0, row + 0.35), x1 - x0, BH, facecolor=P[color],
                                           edgecolor=P["accent"] if decide else P["edge"], lw=2.2 if decide else 0.9, zorder=3))
                x, ha = {"in": ((x0 + x1) / 2, "center"), "right": (x1 + 0.8, "left"), "left": (x0 - 0.8, "right")}[where]
                ax.text(x, row + 0.35 + BH / 2 - 0.05, name, fontsize=9.8, color=P["text"], ha=ha, va="center", zorder=5,
                        bbox=None if where == "in" else dict(boxstyle="square,pad=0.15", fc=P["chip"], ec="none"))
        y -= height + GAP

    x = LEFT
    for color, label in (("blue", "재고 적기"), ("brown", "움직이기"), ("gray", "보조 사업의 서류"), ("purple", "적은 것을 펴고 정하는 날")):
        ax.add_patch(plt.Rectangle((x, 0.7), 2.6, 1.7, facecolor=P[color], edgecolor=P["accent"] if color == "purple" else P["edge"],
                                   lw=2.2 if color == "purple" else 0.9))
        d.text(x + 3.4, 1.5, label, size=10, color=P["dim"], ha="left")
        x += 6.2 + len(label) * 1.32
    print("맨 아래", round(y + GAP, 1))


diagram("37-three-years", draw, w=11, h=8.35, xmax=100, ymax=76.4)
