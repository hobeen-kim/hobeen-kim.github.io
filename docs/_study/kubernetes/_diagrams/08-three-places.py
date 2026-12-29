"""08장 5절: 컨테이너 안의 세 경로가 저마다 볼륨, 내 폴더, 메모리로 이어진다 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("/var/lib/postgresql", "볼륨 farm-db", "도커가 돌보는 디스크의 한 자리", "brown", "-v farm-db:…"),
    ("/app", "내 폴더 farm-api", "내가 고치는 파일", "brown", '-v "$PWD:/app"'),
    ("/tmp", "메모리", "컨테이너가 멈추면 사라진다", "gray", "--tmpfs /tmp"),
]


def draw(d):
    P = d.P
    d.box(2, 2, 31, 38, P["blue"])
    d.text(17.5, 37, "컨테이너 안의 경로", size=10.5)
    d.box(58, 2, 40, 38, P["chip"])
    d.text(78, 37, "실제로 적히는 곳", size=10.5)
    for i, (path, name, desc, color, opt) in enumerate(ROWS):
        y = 25 - i * 10.5
        d.box(4.5, y, 26, 8, P["bg"])
        d.text(17.5, y + 4, path, size=10)
        d.box(60.5, y, 35, 8, P[color])
        d.text(78, y + 4, f"{name}\n{desc}", size=9.5)
        d.arrow(31, y + 4, 60, y + 4, style="<|-|>")
        d.text(45.5, y + 6.2, opt, size=9.5)


diagram("08-three-places", draw, w=10, h=4.2, ymax=42)
