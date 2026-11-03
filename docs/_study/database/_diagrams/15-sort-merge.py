"""15장: Sort-Merge Join. 양쪽을 조인 키로 정렬한 뒤 두 포인터로 나란히 훑는다 (light/dark PNG)."""
from _common import diagram

CH = 3.6  # 칸 크기


def chips(d, x, y, values, fc):
    for i, v in enumerate(values):
        d.box(x + i * (CH + 0.6), y, CH, CH, fc, lw=0.9, r=0.006)
        d.text(x + i * (CH + 0.6) + CH / 2, y + CH / 2, str(v), size=10)


def draw(d):
    P = d.P
    # 1단계: 정렬
    d.text(2, 47.5, "1단계 정렬", size=10.5, color=P["accent"], ha="left")
    # employees
    d.text(2, 40.6, "employees.dept_id", size=9.5, ha="left", color=P["dim"])
    chips(d, 2, 34.5, [7, 1, 9, 3, 5], P["chip"])
    d.arrow(23.5, 36.3, 28.5, 36.3)
    d.text(26, 39.3, "O(N log N)", size=8.8, color=P["accent"])
    chips(d, 29, 34.5, [1, 3, 5, 7, 9], P["blue"])
    # departments
    d.text(2, 18.6, "departments.id", size=9.5, ha="left", color=P["dim"])
    chips(d, 2, 12.5, [5, 2, 9, 1, 7, 3], P["chip"])
    d.arrow(27.7, 14.3, 31.5, 14.3)
    d.text(29.6, 17.3, "O(M log M)", size=8.8, color=P["accent"])
    chips(d, 32, 12.5, [1, 2, 3, 5, 7, 9], P["brown"])

    # 2단계: 병합
    d.box(60, 2, 28, 47, P["gray"], lw=1.0)
    d.text(74, 46.3, "2단계 병합  O(N + M)", size=10.5, color=P["accent"])
    ax_a, ax_b = 64.5, 79.5
    d.text(ax_a + CH / 2, 41.6, "A", size=11, color=P["orange"], weight="bold")
    d.text(ax_b + CH / 2, 41.6, "B", size=11, color=P["orange"], weight="bold")
    ys = {1: 35, 2: 29.5, 3: 24, 5: 18.5, 7: 13, 9: 7.5}
    for v in (1, 3, 5, 7, 9):
        d.box(ax_a, ys[v], CH, CH, P["blue"], lw=0.9, r=0.006)
        d.text(ax_a + CH / 2, ys[v] + CH / 2, str(v), size=10)
    for v in (1, 2, 3, 5, 7, 9):
        hit = v != 2
        d.box(ax_b, ys[v], CH, CH, P["brown"] if hit else P["chip"], lw=0.9, r=0.006)
        d.text(ax_b + CH / 2, ys[v] + CH / 2, str(v), size=10,
               color=P["text"] if hit else P["dim"])
        if hit:
            d.ax.plot([ax_a + CH, ax_b], [ys[v] + CH / 2] * 2, color=P["accent"], lw=2.0, zorder=3)
    d.text(72, 31.3, "2 < 3 → B만 전진", size=8.6, color=P["dim"])
    # 포인터는 앞으로만
    d.arrow(62.4, 39.5, 62.4, 8, color=P["orange"], lw=1.4)
    d.arrow(86, 39.5, 86, 8, color=P["orange"], lw=1.4)

    # 정렬된 입력이 병합으로
    d.arrow(51, 36.3, 59.6, 36.3, color=P["edge"], lw=1.4)
    d.arrow(57.6, 14.3, 59.6, 14.3, color=P["edge"], lw=1.4)

    # 결과
    d.box(90, 19, 9.5, 11, P["green"])
    d.text(94.75, 24.5, "결과\n5행", size=10)
    d.arrow(88.3, 24.5, 89.7, 24.5)


diagram("15-sort-merge", draw, w=12, h=6, xmax=100, ymax=50)
