"""11장 5절 물리적 설계에서 정하는 네 가지: 데이터 타입, 인덱스, 파티셔닝, 반정규화 검토 (light/dark PNG)."""
from _common import diagram

ITEMS = [
    ("데이터 타입", "최소 크기 원칙\n금액은 DECIMAL", "blue"),
    ("인덱스 설계", "조회 기준 컬럼\n복합 인덱스 순서", "green"),
    ("파티셔닝", "범위/해시/목록\n대용량 테이블", "brown"),
    ("반정규화 검토", "JOIN 빈도 분석\n읽기 성능 vs 무결성", "purple"),
]


def draw(d):
    P = d.P
    d.box(38, 26.5, 24, 7.5, P["gray"])
    d.text(50, 30.25, "물리적 설계", size=11, weight="bold")
    bw, gap, x0 = 22.0, 3.0, 2.5
    centers = [x0 + i * (bw + gap) + bw / 2 for i in range(len(ITEMS))]
    d.ax.plot([50, 50], [26.3, 22.5], color=P["edge"], lw=1.6, zorder=3)
    d.ax.plot([centers[0], centers[-1]], [22.5, 22.5], color=P["edge"], lw=1.6,
              zorder=3)
    for i, (title, sub, color) in enumerate(ITEMS):
        x = x0 + i * (bw + gap)
        d.arrow(centers[i], 22.5, centers[i], 19.2, color=P["edge"], lw=1.6)
        d.box(x, 3.5, bw, 15.5, P[color])
        d.text(x + bw / 2, 15.0, title, size=10.5, weight="bold")
        d.text(x + bw / 2, 8.6, sub, size=9.5)


diagram("11-physical-design", draw, w=11, h=3.94, xmax=100, ymax=35.8)
