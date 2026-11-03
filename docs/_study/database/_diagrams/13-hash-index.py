"""13장: 해시 인덱스. 키를 해시 함수에 넣어 버킷 번호를 얻고 그 버킷으로 바로 간다."""
from _common import diagram


def draw(d):
    P = d.P
    keys = [("Alice", 40, 42, P["accent"]), ("Bob", 28, 17, P["orange"]),
            ("Carol", 16, 3, P["violet"])]
    # 키
    for name, y, _, c in keys:
        d.box(2, y - 3, 14, 6, P["chip"])
        d.text(9, y, name, size=10.5, weight="bold")
        d.arrow(16.3, y, 29.7, 28, color=c, lw=1.6)
    # 해시 함수
    d.box(30, 22, 16, 12, P["purple"])
    d.text(38, 29.5, "hash()", size=11.5, weight="bold")
    d.text(38, 25.2, "해시 함수", size=8.8, color=P["dim"])

    # 버킷 배열
    slots = ["0", "…", "3", "…", "17", "…", "42", "…", "63"]
    top = 46
    sh = 4.6
    slot_y = {}
    for i, s in enumerate(slots):
        y = top - (i + 1) * sh
        filled = s in ("3", "17", "42")
        d.box(60, y, 14, sh, P["brown"] if filled else P["chip"], lw=0.9, r=0.005)
        d.text(67, y + sh / 2, f"버킷 {s}" if s != "…" else "…", size=8.8,
               color=P["text"] if filled else P["dim"])
        slot_y[s] = y + sh / 2
    d.text(67, 48.5, "버킷 배열", size=9.5, weight="bold")
    for name, _, b, c in keys:
        d.arrow(46.3, 28, 59.7, slot_y[str(b)], color=c, lw=1.6)
        d.box(84, slot_y[str(b)] - 2.6, 20, 5.2, P["green"])
        d.text(94, slot_y[str(b)], f"{name}의 행 위치", size=8.8)
        d.arrow(74.3, slot_y[str(b)], 83.7, slot_y[str(b)], color=c, lw=1.4)
    d.text(46, 6.5, "Alice < Bob < Carol 인데 버킷은 42, 17, 3", size=9.5, weight="bold",
           color=P["dim"])
    d.text(46, 2.8, "값의 순서가 버킷에 남지 않는다", size=9.5, color=P["dim"])


diagram("13-hash-index", draw, w=12, h=5.0, xmax=120, ymax=50)
