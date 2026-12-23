"""CH43 3절 스위치가 출발지로 배우고 목적지로 보내는 세 장면. 리눅스 브리지에 같은 프레임을 넣어 확인했다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 12, 47
PANELS = [
    # (제목, 들어온 포트, 나간 포트, 표에 적힌 줄, 이번에 배운 줄)
    ("1  PC가 모두에게 묻는다", 1, [2, 3, 4], [("1번", "...:11")], 0),
    ("2  방화벽이 PC에게 답한다", 3, [1], [("1번", "...:11"), ("3번", "...:01")], 1),
    ("3  PC가 방화벽에 보낸다", 1, [3], [("1번", "...:11"), ("3번", "...:01")], None),
]
DEVICES = {1: ("소라의\nPC", "...:11"), 2: ("직원\nPC", "...:12"), 3: ("방화벽", "...:01"), 4: ("직원\nPC", "...:13")}


def draw(d):
    P, ax = d.P, d.ax
    for i, (title, came, went, table, new) in enumerate(PANELS):
        x0 = 1 + i * 33.2
        d.box(x0, 0.8, 31.8, YMAX - 1.6, P["chip"])
        d.text(x0 + 15.9, YMAX - 3.6, title, size=11.5, weight="bold")
        # MAC 주소 테이블
        d.text(x0 + 15.9, YMAX - 7.6, "MAC 주소 테이블", size=10, color=P["dim"])
        for r in range(2):
            y = YMAX - 13.6 - r * 4.6
            row = table[r] if r < len(table) else None
            hot = new == r
            d.box(x0 + 7.4, y, 17, 4.2, P["blue" if row else "bg"], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.2, r=0.01)
            ax.patches[-1].set_zorder(4 if hot else 3)
            if row:
                d.text(x0 + 11.6, y + 2.1, row[0], size=10.5)
                d.text(x0 + 19.2, y + 2.1, row[1], size=10.5)
        # 스위치와 포트
        d.box(x0 + 1.4, 21.2, 29, 5.6, P["bg"])
        d.text(x0 + 15.9, 25.2, "스위치", size=10.5)
        for port, (name, mac) in DEVICES.items():
            x = x0 + 5 + (port - 1) * 7.3
            d.text(x, 22.8, f"{port}번", size=9.5, color=P["dim"])
            on = port == came or port in went
            d.box(x - 3.3, 2.2, 6.6, 8.8, P["gray" if name != "방화벽" else "bg"], ec=P["accent"] if on else None, lw=2.2 if on else 1.3)
            d.text(x, 7.9, name, size=9.5)
            d.text(x, 3.9, mac, size=9.5)
            if port == came:
                d.arrow(x, 11.2, x, 21.0, lw=2.4)
            elif port in went:
                d.arrow(x, 21.0, x, 11.2, lw=2.4)
            else:
                ax.plot([x, x], [11.2, 21.0], color=P["edge"], lw=1.4, zorder=2)


diagram("43-switch-learning", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
