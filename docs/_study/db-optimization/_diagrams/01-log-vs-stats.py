"""1장: MySQL 슬로우 쿼리 로그(파일 + 사후 분석)와 PostgreSQL pg_stat_statements(메모리 누적 + SQL 조회) 비교."""
from _common import diagram


def lane(d, y, title, steps, arrow_labels, fills):
    P = d.P
    d.text(1.5, y + 10.0, title, size=12, weight="bold", ha="left")
    xs = [1.5, 20.0, 42.5, 66.0, 87.0]
    ws = [14.0, 16.5, 17.5, 16.0, 11.5]
    h = 11.0
    for i, (x, w, (main, sub)) in enumerate(zip(xs, ws, steps)):
        d.box(x, y - h / 2, w, h, fills[i])
        d.text(x + w / 2, y + 1.6, main, size=10.5, weight="bold")
        d.text(x + w / 2, y - 2.4, sub, size=9, color=P["dim"])
        if i < len(xs) - 1:
            x2 = xs[i + 1]
            d.arrow(x + w + 0.4, y, x2 - 0.4, y, color=P["accent"])
            if arrow_labels[i]:
                d.text((x + w + x2) / 2, y + h / 2 + 1.6, arrow_labels[i], size=9, color=P["orange"])


def draw(d):
    P = d.P
    lane(d, 34.0, "MySQL",
         [("애플리케이션", "쿼리를 보낸다"),
          ("MySQL 서버", "long_query_time 비교"),
          ("슬로우 쿼리 로그", "파일에 한 건씩 기록"),
          ("pt-query-digest", "지문으로 묶어 집계"),
          ("리포트", "총 시간 순위")],
         ["", "기준을 넘은 것만", "나중에 읽는다", ""],
         [P["gray"], P["blue"], P["brown"], P["purple"], P["green"]])
    lane(d, 9.0, "PostgreSQL",
         [("애플리케이션", "쿼리를 보낸다"),
          ("PostgreSQL 서버", "실행할 때마다 합산"),
          ("공유 메모리", "지문별 누적 통계"),
          ("SQL로 조회", "FROM pg_stat_statements"),
          ("결과 표", "calls, total_exec_time")],
         ["", "모든 쿼리", "바로 조회", ""],
         [P["gray"], P["blue"], P["brown"], P["purple"], P["green"]])
    # 가운데 구분선
    d.ax.plot([1.5, 98.5], [22.0, 22.0], color=P["edge"], lw=0.8, ls=":")


diagram("01-log-vs-stats", draw, w=13, h=5.0, xmax=100, ymax=46)
