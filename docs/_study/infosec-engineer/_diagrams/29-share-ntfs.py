"""CH29 1절 네트워크로 열면 문이 둘, 서버 앞에서 열면 문이 하나 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 25, 20, 11, P["gray"])
    d.text(11, 32.6, "준호", size=12)
    d.text(11, 28.6, "\\\\file\\harvest", size=10.5)
    d.box(1, 4, 20, 11, P["gray"])
    d.text(11, 11.6, "시험 계정", size=12)
    d.text(11, 7.6, "서버 앞에서 D:\\harvest", size=9.5)

    d.box(32, 25, 19, 11, P["blue"], ec=P["accent"], lw=2.4)
    d.text(41.5, 32.6, "공유 권한", size=12)
    d.text(41.5, 28.6, "읽기", size=10.5)
    d.box(62, 4, 17, 32, P["blue"], ec=P["accent"], lw=2.4)
    d.text(70.5, 22.4, "NTFS 권한", size=12)
    d.text(70.5, 18, "수정", size=10.5)
    d.box(89, 4, 10, 32, P["green"])
    d.text(94, 20, "수확\n폴더", size=11.5)

    d.arrow(21.6, 30.5, 31.6, 30.5)
    d.arrow(51.6, 30.5, 61.6, 30.5)
    d.arrow(21.6, 9.5, 61.6, 9.5)
    d.arrow(79.6, 30.5, 88.6, 30.5)
    d.arrow(79.6, 9.5, 88.6, 9.5)
    d.text(41.5, 12.2, "공유 권한을 만나지 않는다", size=10, color=P["dim"])
    d.text(84, 33.4, "읽기", size=11)
    d.text(84, 12.4, "수정", size=11)


diagram("29-share-ntfs", draw, w=10.5, h=4, ymax=40)
