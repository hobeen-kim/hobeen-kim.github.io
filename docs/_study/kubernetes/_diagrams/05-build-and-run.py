"""05장 1절: 구울 때 하는 일과 띄울 때 하는 일 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 폴더
    d.box(1.5, 14, 21, 23, P["gray"])
    d.text(12, 34, "farm-api 폴더", size=11)
    for y, name in ((27.4, "app.py"), (21.8, "requirements.txt"), (16.2, "Dockerfile")):
        d.box(3.5, y, 17, 4.3, P["bg"])
        d.text(12, y + 2.1, name, size=9.5)
    # 밑바탕이 되는 이미지
    d.box(1.5, 3, 21, 6.8, P["gray"])
    d.text(12, 6.4, "받아 온 이미지\npython:3.14-alpine", size=9.5)
    d.arrow(23.2, 6.4, 41.2, 6.4)

    # 이미지: 위는 설정, 아래로 층
    d.box(40, 3, 23, 34, P["chip"])
    d.text(51.5, 34, "이미지 farm-api:1.0", size=11)
    d.box(41.8, 25.6, 19.4, 5.6, P["purple"])
    d.text(51.5, 28.4, "설정\nCMD, ENV, USER", size=9)
    for y, name in ((19.8, "app.py"), (14.6, "pip로 깐 라이브러리"), (9.4, "requirements.txt"), (4.2, "파이썬과 알파인")):
        d.box(41.8, y, 19.4, 4.4, P["brown"])
        d.text(51.5, y + 2.2, name, size=9)

    # 컨테이너 둘
    for y in (22.5, 8.5):
        d.box(80.5, y, 18, 9, P["blue"])
        d.text(89.5, y + 4.5, "컨테이너\npython app.py", size=9.5)

    d.arrow(23.2, 22, 39.4, 22)
    d.text(31.2, 26.4, "docker build\n(한 번)", size=10, color=P["accent"])
    d.arrow(63.6, 22, 79.9, 26.6)
    d.arrow(63.6, 18, 79.9, 13.4)
    d.text(71.8, 29.8, "docker run\n(띄울 때마다)", size=10, color=P["accent"])


diagram("05-build-and-run", draw, w=11, h=4.5, ymax=40)
