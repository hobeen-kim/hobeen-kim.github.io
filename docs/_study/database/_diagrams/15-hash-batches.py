"""15장: 해시 테이블이 메모리를 넘칠 때. 두 입력을 같은 해시로 배치에 나눠 배치끼리 조인한다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram


def dashed(d, x, y, w, h, color):
    d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.6",
                                  linewidth=1.6, edgecolor=color, facecolor="none",
                                  linestyle="--", zorder=1))


def draw(d):
    P = d.P
    xs = [36, 52, 66, 80]
    # 메모리 / 디스크 구역
    dashed(d, 34, 2.5, 14.5, 36, P["accent"])
    d.text(41.25, 40.2, "메모리", size=10, color=P["accent"])
    dashed(d, 50, 2.5, 48.5, 36, P["orange"])
    d.text(74.25, 40.2, "디스크 임시 파일", size=10, color=P["orange"])

    # 빌드 입력
    d.box(2, 23, 20, 10, P["brown"])
    d.text(12, 29.6, "빌드 입력", size=10.5)
    d.text(12, 25.9, "작은 쪽 테이블", size=9, color=P["dim"])
    d.arrow(22.5, 28, 35.5, 28)
    d.text(28.8, 30.2, "hash로 나눔", size=8.8, color=P["dim"])
    for i, x in enumerate(xs):
        d.box(x, 23.5, 11, 9, P["purple"] if i == 0 else P["chip"],
              ec=P["accent"] if i == 0 else None, lw=1.8 if i == 0 else 1.0)
        d.text(x + 5.5, 29.3, f"배치 {i + 1}", size=10)
        d.text(x + 5.5, 25.9, "해시 테이블" if i == 0 else "나중에 처리", size=8.6, color=P["dim"])

    # 프로브 입력
    d.box(2, 5, 20, 10, P["blue"])
    d.text(12, 11.6, "프로브 입력", size=10.5)
    d.text(12, 7.9, "큰 쪽 테이블", size=9, color=P["dim"])
    d.arrow(22.5, 10, 35.5, 10)
    d.text(28.8, 12.2, "같은 hash로 나눔", size=8.8, color=P["dim"])
    for i, x in enumerate(xs):
        d.box(x, 5.5, 11, 9, P["chip"], ec=P["accent"] if i == 0 else None, lw=1.8 if i == 0 else 1.0)
        d.text(x + 5.5, 11.3, f"배치 {i + 1}", size=10)
        d.text(x + 5.5, 7.9, "바로 프로브" if i == 0 else "나중에 처리", size=8.6, color=P["dim"])

    # 같은 번호끼리 조인
    for x in xs:
        d.arrow(x + 5.5, 15, x + 5.5, 23, style="<|-|>", lw=1.4,
                color=P["accent"] if x == xs[0] else P["orange"])
    d.text(64.5, 19, "같은 번호끼리 조인", size=9, color=P["orange"])


diagram("15-hash-batches", draw, w=12, h=4.3, xmax=100, ymax=43)
