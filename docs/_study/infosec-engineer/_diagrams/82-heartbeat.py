"""CH82 2절 하트비트 요청이 적은 길이를 그대로 믿을 때 돌려주는 메모리 (light/dark PNG)."""
from _common import diagram

CELLS = [("seed", 9), ("다른 손님의 세션 쿠키", 21), ("비밀번호", 12), ("개인키 조각", 14)]


def draw(d):
    P = d.P
    rows = [("정상 요청", "길이 4\n내용 seed", 1, 25, "gray", "accent"),
            ("길이를 속인 요청", "길이 40\n내용 seed", 3, 4, "brown", "orange")]
    d.text(68, 43.2, "서버의 메모리", size=12.5, color=P["dim"])
    for title, req, take, y, fc, line in rows:
        d.text(2, y + 12.4, title, size=12.5, weight="bold", ha="left")
        d.box(2, y, 17, 9.4, P[fc])
        d.text(10.5, y + 4.7, req, size=12)
        d.arrow(19.4, y + 4.7, 39.6, y + 4.7, color=P[line])
        d.text(29.5, y + 7.4, "그대로 돌려 달라", size=10.5, color=P["dim"])
        x = 40
        for i, (label, w) in enumerate(CELLS):
            d.box(x, y, w, 9.4, P["blue"] if i == 0 else P["green"], r=0.01)
            d.text(x + w / 2, y + 4.7, label, size=11.5)
            x += w + 0.6
        end = 40 + sum(w for _, w in CELLS[:take]) + 0.6 * (take - 1)
        d.ax.plot([40, 40, end, end], [y + 10.6, y + 12.4, y + 12.4, y + 10.6], color=P[line], lw=2.4)
        d.text((40 + end) / 2 if take > 1 else 40, y + 14.6, "돌려준 것", size=11.5, color=P[line],
               weight="bold", ha="center" if take > 1 else "left")


diagram("82-heartbeat", draw, w=11.8, h=5.0, ymax=46)
