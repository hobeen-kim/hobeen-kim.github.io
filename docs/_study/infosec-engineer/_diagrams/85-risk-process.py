"""CH85 1절 위험 관리의 과정: 하는 일 일곱 가지와 KISA 가이드, ISO/IEC 27005의 이름 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 36
LEFT, W, GAP = 13.4, 10.2, 2.3
TASKS = ["계획\n세우기", "자산\n적기", "위협과\n취약점 찾기", "크기\n재기", "기준과\n견주기", "대책\n고르기", "이행 계획\n세우기"]
HERE = (1, 2)  # 이 장에서 하는 일
# (이름, 처음 칸, 마지막 칸)
KISA = [("전략과 계획", 0, 0), ("위험 분석", 1, 3), ("위험 평가", 4, 4), ("대책 선정", 5, 5), ("이행 계획", 6, 6)]
ISO = [("상황 정하기", 0, 0), ("위험 식별", 1, 2), ("위험 분석", 3, 3), ("위험 평가", 4, 4), ("위험 처리", 5, 6)]


def draw(d):
    P = d.P

    def x(i):
        return LEFT + i * (W + GAP)

    def spans(items, y, color):
        for name, a, b in items:
            d.box(x(a), y, x(b) + W - x(a), 5.0, P[color], r=0.02)
            d.text((x(a) + x(b) + W) / 2, y + 2.5, name, size=SIZE)

    d.text(1.0, 31.5, "KISA 가이드", size=SIZE, weight="bold", ha="left")
    spans(KISA, 29.0, "purple")
    d.text(1.0, 21.4, "하는 일", size=SIZE, weight="bold", ha="left")
    for i, task in enumerate(TASKS):
        here = i in HERE
        d.box(x(i), 17.4, W, 8.0, P["blue"], ec=P["accent"] if here else None, lw=2.4 if here else 1.4)
        d.text(x(i) + W / 2, 21.4, task, size=SIZE)
        if i:
            d.arrow(x(i) - GAP - 0.35, 21.4, x(i) + 0.35, 21.4, color=P["dim"], lw=1.4)
    d.text(1.0, 11.3, "ISO/IEC\n27005", size=SIZE, weight="bold", ha="left")
    spans(ISO, 8.8, "gray")

    # 해마다 처음으로 돌아간다
    first, last = x(0) + W / 2, x(6) + W / 2
    d.path([(last, 8.4), (last, 3.0), (first, 3.0), (first, 8.4)])
    d.ax.text((first + last) / 2, 3.0, "해마다 한 번 이상, 크게 바뀌면 그때도", fontsize=SIZE, color=P["text"], ha="center",
              va="center", zorder=6, bbox=dict(boxstyle="square,pad=0.35", fc=P["bg"], ec="none"))


diagram("85-risk-process", draw, w=10.4, h=YMAX * 0.108, ymax=YMAX)
