"""17장: 튜닝 순서 (찾기 → 실행 계획 → 원인 → 고치기 → 다시 재기 → 목표 달성?) (원본 mermaid 대체)."""
from matplotlib.patches import Polygon

from _common import diagram


def diamond(d, cx, cy, hw, hh, fc):
    d.ax.add_patch(Polygon([(cx - hw, cy), (cx, cy + hh), (cx + hw, cy), (cx, cy - hh)],
                           closed=True, facecolor=fc, edgecolor=d.P["edge"], linewidth=1.4, zorder=2))


def step(d, x, y, w, h, title, sub, fc):
    d.box(x, y, w, h, fc)
    d.text(x + w / 2, y + h * 0.66, title, size=10.5, weight="bold")
    d.text(x + w / 2, y + h * 0.30, sub, size=8.6, color=d.P["dim"])


def draw(d):
    P = d.P
    A, O = P["accent"], P["orange"]

    step(d, 2, 34, 21, 10, "① 느린 쿼리 찾기", "slow_query_log", P["purple"])
    step(d, 28, 34, 21, 10, "② 실행 계획 보기", "EXPLAIN", P["blue"])

    # ③ 원인 찾기: type 확인과 두 갈래
    d.box(54, 27.5, 39, 20, P["gray"], alpha=0.9)
    d.text(73.5, 44.6, "③ 원인 찾기: type 확인", size=10.5, weight="bold")
    d.box(56, 36, 35, 6, P["brown"])
    d.text(73.5, 39, "ALL / index: 풀 스캔 → 인덱스 추가 검토", size=8.8)
    d.box(56, 29, 35, 6, P["green"])
    d.text(73.5, 32, "range / ref: 인덱스 사용 중 → 쿼리 로직 검토", size=8.8)

    step(d, 98, 34, 20, 10, "④ 고치기", "인덱스 · 쿼리 수정", P["blue"])
    step(d, 98, 6, 20, 12, "⑤ 다시 재기", "EXPLAIN ANALYZE · 시간", P["purple"])

    diamond(d, 72, 12, 12, 6.5, P["chip"])
    d.text(72, 12, "목표 달성?", size=10, weight="bold")
    d.box(28, 7, 21, 10, P["green"])
    d.text(38.5, 12, "완료", size=11, weight="bold")

    d.arrow(23.3, 39, 27.7, 39, color=A)
    d.arrow(49.3, 39, 53.7, 39, color=A)
    d.arrow(93.3, 39, 97.7, 39, color=A)
    d.arrow(108, 33.7, 108, 18.3, color=A)
    d.arrow(97.7, 12, 84.3, 12, color=A)
    d.arrow(59.7, 12, 49.3, 12, color=A)
    d.text(54.5, 14.2, "예", size=9.5, color=A, weight="bold")
    d.arrow(72, 18.8, 40, 33.7, color=O, rad=-0.3)
    d.text(36.5, 24, "아니요", size=9.5, color=O, weight="bold")


diagram("17-tuning-cycle", draw, w=12, h=5.0, xmax=120, ymax=50)
