"""CH35 2절 프로그램이 rsyslogd에 넘긴 말이 규칙에 따라 파일과 로그 서버로 갈라지는 모습 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 50
ROWS = [
    ("sshd", "authpriv.info", "/var/log/secure"),
    ("su", "auth.notice", "/var/log/messages"),
    ("crond", "cron.info", "/var/log/cron"),
    ("메일 서버", "mail.info", "/var/log/maillog"),
]
TOP, STEP, H = 41.2, 9.6, 7.2


def draw(d):
    P = d.P
    d.box(43, 12.4, 17, 36.0, P["blue"])
    d.text(51.5, 33.6, "rsyslogd", size=SIZE + 1.5, weight="bold")
    d.text(51.5, 27.2, "규칙:\n/etc/rsyslog\n.conf", size=SIZE - 0.5)
    for i, (program, tag, path) in enumerate(ROWS):
        y = TOP - i * STEP
        mid = y + H / 2
        d.box(1, y, 16, H, P["gray"])
        d.text(9, mid, program, size=SIZE)
        d.arrow(17.4, mid, 42.6, mid)
        d.text(30, mid + 2.0, tag, size=SIZE, color=P["accent"])
        d.arrow(60.4, mid, 74.6, mid)
        d.box(75, y, 24, H, P["green"])
        d.text(87, mid, path, size=SIZE)
    d.path([(51.5, 12.0), (51.5, 5.0), (74.6, 5.0)])
    d.text(62.6, 7.2, "*.*  @@", size=SIZE, color=P["accent"])
    d.box(75, 1.2, 24, 7.6, P["blue"], ec=P["accent"], lw=2.2)
    d.text(87, 6.6, "로그 서버 log", size=SIZE)
    d.text(87, 3.4, "192.168.20.30", size=SIZE - 0.5)


diagram("35-syslog-flow", draw, w=10.4, h=5.0, ymax=YMAX)
