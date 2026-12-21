"""DDI 부록 1절: Process Data 8바이트에서 DDI와 값을 꺼내는 자리 (light/dark PNG)."""
from _common import diagram

BYTES = ["13", "00", "74", "00", "39", "30", "00", "00"]
GROUPS = [
    # (시작 칸, 끝 칸, 색 키, 이름, 결과)
    (0, 1, "gray", "명령과 element", "45장에서 다룬다"),
    (2, 3, "blue", "DDI", "0x0074 = 116\n작업한 면적"),
    (4, 7, "green", "값", "0x00003039 = 12,345\n단위는 m²"),
]
X0, W, GAP = 5, 10.4, 0.95


def draw(d):
    P = d.P
    left = [X0 + i * (W + GAP) for i in range(8)]
    for s, e, key, name, result in GROUPS:
        for i in range(s, e + 1):
            d.box(left[i], 25, W, 7, P[key])
            d.text(left[i] + W / 2, 28.5, BYTES[i], size=13, weight="bold")
            d.text(left[i] + W / 2, 34, f"Byte {i + 1}", size=9.5, color=P["dim"])
        mid = (left[s] + left[e] + W) / 2
        d.text(mid, 21.8, name, size=11, weight="bold")
        d.arrow(mid, 19.6, mid, 13.6)
        w = left[e] + W - left[s]
        d.box(left[s], 4, w, 9, P["chip"], ec=P["accent"] if key != "gray" else None)
        d.text(mid, 8.5, result, size=10.5)


diagram("appendix-ddi-frame", draw, w=11, h=4.4, xmax=100, ymax=38)
