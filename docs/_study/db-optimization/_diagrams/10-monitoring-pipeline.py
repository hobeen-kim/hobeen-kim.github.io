"""10장: DB → Exporter → Prometheus → Grafana / Alertmanager → Slack, PagerDuty."""
from _common import diagram


def draw(d):
    P = d.P
    rows = [("PostgreSQL", "postgres_exporter", ":9187", 33),
            ("MySQL", "mysqld_exporter", ":9104", 19),
            ("Redis", "redis_exporter", ":9121", 5)]
    for db, exp, port, y in rows:
        d.box(2, y, 14, 8, P["blue"])
        d.text(9, y + 4, db, size=10.5, weight="bold")
        d.box(22, y, 21, 8, P["green"])
        d.text(32.5, y + 5.2, exp, size=10)
        d.text(32.5, y + 2.3, port + "/metrics", size=9, color=P["dim"])
        d.arrow(21.8, y + 4, 16.2, y + 4, color=P["dim"], lw=1.4)
        d.arrow(43.2, y + 4, 51.8, 23 + (y - 19) * 0.25, color=P["accent"], lw=1.6)
    d.text(19, 43.3, "상태 조회", size=9, color=P["dim"])
    d.text(47.5, 43.3, "스크레이프", size=9, color=P["accent"])

    # Prometheus
    d.box(52, 16, 16, 14, P["purple"])
    d.text(60, 25.6, "Prometheus", size=11, weight="bold")
    d.text(60, 21.0, "주기적으로 가져가\n시계열로 저장", size=9)

    # Grafana, Alertmanager
    d.box(73, 30, 14, 9, P["gray"])
    d.text(80, 34.5, "Grafana", size=10.5, weight="bold")
    d.box(73, 7, 14, 9, P["gray"])
    d.text(80, 11.5, "Alertmanager", size=10.5, weight="bold")
    d.arrow(68.2, 27, 72.8, 33, color=P["accent"], lw=1.6)
    d.text(68.6, 32.6, "PromQL 쿼리", size=9, color=P["accent"], ha="right")
    d.arrow(68.2, 19, 72.8, 12, color=P["orange"], lw=1.6)
    d.text(68.6, 13.0, "알림 규칙 발화", size=9, color=P["orange"], ha="right")

    d.box(90, 30, 9, 9, P["chip"])
    d.text(94.5, 34.5, "대시보드", size=9.5)
    d.box(90, 7, 9, 9, P["chip"])
    d.text(94.5, 11.5, "Slack\nPagerDuty", size=9.2)
    d.arrow(87.2, 34.5, 89.8, 34.5, color=P["dim"], lw=1.4)
    d.arrow(87.2, 11.5, 89.8, 11.5, color=P["orange"], lw=1.4)


diagram("10-monitoring-pipeline", draw, w=12, h=5.4, xmax=100, ymax=45)
