"""41장 4절: 원래 디스크, 스냅샷, 되살린 디스크가 저마다 신청서와 실물의 짝을 갖는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    cols = (
        (15, "원래 디스크", "PVC\ndb-lab", "PV\npvc-5eca8f7b…", "디스크"),
        (56, "스냅샷", "VolumeSnapshot\nbefore-cleanup", "VolumeSnapshotContent\nsnapcontent-b6d1dbe4…", "찍어 둔 사본"),
        (97, "되살린 디스크", "PVC\ndb-restored", "PV\npvc-37f3561d…", "디스크"),
    )
    for y, h, label in ((33, 11, "신청서\n(네임스페이스 안)"), (18, 11, "실물의 기록\n(클러스터 전체)"), (4, 9, "저장소")):
        d.text(-9, y + h / 2, label, size=9.2, color=P["dim"])
    for x, title, claim, real, disk in cols:
        d.text(x, 48, title, size=11)
        d.box(x - 12, 33, 24, 11, P["brown"])
        d.text(x, 38.5, claim, size=9.6)
        d.box(x - 12, 18, 24, 11, P["brown"])
        d.text(x, 23.5, real, size=9.2)
        d.box(x - 12, 4, 24, 9, P["chip"])
        d.text(x, 8.5, disk, size=9.8)
        d.arrow(x, 32.6, x, 29.4)
        d.arrow(x, 17.6, x, 13.4)
    d.arrow(43.6, 38.5, 27.4, 38.5)
    d.text(35.5, 41, "source", size=9.2, color=P["dim"])
    d.arrow(84.6, 38.5, 68.4, 38.5)
    d.text(76.5, 41, "dataSource", size=9.2, color=P["dim"])


def shifted(d):
    d.ax.set_xlim(-19, 111)
    draw(d)


diagram("41-snapshot-objects", shifted, w=11.5, h=5, ymax=51)
