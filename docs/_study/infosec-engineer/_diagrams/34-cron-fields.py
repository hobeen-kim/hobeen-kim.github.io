"""CH34 1절 /etc/crontab 한 줄의 일곱 칸과 쓸 수 있는 값 (light/dark PNG)."""
from _common import fields

fields("34-cron-fields", [
    [("0", 10), ("3", 10), ("*", 10), ("*", 10), ("*", 10), ("root", 18, "accent"), ("/usr/local/bin/backup.sh", 32)],
    [("분\n0~59", 10, "chip"), ("시\n0~23", 10, "chip"), ("일\n1~31", 10, "chip"), ("월\n1~12", 10, "chip"),
     ("요일\n0~7", 10, "chip"), ("사용자\n(시스템의 표에만)", 18, "chip"), ("명령", 32, "chip")],
], bits=100, w=11, size=11.5, ruler=False, tall={1: 1.25})
