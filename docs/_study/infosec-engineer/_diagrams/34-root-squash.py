"""CH34 5절 NFS 서버가 클라이언트의 UID를 받아들이는 세 경우 (light/dark PNG)."""
from _common import diagram

LANES = [
    ("root\nUID 0", "root_squash", "nobody\nroot의 권한이 없다", "accent", "blue"),
    ("root\nUID 0", "no_root_squash", "root\n공유 폴더를 마음대로 고친다", "orange", "brown"),
    ("직접 만든 계정\nUID 1001", "root_squash", "UID 1001\n1001번의 파일이 열린다", "orange", "brown"),
]


def draw(d):
    P = d.P
    d.text(11, 41.6, "사무실 PC에서", size=11.5, color=P["dim"])
    d.text(46, 41.6, "exports의 옵션", size=11.5, color=P["dim"])
    d.text(84, 41.6, "창고 서버에서", size=11.5, color=P["dim"])
    for i, (who, option, result, ec, fc) in enumerate(LANES):
        y = 28 - i * 13
        mid = y + 5
        d.box(1, y, 20, 10, P["gray"])
        d.text(11, mid, who, size=11.5)
        d.box(36, y + 1.6, 20, 6.8, P["chip"])
        d.text(46, mid, option, size=11.5)
        d.box(69, y, 30, 10, P[fc], ec=P[ec], lw=2.2)
        d.text(84, mid, result, size=11.5)
        d.arrow(21.4, mid, 35.6, mid, color=P["accent"] if ec == "accent" else P["orange"])
        d.arrow(56.4, mid, 68.6, mid, color=P["accent"] if ec == "accent" else P["orange"])


diagram("34-root-squash", draw, w=11, h=4.8, ymax=44)
