"""15장: Hash Join. 작은 테이블로 해시 테이블을 만들고(빌드) 큰 테이블로 짝을 찾는다(프로브) (light/dark PNG)."""
from _common import diagram

BUCKETS = ["버킷 0 | 4 기획부", "버킷 1 | 1 영업부, 5 재무부", "버킷 2 | 2 개발부", "버킷 3 | 3 인사부"]


def draw(d):
    P = d.P
    # 1. 빌드
    d.box(1, 29, 98, 23, P["gray"], lw=0.8)
    d.text(3, 49.6, "1. 빌드(Build): 작은 테이블로 해시 테이블 만들기", size=10, ha="left", color=P["dim"])
    d.box(3, 31, 22, 15.5, P["brown"])
    d.text(14, 43.6, "departments (50행)", size=10)
    for i, s in enumerate(["1 영업부", "2 개발부", "3 인사부  ..."]):
        d.box(5, 38.2 - i * 3.5, 18, 2.8, P["chip"], lw=0.8, r=0.006)
        d.text(14, 39.6 - i * 3.5, s, size=9)
    d.arrow(25.5, 38.5, 29, 38.5)
    d.box(29.5, 36, 11, 5, P["purple"])
    d.text(35, 38.5, "hash(id)", size=10)
    d.arrow(41, 38.5, 44.5, 38.5)

    d.box(45, 30.5, 34, 17.5, P["chip"], ec=P["accent"], lw=1.6)
    d.text(62, 45.8, "해시 테이블 (메모리)", size=10, color=P["accent"])
    rows_y = [41.4, 38.0, 34.6, 31.2]
    for s, y in zip(BUCKETS, rows_y):
        hot = s.startswith("버킷 2")
        d.box(47, y, 30, 2.8, P["blue"] if hot else P["gray"],
              ec=P["accent"] if hot else None, lw=1.8 if hot else 0.8, r=0.006)
        d.text(48.5, y + 1.4, s, size=9, ha="left")

    # 2. 프로브
    d.box(1, 1, 98, 26, P["gray"], lw=0.8)
    d.text(3, 24.6, "2. 프로브(Probe): 큰 테이블을 한 행씩 읽으며 짝 찾기", size=10, ha="left", color=P["dim"])
    d.box(3, 3, 22, 18, P["blue"])
    d.text(14, 18.4, "employees (10만 행)", size=10)
    for i, s in enumerate(["김철수 · dept_id 2", "이영희 · dept_id 1", "박민준 · dept_id 3  ..."]):
        hot = i == 0
        d.box(5, 13 - i * 3.6, 18, 2.9, P["chip"], ec=P["accent"] if hot else None,
              lw=1.8 if hot else 0.8, r=0.006)
        d.text(14, 14.45 - i * 3.6, s, size=9, color=P["text"] if hot else P["dim"])
    d.arrow(23.5, 14.45, 29, 14.45)
    d.box(29.5, 12, 14, 5, P["purple"])
    d.text(36.5, 14.5, "hash(dept_id)", size=10)
    d.arrow(40, 17.3, 46.6, 35.6, lw=2.0)
    d.text(51, 21.5, "버킷 2만 확인", size=9, color=P["accent"])

    d.box(80, 6, 17, 11, P["green"])
    d.text(88.5, 11.5, "매칭 결과\n김철수 · 개발부", size=9.5)
    d.arrow(77.5, 36, 88.5, 17.4, lw=2.0)


diagram("15-hash-join", draw, w=12, h=6.2, xmax=100, ymax=52)
