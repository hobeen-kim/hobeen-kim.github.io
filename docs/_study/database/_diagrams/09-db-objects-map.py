"""9장 1절 데이터베이스 객체 지도: 테이블을 중심으로 뷰, 인덱스, 트리거, 시퀀스, 프로시저, 함수, 시노님 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    # 데이터베이스(스키마) 영역
    d.box(18, 2, 80, 52, P["bg"], ec=P["edge"], lw=1.4)
    d.text(58, 51.2, "데이터베이스(스키마)", size=10, color=P["dim"])

    # 중심: 테이블
    d.box(48, 21, 20, 10, P["blue"], lw=2.0)
    d.text(58, 27.6, "테이블", size=12, weight="bold")
    d.text(58, 23.8, "employees (실제 데이터)", size=9, color=P["dim"])

    items = [
        # (x, y, w, h, 이름, 설명, 색, 화살표 시작점, 화살표 끝점)
        (22, 38, 22, 9, "뷰", "저장된 SELECT", P["green"], (44, 41), (50, 31.2)),
        (47, 38, 22, 9, "인덱스", "빨리 찾는 색인", P["gray"], (58, 38), (58, 31.2)),
        (72, 38, 23, 9, "트리거", "변경되면 자동 실행", P["brown"], (77, 38), (66, 31.2)),
        (72, 21.5, 23, 9, "시퀀스", "번호표 발급기", P["purple"], (72, 26), (68.2, 26)),
        (22, 21.5, 22, 9, "시노님", "다른 이름(별명)", P["gray"], (44, 26), (47.8, 26)),
        (22, 5, 22, 9, "저장 프로시저", "저장된 SQL 묶음, CALL", P["purple"], (44, 11), (50, 20.8)),
        (72, 5, 23, 9, "사용자 정의 함수", "값 하나 반환, SELECT 안", P["purple"], (72, 11), (66, 20.8)),
    ]
    for x, y, w, h, name, desc, fc, a1, a2 in items:
        d.box(x, y, w, h, fc)
        d.text(x + w / 2, y + h - 3.0, name, size=10.5, weight="bold")
        d.text(x + w / 2, y + 2.5, desc, size=8.8, color=P["dim"])
        d.arrow(a1[0], a1[1], a2[0], a2[1], color=P["edge"], lw=1.2)

    # 바깥: 애플리케이션
    d.box(1, 21, 13, 10, P["chip"])
    d.text(7.5, 27.4, "애플리케이션", size=9.5, weight="bold")
    d.text(7.5, 23.8, "SELECT, CALL", size=8.5, color=P["dim"])
    d.arrow(14.3, 28, 21.7, 41, color=P["accent"], lw=1.5)
    d.arrow(14.3, 24, 21.7, 10, color=P["accent"], lw=1.5)


diagram("09-db-objects-map", draw, w=12, h=6.6, xmax=100, ymax=56)
