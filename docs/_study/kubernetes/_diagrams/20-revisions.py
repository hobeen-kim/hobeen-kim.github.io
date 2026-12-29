"""20장 4절: undo는 남아 있던 레플리카셋을 다시 늘리고 번호만 새로 단다 (light/dark PNG)."""
from _common import diagram

# 레플리카셋(뒷글자, 내용), 되돌리기 전(번호, 수), 되돌린 뒤(번호, 수), y
ROWS = [("…786594486", "1.0", ("1", 0), ("1", 0), 28),
        ("…5c545fd8d5", "2.0", ("2", 3), ("4", 3), 16.5),
        ("…6688cbdb98", "2.0, PORT 8000", ("3", 1), ("3", 0), 5)]
LEFT, RIGHT, W, H = 3, 57, 40, 8.5


def card(d, x, y, no, name, what, count, hot):
    P = d.P
    d.box(x, y, W, H, P["purple"] if count else P["bg"], ec=P["accent"] if hot else None, lw=2.6 if hot else 1.4)
    d.ax.text(x + 4.6, y + H / 2, no, fontsize=12, color=P["bg"], ha="center", va="center", fontweight="bold", zorder=8,
              bbox=dict(boxstyle="circle,pad=0.32", fc=P["accent"] if hot else P["dim"], ec="none"))
    d.text(x + 19.5, y + H / 2, f"{name}\n{what}", size=10)
    d.text(x + 35, y + H / 2, f"파드 {count}", size=10, color=P["text"] if count else P["dim"])


def draw(d):
    d.text(LEFT + W / 2, 40, "되돌리기 전", size=11.5)
    d.text(RIGHT + W / 2, 40, "undo 한 뒤", size=11.5)
    for name, what, before, after, y in ROWS:
        hot = before[0] != after[0]
        card(d, LEFT, y, before[0], name, what, before[1], hot)
        card(d, RIGHT, y, after[0], name, what, after[1], hot)
        d.arrow(LEFT + W + 0.8, y + H / 2, RIGHT - 0.8, y + H / 2, color=d.P["accent"] if hot else d.P["edge"])
    d.text(50, 23.8, "번호만\n새로", size=9.5, color=d.P["dim"])


diagram("20-revisions", draw, w=10.5, h=4.5, ymax=43)
