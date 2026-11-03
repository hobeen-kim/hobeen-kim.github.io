"""1장: 슬로우 쿼리 진단 사이클 (수집 → 식별 → EXPLAIN ANALYZE → 원인 파악 → 개선 → 재측정)."""
from _common import diagram


def step(d, x, y, w, h, title, sub, fc):
    d.box(x, y, w, h, fc)
    d.text(x + w / 2, y + h * 0.68, title, size=10.5, weight="bold")
    d.text(x + w / 2, y + h * 0.30, sub, size=8.8, color=d.P["dim"])


def line(d, pts, color, lw=1.4, ls="-"):
    xs, ys = zip(*pts)
    d.ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=3, solid_capstyle="round")


def draw(d):
    P = d.P
    col = [2.0, 27.0, 52.0, 77.0]      # 네 열의 왼쪽 x
    cw = 21.0                          # 열 너비
    cx = [c + cw / 2 for c in col]     # 열 가운데

    # 1행: ① 수집 → ② 식별 → ③ EXPLAIN ANALYZE → ④ 원인 파악
    top_y, top_h = 47.0, 10.0
    tops = [
        ("① 수집", "slow_query_log\npg_stat_statements", P["blue"]),
        ("② 식별", "pt-query-digest\ntotal_exec_time TOP N", P["blue"]),
        ("③ EXPLAIN ANALYZE", "실제 실행 계획 확인", P["blue"]),
        ("④ 원인 파악", "계획에서 원인 찾기", P["purple"]),
    ]
    for i, (t, s, fc) in enumerate(tops):
        step(d, col[i], top_y, cw, top_h, t, s, fc)
        if i < 3:
            d.arrow(col[i] + cw + 0.4, top_y + top_h / 2, col[i + 1] - 0.4, top_y + top_h / 2)

    # 2행: 원인별 해결 (④에서 버스 선으로 갈라진다)
    fix_y, fix_h = 24.0, 11.0
    fixes = [("인덱스 미사용", "인덱스 추가\n쿼리 변경"),
             ("테이블 풀스캔", "복합 인덱스\n파티셔닝"),
             ("N+1 문제", "Fetch Join\nBatch 처리"),
             ("잘못된 조인", "쿼리 리팩토링")]
    bus_y = 41.0
    line(d, [(cx[3], top_y - 0.2), (cx[3], bus_y)], P["accent"])
    line(d, [(cx[0], bus_y), (cx[3], bus_y)], P["accent"])
    for i, (cause, fix) in enumerate(fixes):
        d.box(col[i], fix_y, cw, fix_h, P["brown"])
        d.text(cx[i], fix_y + fix_h * 0.72, cause, size=10, weight="bold")
        d.text(cx[i], fix_y + fix_h * 0.32, fix, size=9)
        d.arrow(cx[i], bus_y, cx[i], fix_y + fix_h + 0.3, color=P["accent"], lw=1.4)

    # 3행: ⑤ 재측정 → 다음 우선순위 쿼리
    re_x, re_y, re_w, re_h = 27.0, 3.0, 21.0, 10.0
    step(d, re_x, re_y, re_w, re_h, "⑤ 재측정", "실행 시간 비교\np95, p99 기준", P["green"])
    for i in range(4):
        d.arrow(cx[i], fix_y - 0.3, re_x + re_w / 2, re_y + re_h + 0.3, color=P["edge"], lw=1.2)

    nx = 77.0
    step(d, nx, re_y, cw, re_h, "다음 우선순위 쿼리", "②의 목록에서 다음 순위", P["gray"])
    d.arrow(re_x + re_w + 0.4, re_y + re_h / 2, nx - 0.4, re_y + re_h / 2)
    d.text((re_x + re_w + nx) / 2, re_y + re_h / 2 + 2.0, "개선 확인", size=9.5, color=P["accent"])

    # 미개선: 재측정 왼쪽으로 나가 바깥을 돌아 ③ 아래로 들어간다
    path_y = 44.3
    line(d, [(re_x - 0.2, re_y + re_h / 2), (0.8, re_y + re_h / 2), (0.8, path_y), (cx[2] - 4.0, path_y)],
         P["orange"], lw=1.5, ls="--")
    d.arrow(cx[2] - 4.0, path_y, cx[2] - 4.0, top_y - 0.3, color=P["orange"], lw=1.5)
    d.text(13.5, re_y + re_h / 2 + 2.0, "미개선이면 ③으로", size=9.5, color=P["orange"])


diagram("01-diagnosis-cycle", draw, w=13, h=7.0, xmax=100, ymax=60)
