"""CH48 3절 접근 목록 110을 세 패킷이 위에서부터 지나가는 모습 (light/dark PNG)."""
from _common import diagram

LINES = [
    ("permit tcp", "거래처에서 ftp의 21번으로"),
    ("deny tcp ... log", "누구든 ftp의 21번으로"),
    ("permit ip any any", "나머지 모두"),
    ("(적혀 있지 않은 줄)", "모두 거부"),
]
LANES = [
    ("거래처 198.51.100.166\nftp의 21번으로", ["맞음: 허용"], "ok"),
    ("공격자 198.51.100.23\nftp의 21번으로", ["다름", "맞음: 거부, 기록"], "no"),
    ("공격자 198.51.100.23\nweb의 443번으로", ["다름", "다름", "맞음: 허용"], "ok"),
]


def draw(d):
    P = d.P
    top, step, h = 28.6, 8.6, 6.2
    for i, (rule, meaning) in enumerate(LINES):
        y = top - i * step
        last = i == len(LINES) - 1
        d.box(1, y, 34, h, P["chip"] if last else P["purple"])
        d.text(18, y + h / 2 + 1.35, rule, size=11, color=P["dim"] if last else P["text"])
        d.text(18, y + h / 2 - 1.45, meaning, size=10, color=P["dim"] if last else P["text"])
    for n, (title, marks, result) in enumerate(LANES):
        x, w = 40 + n * 20.4, 18.6
        d.text(x + w / 2, 38.6, title, size=10.5)
        for i, mark in enumerate(marks):
            y = top - i * step
            end = i == len(marks) - 1
            ec = (P["accent"] if result == "ok" else P["orange"]) if end else None
            d.box(x, y, w, h, (P["blue"] if result == "ok" else P["brown"]) if end else P["chip"], ec=ec, lw=2.4 if end else 1.2)
            d.text(x + w / 2, y + h / 2, mark, size=11)
            if not end:
                d.arrow(x + w / 2, y - 0.2, x + w / 2, y - step + h + 0.2, lw=1.4)


diagram("48-acl-walk", draw, w=11, h=4.4, ymax=42)
