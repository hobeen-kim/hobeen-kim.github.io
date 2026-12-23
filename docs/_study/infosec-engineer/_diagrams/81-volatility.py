"""CH81 3절 사라지는 순서대로 모으기: RFC 3227의 일곱 가지 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 42.8
ROW, H = 6.0, 3.9
ROWS = [("레지스터와 캐시", 3.0, "순간마다 바뀐다"),
        ("메모리, 프로세스, 연결", 8.0, "끄면 사라진다"),
        ("임시 파일 시스템", 13.0, "끄거나 정리하면 사라지기도 한다"),
        ("디스크", 22.0, "지워도 덮어쓸 때까지 남는다"),
        ("로그 서버의 기록", 29.0, "보관 기한까지 남는다"),
        ("장비의 연결과 구성", 35.0, "고칠 때까지 남는다"),
        ("백업 매체", 41.0, "몇 해를 간다")]


def draw(d):
    P = d.P
    top = YMAX - 1.4 - H
    for i, (name, length, note) in enumerate(ROWS):
        y = top - i * ROW
        cy = y + H / 2
        gone = i < 2
        d.ax.text(8.4, cy, str(i + 1), fontsize=SIZE - 0.5, color=P["bg"], ha="center", va="center", fontweight="bold",
                  zorder=6, bbox=dict(boxstyle="circle,pad=0.3", fc=P["accent"], ec="none"))
        d.text(11.4, cy, name, size=SIZE + 0.5, weight="bold", ha="left")
        d.box(33.5, y, length, H, P["blue"], ec=P["accent"] if gone else None, lw=2.2 if gone else 1.4)
        d.text(35.4 + length, cy, note, size=SIZE, color=P["dim"], ha="left")
    d.arrow(3.2, top + H, 3.2, top - 6 * ROW, lw=2.2)
    d.ax.text(1.4, top + H / 2 - 3 * ROW, "모으는 차례", fontsize=SIZE, color=P["dim"], rotation=90, ha="center", va="center")


diagram("81-volatility", draw, w=11, h=YMAX * 0.115, ymax=YMAX)
