"""16장: 쓰기 쿼리 하나가 테이블과 모든 인덱스를 갱신하는 흐름 (원본 mermaid 대체)."""
from _common import diagram


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]

    # 쓰기 쿼리
    d.box(2, 16, 19, 10, P["purple"])
    d.text(11.5, 22.6, "쓰기 쿼리", size=11, weight="bold")
    d.text(11.5, 18.8, "INSERT / UPDATE / DELETE", size=8.4, color=P["dim"])

    # 테이블 행 변경
    d.box(28, 16, 19, 10, P["green"])
    d.text(37.5, 22.6, "테이블 행 변경", size=11, weight="bold")
    d.text(37.5, 18.8, "클러스터드 인덱스", size=8.6, color=P["dim"])
    d.arrow(21.3, 21, 27.7, 21, color=A)

    # 인덱스 A, B, C
    ys = [32, 18.5, 5]
    names = ["인덱스 A 갱신", "인덱스 B 갱신", "인덱스 C 갱신"]
    for y, name in zip(ys, names):
        d.box(55, y, 19, 7, P["blue"])
        d.text(64.5, y + 3.5, name, size=10.5, weight="bold")
        d.arrow(47.3, 21, 54.7, y + 3.5, color=A)

    # 디스크 I/O
    d.box(82, 16, 16, 10, P["brown"])
    d.text(90, 21, "디스크 I/O", size=11, weight="bold")
    for y in ys:
        d.arrow(74.3, y + 3.5, 81.7, 21, color=O)


diagram("16-write-cost", draw, w=11, h=4.4, xmax=100, ymax=40)
