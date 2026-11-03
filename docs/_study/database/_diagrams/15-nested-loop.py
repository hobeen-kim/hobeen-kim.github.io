"""15장: Nested Loop Join. 바깥 테이블의 한 행마다 안쪽 테이블을 훑는다 (light/dark PNG)."""
from _common import diagram

OUTER = ["김철수 · dept_id 2", "이영희 · dept_id 1", "박민준 · dept_id 3", "최지아 · dept_id 5"]
INNER = ["id 1 · 영업부", "id 2 · 개발부", "id 3 · 인사부", "id 4 · 기획부", "id 5 · 재무부"]


def draw(d):
    P = d.P
    # 바깥 테이블
    d.box(12, 36, 26, 5, P["blue"])
    d.text(25, 38.5, "employees (바깥 · 드라이빙)", size=10)
    for i, s in enumerate(OUTER):
        y = 30 - i * 5
        hot = i == 0
        d.box(12, y, 26, 4, P["chip"], ec=P["accent"] if hot else None, lw=2.0 if hot else 1.0)
        d.text(25, y + 2, s, size=9.5, color=P["text"] if hot else P["dim"])
    d.text(25, 12.2, "... (10행)", size=9.5, color=P["dim"])
    # 다음 행으로
    d.arrow(11.5, 32, 11.5, 27, rad=0.7, color=P["orange"], lw=1.5)
    d.text(6, 29.5, "다음 행", size=9, color=P["orange"])

    # 안쪽 테이블
    d.box(62, 36, 26, 5, P["brown"])
    d.text(75, 38.5, "departments (안쪽 · 드리븐)", size=10)
    for i, s in enumerate(INNER):
        y = 30 - i * 5
        hot = i == 1
        d.box(62, y, 26, 4, P["chip"], ec=P["accent"] if hot else None, lw=2.0 if hot else 1.0)
        d.text(75, y + 2, s, size=9.5, color=P["text"] if hot else P["dim"])
        if hot:
            d.arrow(38.5, 32, 61.5, y + 2, lw=2.0)
        else:
            d.arrow(38.5, 32, 61.5, y + 2, color=P["edge"], lw=1.0, ls="--")
    d.text(50, 35.2, "한 행마다 5번 비교", size=9.5, color=P["dim"])
    d.text(93.5, 27, "같음\n→ 결과", size=9, color=P["accent"])

    d.text(50, 4.5, "바깥 10행 × 안쪽 5행 = 비교 50번", size=11, color=P["accent"])


diagram("15-nested-loop", draw, w=12, h=5.2, xmax=100, ymax=44)
