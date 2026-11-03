"""16장: 복합 인덱스 (last_name, first_name)의 정렬 모습과 세 가지 조건이 찾는 위치 (전화번호부 비유)."""
from _common import diagram

GROUPS = ["강", "김", "박"]
NAMES = ["건우", "도윤", "민서", "민준", "서연"]


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]
    gx = [6, 40, 74]          # 그룹 박스 왼쪽 x
    gw = 28
    top = 46                  # 첫 칸 위쪽 y
    ch = 5.2                  # 칸 높이
    gap = 1.0

    for gi, (x, last) in enumerate(zip(gx, GROUPS)):
        hl_group = last == "김"
        d.box(x - 1.5, top - len(NAMES) * (ch + gap) - 1.2, gw + 3, len(NAMES) * (ch + gap) + 8.4,
              P["gray"], ec=A if hl_group else None, lw=2.4 if hl_group else 1.2, alpha=0.85)
        d.text(x + gw / 2, top + 3.6, f"성 = {last}", size=10.5, weight="bold",
               color=A if hl_group else P["text"])
        for ni, first in enumerate(NAMES):
            y = top - (ni + 1) * (ch + gap) + gap
            target = first == "민준"
            both = hl_group and target
            ec = A if both else (O if target else None)
            d.box(x, y, gw, ch, P["blue"] if hl_group else P["chip"], ec=ec,
                  lw=2.6 if target else 1.0)
            d.text(x + gw / 2, y + ch / 2, f"{last} {first}", size=10,
                   weight="bold" if target else "normal",
                   color=A if both else (O if target else P["text"]))

    # 성 순서 화살표
    d.arrow(34.8, 49.5, 39.2, 49.5, color=P["dim"], lw=1.3)
    d.arrow(68.8, 49.5, 73.2, 49.5, color=P["dim"], lw=1.3)

    # 아래 설명 라벨 (조건별)
    d.text(54, 7.5, "WHERE last_name = '김'  :  한 구간에 모여 있다", size=9.6, color=A, weight="bold")
    d.text(54, 4.2, "WHERE last_name = '김' AND first_name = '민준'  :  그 구간 안의 한 칸", size=9.6,
           color=A)
    d.text(54, 0.9, "WHERE first_name = '민준'  :  성마다 흩어져 있다", size=9.6, color=O, weight="bold")


diagram("16-phonebook", draw, w=10.5, h=6.2, xmax=108, ymax=54)
