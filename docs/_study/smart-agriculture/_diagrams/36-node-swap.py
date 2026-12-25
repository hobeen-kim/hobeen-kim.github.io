"""36장 1절: 다른 회사의 센서 상자로 바꿔 꽂을 때 지나는 네 고비와, 2026년의 국내 온실에서 되는 데까지.

강병범 등 2026(한국컴퓨터정보학회논문지 31권 11호)의 노드 교체 시나리오를 네 고비로 옮겨 그렸다.
"""
from _common import diagram

GATES = [
    ("꽂이", "모양과 전기가 맞나", "KS X 3267", "그대로 꽂힌다", "ok"),
    ("말", "묻고 답하는 법이 같나", "KS X 3267", "사람이 주소를\n맞추면 통한다", "hand"),
    ("이름", "누구인지 알아보나", "KS X 3286", "규격 파일을\n찾아볼 곳이 없다", "no"),
    ("뜻", "숫자의 단위를 아나", "KS X 3268, 3269", "사람이 화면에서\n확인한다", "hand"),
]


def draw(d):
    P = d.P
    mark = {"ok": P["accent"], "hand": P["violet"], "no": P["orange"]}
    fill = {"ok": P["green"], "hand": P["purple"], "no": P["brown"]}
    d.box(1, 13.3, 12, 8.6, P["blue"])
    d.text(7, 17.6, "B사의\n새 센서 상자", size=11.5)
    d.box(87, 13.3, 12, 8.6, P["purple"])
    d.text(93, 17.6, "A사의\n제어기", size=11.5)
    x, w, gap = 16.5, 15, 2.7
    d.arrow(13.2, 17.6, x - 0.2, 17.6, color=P["edge"])
    for i, (name, ask, ks, state, kind) in enumerate(GATES):
        d.box(x, 11.0, w, 13.2, P["chip"], ec=mark[kind], lw=2.2)
        d.text(x + w / 2, 21.1, name, size=15, weight="bold")
        d.text(x + w / 2, 17.4, ask, size=10.5)
        d.text(x + w / 2, 13.7, ks, size=9.5, color=P["dim"])
        d.box(x + 0.3, 2.0, w - 0.6, 6.6, fill[kind], ec=mark[kind], lw=1.4)
        d.text(x + w / 2, 5.3, state, size=10.8)
        nxt = x + w + gap if i < 3 else 87
        d.arrow(x + w + 0.2, 17.6, nxt - 0.2, 17.6, color=P["edge"])
        x += w + gap
    y = 27.4
    for lx, label, kind in ((30.5, "저절로 된다", "ok"), (47.5, "사람 손이 든다", "hand"), (66.5, "아직 안 된다", "no")):
        d.box(lx, y, 2.2, 1.6, fill[kind], ec=mark[kind], lw=1.6, r=0.01)
        d.text(lx + 3.2, y + 0.8, label, size=10.8, ha="left")


if __name__ == "__main__":
    diagram("36-node-swap", draw, w=12, h=3.9, ymax=31)
