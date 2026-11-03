"""11장: pg_repack이 테이블을 다시 만드는 순서와 단계별 락 (pg_repack 공식 문서의 7단계를 5칸으로 묶음)."""
from _common import diagram

STEPS = [
    ("1", "로그 테이블과\n트리거를 만든다", "x"),
    ("2", "새 테이블에\n행을 모두 복사", "s"),
    ("3", "새 테이블에\n인덱스를 만든다", "s"),
    ("4", "로그에 쌓인 변경을\n새 테이블에 적용", "s"),
    ("5", "카탈로그에서 맞바꾸고\n옛 테이블을 지운다", "x"),
]


def draw(d):
    P = d.P
    # 위: 서비스 쿼리는 계속 원본 테이블로 들어온다
    d.box(2, 40, 24, 11, P["purple"])
    d.text(14, 47.4, "서비스 쿼리", size=10.5, weight="bold")
    d.text(14, 43.4, "INSERT · UPDATE · DELETE", size=8.6, color=P["dim"])
    d.box(36, 40, 24, 11, P["gray"])
    d.text(48, 47.4, "원본 테이블", size=10.5, weight="bold")
    d.text(48, 43.4, "orders", size=8.8, color=P["dim"])
    d.box(72, 40, 26, 11, P["brown"])
    d.text(85, 47.4, "로그 테이블", size=10.5, weight="bold")
    d.text(85, 43.4, "트리거가 바뀐 행을 적는다", size=8.6, color=P["dim"])
    d.arrow(26.3, 45.5, 35.7, 45.5)
    d.arrow(60.3, 45.5, 71.7, 45.5, color=P["orange"])
    d.text(66, 48.0, "트리거", size=8.6, color=P["orange"])

    # 아래: 단계
    xs = [2, 26, 50, 74, 98]
    for (no, label, lock), x in zip(STEPS, xs):
        d.box(x, 15, 20, 14, P["blue"])
        d.text(x + 10, 25.6, f"단계 {no}", size=9, color=P["dim"])
        d.text(x + 10, 20.4, label, size=9.4, weight="bold")
        if lock == "x":
            d.box(x + 0.5, 5.5, 19, 6, P["bg"], ec=P["orange"], lw=1.6)
            d.text(x + 10, 9.6, "ACCESS EXCLUSIVE", size=8.2, color=P["orange"], weight="bold")
            d.text(x + 10, 6.9, "아주 잠깐", size=8.2, color=P["orange"])
        else:
            d.box(x + 0.5, 5.5, 19, 6, P["bg"], ec=P["accent"], lw=1.2)
            d.text(x + 10, 9.6, "SHARE UPDATE EXCLUSIVE", size=7.6, color=P["accent"])
            d.text(x + 10, 6.9, "읽기·쓰기 계속 가능", size=8.2, color=P["accent"])
    for x in xs[:-1]:
        d.arrow(x + 20.3, 22, x + 23.7, 22)

    # 로그 테이블 → 단계 4
    d.arrow(85, 39.7, 85, 29.3, color=P["orange"], ls="--")
    d.text(86.6, 34.5, "쌓인 변경", size=8.6, color=P["orange"], ha="left")
    d.text(2.5, 2.4, "아래 칸: 그 단계에서 원본 테이블에 거는 락", size=8.6, color=P["dim"], ha="left")


diagram("11-pg-repack-flow", draw, w=12, h=5.6, xmax=120, ymax=56)
