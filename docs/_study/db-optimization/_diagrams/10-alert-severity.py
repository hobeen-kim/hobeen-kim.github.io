"""10장: 긴급도별 알림 경로 (Critical, Warning, Info)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 16, 14, 8, P["gray"])
    d.text(9, 20, "알림 발생", size=10.5, weight="bold")
    d.box(21, 16, 14, 8, P["chip"])
    d.text(28, 20, "긴급도 분류", size=10.5, weight="bold")
    d.arrow(16.2, 20, 20.8, 20, color=P["dim"], lw=1.6)

    rows = [
        (29, "Critical", "즉시 호출 (PagerDuty + SMS)", "5분 이내 응답", P["brown"], P["orange"]),
        (16, "Warning", "업무 시간 내 처리 (Slack 채널)", "1시간 이내 확인", P["purple"], P["violet"]),
        (3, "Info", "대시보드 표시만 (알림 전송 없음)", None, P["chip"], P["edge"]),
    ]
    for y, sev, action, sla, fc, ec in rows:
        d.box(42, y, 30, 8, fc, ec=ec, lw=1.8)
        d.text(57, y + 5.4, sev, size=10.5, weight="bold")
        d.text(57, y + 2.4, action, size=9.4)
        d.arrow(35.2, 20, 41.8, y + 4, color=ec, lw=1.6)
        if sla:
            d.box(78, y, 18, 8, P["chip"], ec=ec, lw=1.4)
            d.text(87, y + 4, sla, size=10)
            d.arrow(72.2, y + 4, 77.8, y + 4, color=ec, lw=1.6)


diagram("10-alert-severity", draw, w=12, h=4.8, xmax=100, ymax=40)
