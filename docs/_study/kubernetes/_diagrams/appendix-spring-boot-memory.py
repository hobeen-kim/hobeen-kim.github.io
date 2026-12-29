"""부록 Spring Boot 2절: 한도 512Mi 안에서 힙과 힙 밖이 차지하는 자리 (light/dark PNG)."""
from _common import diagram

X0, X1 = 17, 88      # 0Mi와 512Mi의 자리
OFF = 110            # 힙 밖(Mi)
ROWS = [("25% (기본)", 25, 128), ("60%", 14.5, 308), ("85%", 4, 435)]


def sx(mi):
    return X0 + (X1 - X0) * mi / 512


def draw(d):
    P = d.P
    for name, y, heap in ROWS:
        d.text(1.5, y + 3.6, name, size=11, ha="left")
        end = heap + OFF
        d.box(sx(0), y, sx(heap) - sx(0), 7.2, P["blue"])
        d.text((sx(0) + sx(heap)) / 2, y + 3.6, f"힙 {heap}Mi", size=10.5)
        over = end > 512
        d.box(sx(heap) + 0.3, y, sx(end) - sx(heap) - 0.3, 7.2, P["brown"], ec=P["orange"] if over else None,
              lw=2.4 if over else 1.4)
        d.text((sx(heap) + sx(end)) / 2, y + 3.6, "힙 밖", size=10.5)
        if not over:
            d.text((sx(end) + sx(512)) / 2, y + 3.6, f"남는 {512 - end}Mi", size=10, color=P["dim"])
        else:
            d.text(sx(end) + 1.2, y + 3.6, "넘친다", size=10.5, color=P["orange"], ha="left")
    d.ax.plot([sx(512)] * 2, [2.2, 34.4], color=P["accent"], lw=1.8, ls=(0, (5, 3)), zorder=8)
    d.text(sx(512), 36.4, "한도 512Mi", size=10.5, color=P["accent"])


diagram("appendix-spring-boot-memory", draw, w=10.5, h=3.9, ymax=38.5)
