"""CH20 6절 클래스를 찾는 순서. providers가 먼저다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    cols = [(43, "providers/\njackson-databind 2.9"), (74, "Keycloak에 들어 있는\njackson-databind 2.21")]
    d.text(12, 31, "Workflows에 필요한 클래스", size=10.5, color=P["dim"])
    for i, (x, name) in enumerate(cols):
        d.box(x - 12.5, 27.6, 25, 6.8, P["blue"] if i == 0 else P["purple"]); d.text(x, 31, name, size=10.5)
    for y, name, found in ((20, "LRUMap", 0), (11.5, "LookupCache", 1)):
        d.box(2, y - 2.4, 20, 4.8, P["gray"]); d.text(12, y, name, size=10.5)
        prev = 22
        for i, (x, _) in enumerate(cols[: found + 1]):
            hit = i == found
            d.box(x - 8, y - 2.3, 16, 4.6, (P["blue"] if i == 0 else P["purple"]) if hit else P["bg"], ec=P["accent"] if hit else P["edge"])
            d.text(x, y, "여기 것을 쓴다" if hit else "없다", size=9.5, color=P["text"] if hit else P["dim"])
            d.arrow(prev + 0.4, y, x - 8.4, y, lw=1.5); prev = x + 8
    d.text(50, 4, "옛 판의 LRUMap과 새 판의 LookupCache가 만나 어긋난다", size=10.5, color=P["orange"])


diagram("20-one-classloader", draw, w=9.5, h=3.7, ymax=36)
