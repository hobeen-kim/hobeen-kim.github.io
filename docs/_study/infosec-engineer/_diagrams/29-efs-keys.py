"""CH29 4절 EFS가 파일 키를 사람마다의 공개키로 감싸 파일에 붙이는 모양 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 28, 20, 9, P["green"])
    d.text(11, 32.5, "계약서 원본", size=11.5)
    d.box(1, 8, 20, 9, P["purple"])
    d.text(11, 12.5, "파일 키\n(이 파일에만 쓴다)", size=10.5)

    d.box(33, 28, 22, 9, P["purple"])
    d.text(44, 32.5, "대칭키 암호화", size=11.5)
    d.box(33, 14, 22, 7.5, P["purple"])
    d.text(44, 17.75, "소라의 공개키로 감싼다", size=10)
    d.box(33, 3.5, 22, 7.5, P["purple"])
    d.text(44, 7.25, "복구 담당의 공개키로 감싼다", size=9.5)

    d.box(67, 1, 32, 42, P["bg"])
    d.text(83, 40.2, "디스크에 저장된 파일", size=11, color=P["dim"])
    d.box(70, 28, 26, 9, P["blue"])
    d.text(83, 32.5, "암호문", size=11.5)
    d.box(70, 14, 26, 7.5, P["gray"], ec=P["accent"], lw=2.4)
    d.text(83, 17.75, "소라만 여는 파일 키", size=10.5)
    d.box(70, 3.5, 26, 7.5, P["gray"], ec=P["accent"], lw=2.4)
    d.text(83, 7.25, "복구 담당만 여는 파일 키", size=10.5)

    d.arrow(21.6, 32.5, 32.6, 32.5)
    d.arrow(55.6, 32.5, 69.6, 32.5)
    d.path([(11, 17.6), (11, 24.6), (44, 24.6), (44, 27.4)])
    d.arrow(21.6, 14.2, 32.6, 17.4)
    d.arrow(21.6, 10.6, 32.6, 7.6)
    d.arrow(55.6, 17.75, 69.6, 17.75)
    d.arrow(55.6, 7.25, 69.6, 7.25)


diagram("29-efs-keys", draw, w=10.5, h=4.6, ymax=44)
