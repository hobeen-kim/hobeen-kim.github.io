"""CH58 1절 로그인 기록 37줄이 경보 2건이 되기까지의 네 단계 (light/dark PNG)."""
from _common import diagram

STEPS = [
    ("수집", "로그 37줄", ["Failed password for root", "Failed password for root", "Failed password for backup", "..."]),
    ("가공과 축약", "5줄", ["14   198.51.100.23", "12   192.168.20.30", "5   192.168.30.25", "4   198.51.100.91",
                        "2   192.168.30.11"]),
    ("분석과 탐지", "2줄", ["기준: 1분에 10번 넘게", "14   198.51.100.23", "12   192.168.20.30"]),
    ("보고와 대응", "경보 2건", ["알리기", "기록하기", "연결 끊기", "다른 장비에 맡기기"]),
]
W, GAP = 21.6, 4.2


def draw(d):
    P = d.P
    x = (100 - W * 4 - GAP * 3) / 2
    for i, (name, left, lines) in enumerate(STEPS):
        hot = i == 2
        d.box(x, 1.4, W, 20.4, P["chip"])
        d.box(x, 21.8, W, 6.4, P["blue"], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.4)
        d.text(x + W / 2, 25.0, f"{i + 1}. {name}", size=12.5, weight="bold")
        d.text(x + W / 2, 19.0, left, size=11.5, color=P["accent"])
        for n, line in enumerate(lines):
            y = 15.4 - n * 3.1
            if "   " in line:  # 횟수와 주소는 두 열로 맞춘다
                count, addr = line.split()
                d.text(x + 6.0, y, count, size=10.5, ha="right")
                d.text(x + 7.6, y, addr, size=10.5, ha="left")
            else:
                d.text(x + W / 2, y, line, size=10.5)
        if i < 3:
            d.arrow(x + W + 0.5, 25.0, x + W + GAP - 0.5, 25.0)
        x += W + GAP


diagram("58-detection-steps", draw, w=12, h=3.6, ymax=30)
