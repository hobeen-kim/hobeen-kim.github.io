"""CH7 6절 Redis 용도에 따른 영속성과 Eviction 설정 고르기 (light/dark PNG)."""
from matplotlib.patches import Polygon

from _common import diagram


def rbox(d, cx, cy, w, h, s, fc, size=9.4, color=None):
    P = d.P
    d.box(cx - w / 2, cy - h / 2, w, h, P[fc])
    d.text(cx, cy, s, size=size, color=color)


def diamond(d, cx, cy, hw, hh, s):
    P = d.P
    d.ax.add_patch(Polygon([(cx - hw, cy), (cx, cy + hh), (cx + hw, cy), (cx, cy - hh)],
                           closed=True, facecolor=P["purple"], edgecolor=P["edge"], lw=1.4))
    d.text(cx, cy, s, size=9.4, weight="bold")


def draw(d):
    P = d.P
    rbox(d, 50, 57, 24, 5.5, "Redis 용도 결정", "blue", size=10)
    diamond(d, 50, 46, 14, 5, "데이터 유실 허용?")
    rbox(d, 18, 32, 26, 7, "영속성 비활성화\n캐시 전용", "green")
    diamond(d, 72, 32, 15, 5.5, "일관성 요구 수준")
    rbox(d, 52, 17, 22, 7, "RDB 스냅샷\nsave 900 1", "brown")
    rbox(d, 87, 17, 22, 7, "AOF 활성화\nappendonly yes", "brown")
    rbox(d, 25, 4.5, 30, 5.5, "maxmemory-policy allkeys-lru", "gray")
    rbox(d, 87, 4.5, 24, 5.5, "appendfsync always/everysec", "gray", size=9)

    d.arrow(50, 54.2, 50, 51.1)
    d.arrow(36, 46, 20, 35.6)
    d.text(25.5, 43.2, "허용", size=9.2, color=P["accent"])
    d.arrow(64, 46, 71, 37.6)
    d.text(71, 44, "불허", size=9.2, color=P["orange"])
    d.arrow(64, 28.5, 54, 20.6)
    d.text(53, 26.5, "최소 유실 허용", size=8.8)
    d.arrow(80, 28.5, 86, 20.6)
    d.text(89.5, 26.5, "유실 불가", size=8.8)
    d.arrow(18, 28.4, 22, 7.3)
    d.arrow(45, 13.4, 33, 7.3)
    d.arrow(87, 13.4, 87, 7.3)


diagram("07-persistence-choice", draw, w=11, h=6.6, xmax=100, ymax=60)
