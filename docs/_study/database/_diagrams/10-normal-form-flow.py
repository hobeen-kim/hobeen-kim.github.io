"""10장 4절 정규형 판별 흐름: 네 가지 질문을 차례로 던져 어느 정규형을 어기는지 찾는다 (light/dark PNG)."""
from _common import diagram

QUESTIONS = [
    "한 칸에 값이\n여러 개 있는가?",
    "기본 키의 일부에만\n종속되는 컬럼이\n있는가?",
    "기본 키가 아닌 컬럼이\n기본 키가 아닌 다른\n컬럼에 종속되는가?",
    "후보 키가 아닌\n결정자가 있는가?",
]
FIXES = [
    "1NF 위반\n여러 값을 행으로 분리",
    "2NF 위반\n부분 종속 컬럼 분리",
    "3NF 위반\n이행 종속 컬럼 분리",
    "BCNF 위반\n결정자 기준으로 분리",
]


def draw(d):
    P = d.P
    qy, qh = 17.0, 10.5
    fy, fh = 1.5, 8.0
    qw, gap = 16.5, 4.2
    # 시작
    d.box(0.8, qy + 1.8, 8.4, qh - 3.6, P["gray"])
    d.text(5.0, qy + qh / 2, "테이블", size=10.5, weight="bold")
    x = 9.2 + gap
    prev_right = 9.2
    for q, fix in zip(QUESTIONS, FIXES):
        d.arrow(prev_right + 0.3, qy + qh / 2, x - 0.3, qy + qh / 2,
                color=P["accent"])
        if prev_right > 9.2:
            d.text((prev_right + x) / 2, qy + qh / 2 + 1.6, "아니오", size=8.5,
                   color=P["accent"])
        d.box(x, qy, qw, qh, P["blue"])
        d.text(x + qw / 2, qy + qh / 2, q, size=10)
        d.box(x, fy, qw, fh, P["brown"], ec=P["orange"])
        d.text(x + qw / 2, fy + fh / 2, fix, size=10)
        d.arrow(x + qw / 2, qy - 0.3, x + qw / 2, fy + fh + 0.3,
                color=P["orange"])
        d.text(x + qw / 2 + 1.6, (qy + fy + fh) / 2, "예", size=9,
               color=P["orange"], ha="left", weight="bold")
        prev_right = x + qw
        x += qw + gap
    d.arrow(prev_right + 0.3, qy + qh / 2, x - 0.3, qy + qh / 2, color=P["accent"])
    d.text((prev_right + x) / 2, qy + qh / 2 + 1.6, "아니오", size=8.5,
           color=P["accent"])
    d.box(x, qy + 1.8, 8.6, qh - 3.6, P["green"], ec=P["accent"])
    d.text(x + 4.3, qy + qh / 2, "BCNF\n만족", size=10.5, weight="bold")


diagram("10-normal-form-flow", draw, w=12.6, h=3.5, xmax=105, ymax=29.2)
