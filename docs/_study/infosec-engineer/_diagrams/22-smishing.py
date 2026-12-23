"""CH22 2절 배송 안내인 척하는 문자에서 볼 곳 넷 (light/dark PNG)."""
from _common import diagram

LINES = [
    (28.0, "저장되지 않은 번호", "dim"),
    (22.6, "[새싹농장] 주소가 잘못되어 모종이 반송됩니다.", "text"),
    (18.4, "오늘 18시까지 확인하지 않으면 폐기됩니다.", "text"),
    (12.4, "http://saessak.example.net/d7k2", "accent"),
    (6.4, "열리지 않으면 배송 앱을 설치하세요.", "text"),
]
NOTES = [
    (28.0, "1", "보낸 곳을 알 수 없다", 21.0),
    (18.4, "2", "서두르게 만든다", 38.5),
    (12.4, "3", "주소의 주인이 다르다", 33.0),
    (6.4, "4", "앱을 깔라고 한다", 33.5),
]


def draw(d):
    P = d.P
    d.box(1.5, 1.0, 46, 31.0, P["gray"])
    d.box(3.5, 3.0, 42, 22.4, P["chip"])
    for y, s, color in LINES:
        d.text(5.5, y, s, size=12, color=P[color], ha="left")
    for y, no, s, x in NOTES:
        d.arrow(60.5, y, x, y, color=P["orange"], lw=1.6)
        d.box(61, y - 2.0, 30, 4.0, P["brown"])
        d.ax.text(63.6, y, no, fontsize=9.5, color=P["bg"], ha="center", va="center", zorder=8, fontweight="bold",
                  bbox=dict(boxstyle="circle,pad=0.28", fc=P["orange"], ec="none"))
        d.text(66.2, y, s, size=12, ha="left")


diagram("22-smishing", draw, w=11, h=3.7, ymax=33)
