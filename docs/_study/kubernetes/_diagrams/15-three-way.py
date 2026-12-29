"""15장 3절: 지난번 파일, 이번 파일, 지금 클러스터를 견준 세 번의 apply와 그 결과 (light/dark PNG)."""
from _common import diagram

HEAD = ["지난번 파일", "이번 파일", "지금 클러스터", "apply한 뒤"]
ROWS = [("이미지만\n고쳐 넣었다", ["2", "2", "3", "2"], "파일의 값으로"),
        ("replicas 줄을\n빼고 넣었다", ["2", None, "3", "1"], "지워지고 기본값"),
        ("뺀 파일을\n다시 넣었다", [None, None, "3", "3"], "건드리지 않음")]
XS = [19, 38, 57, 82]
W = 15


def draw(d):
    P = d.P
    for x, name in zip(XS, HEAD):
        d.text(x + W / 2, 39.3, name, size=11)
    for i, (what, cells, why) in enumerate(ROWS):
        y = 27.5 - i * 12.3
        d.text(8.5, y + 4, what, size=10)
        for j, (x, value) in enumerate(zip(XS, cells)):
            last = j == 3
            changed = last and value != cells[2]
            fc = P["bg"] if value is None else (P["green"] if last else (P["blue"] if j == 2 else P["brown"]))
            d.box(x, y, W, 8, fc, ec=P["orange"] if changed else None, lw=2.4 if changed else 1.4)
            d.text(x + W / 2, y + 4, "(없음)" if value is None else f"replicas: {value}", size=10,
                   color=P["dim"] if value is None else P["text"])
        d.arrow(XS[2] + W + 0.5, y + 4, XS[3] - 0.5, y + 4)
        d.text((XS[2] + W + XS[3]) / 2, y + 7.3, why, size=8.5, color=P["dim"])


diagram("15-three-way", draw, w=11, h=4.6, ymax=42)
