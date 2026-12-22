"""사람이 한 실수와 그 실수가 멈추는 자리, 그날 잃는 것 (light/dark PNG)."""
from _common import diagram

ROWS = (
    ("가짜 과제를 실행했다", "버려도 되는\n가상 머신에서 열었다", "가상 머신 하나"),
    ("전화에 속아\n초기화를 눌렀다", "링크는 등록된\n메일로만 간다", "메일 한 통"),
    ("낯선 앱에\n허용을 눌렀다", "관리자가 받아들인\n앱만 연결된다", "승인 요청 하나"),
    ("가짜 화면에\n비밀번호를 적었다", "로그인에는\nPasskey가 필요하다", "혼자서는 못 쓰는\n비밀번호"),
)


def draw(d):
    P = d.P
    h, gap, top = 5.6, 1.9, 29.6
    cols = ((1.5, 28, "사람이 한 일"), (37.5, 28, "멈추는 자리"), (73.5, 25, "그날 잃는 것"))
    for x, w, name in cols:
        d.text(x + w / 2, 31.7, name, size=11, weight="bold")
    for i, (done, stop, lost) in enumerate(ROWS):
        y = top - h - i * (h + gap)
        cy = y + h / 2
        d.box(cols[0][0], y, cols[0][1], h, P["brown"])
        d.text(cols[0][0] + cols[0][1] / 2, cy, done, size=10.4)
        d.box(cols[1][0], y, cols[1][1], h, P["bg"], ec=P["accent"], lw=1.8)
        d.text(cols[1][0] + cols[1][1] / 2, cy, stop, size=10.4)
        d.box(cols[2][0], y, cols[2][1], h, P["gray"])
        d.text(cols[2][0] + cols[2][1] / 2, cy, lost, size=10.4)
        d.arrow(30, cy, 37, cy, color=P["orange"])
        d.arrow(66, cy, 73, cy, color=P["edge"])


diagram("05-mistake-stops", draw, w=9.6, h=3.35, ymax=33.5)
