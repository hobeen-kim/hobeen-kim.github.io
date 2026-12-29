"""24장 4절: cron 다섯 자리. 분, 시, 일, 월, 요일 (light/dark PNG)."""
from _common import diagram

FIELDS = [
    ("0", "분", "0~59"),
    ("3", "시", "0~23"),
    ("*", "일", "1~31"),
    ("*", "월", "1~12"),
    ("*", "요일", "0~6, 일요일이 0"),
]


def draw(d):
    P = d.P
    for i, (value, name, span) in enumerate(FIELDS):
        x = 2 + i * 19.6
        hot = value != "*"
        d.box(x, 10.5, 17.6, 9, P["purple"] if hot else P["chip"], ec=P["accent"] if hot else None, lw=2.2 if hot else 1.4)
        d.text(x + 8.8, 14.6 if hot else 13.6, value, size=20)
        d.text(x + 8.8, 7, name, size=12)
        d.text(x + 8.8, 3, span, size=10, color=P["dim"])


diagram("24-cron-fields", draw, w=9.5, h=2.1, ymax=21)
