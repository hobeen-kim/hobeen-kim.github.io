"""11장 1절 데이터베이스 설계 4단계: 단계마다 무엇을 만들고, 수강 신청 예에서는 무엇이 나오는지 (light/dark PNG)."""
from _common import diagram

STAGES = [
    ("1단계", "요구사항 분석", "요구사항 명세서", "학생은 여러 강좌를\n수강 신청한다"),
    ("2단계", "개념적 설계\n(ERD)", "ERD", "학생, 강좌, 교수\n수강, 담당 관계"),
    ("3단계", "논리적 설계\n(릴레이션 변환)", "릴레이션 스키마", "enrollment(student_id,\ncourse_id, grade)"),
    ("4단계", "물리적 설계\n(인덱스, 파티셔닝)", "DDL 스크립트", "CREATE TABLE\nINT, VARCHAR, INDEX"),
]


def draw(d):
    P = d.P
    bw, gap, x0 = 21.0, 4.0, 2.0
    fills = [P["gray"], P["blue"], P["purple"], P["green"]]
    for i, (step, name, out, ex) in enumerate(STAGES):
        x = x0 + i * (bw + gap)
        d.box(x, 20.5, bw, 11.5, fills[i])
        d.text(x + bw / 2, 29.8, step, size=9, color=P["dim"])
        d.text(x + bw / 2, 25.2, name, size=10.5, weight="bold")
        d.box(x + 1.0, 1.5, bw - 2.0, 13.5, P["chip"], lw=1.0)
        d.text(x + bw / 2, 11.8, out, size=10, weight="bold")
        d.text(x + bw / 2, 6.0, ex, size=8.8, color=P["dim"])
        d.arrow(x + bw / 2, 20.2, x + bw / 2, 15.3, color=P["dim"], lw=1.3)
        if i < 3:
            d.arrow(x + bw + 0.3, 26.25, x + bw + gap - 0.3, 26.25,
                    color=P["accent"], lw=2.0)


diagram("11-design-stages", draw, w=12, h=4.0, xmax=100, ymax=33.3)
