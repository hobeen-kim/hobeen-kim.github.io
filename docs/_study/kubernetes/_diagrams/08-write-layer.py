"""08장 1절과 2절: 컨테이너를 지우면 쓰기 계층은 함께 사라지고, 밖에 둔 볼륨은 남아 새 컨테이너에 다시 붙는다 (light/dark PNG)."""
from _common import diagram


def container(d, x, title, layer, dashed=False):
    P = d.P
    d.box(x, 26, 24, 25, P["chip"])
    d.text(x + 12, 48, title, size=10.5)
    d.box(x + 2, 37.5, 20, 7.5, P["blue"], ec=P["accent"], lw=2)
    d.text(x + 12, 41.3, f"쓰기 계층\n{layer}", size=9.5)
    d.box(x + 2, 28, 20, 7.5, P["gray"])
    d.text(x + 12, 31.8, "이미지의 층\n(읽기만 한다)", size=9.5)


def draw(d):
    P = d.P
    container(d, 3, "farm-db", "memo.txt")
    container(d, 73, "새 farm-db", "비어 있다")

    d.arrow(27.6, 40, 38.6, 40, color=P["orange"])
    d.box(39, 33, 22, 14, P["bg"], ec=P["orange"])
    d.text(50, 40, "docker rm\n쓰기 계층도\n함께 지워진다", size=10)
    d.arrow(61.4, 40, 72.6, 40)
    d.text(67, 42.2, "docker run", size=9)

    d.box(3, 4, 94, 9, P["brown"])
    d.text(50, 8.5, "볼륨 farm-db: 작업 기록 두 건", size=11)
    d.arrow(15, 25.6, 15, 13.6, style="<|-|>")
    d.arrow(85, 25.6, 85, 13.6, style="<|-|>")
    d.text(16.5, 19.6, "/var/lib/postgresql", size=9.5, ha="left")
    d.text(83.5, 19.6, "/var/lib/postgresql", size=9.5, ha="right")


diagram("08-write-layer", draw, w=10, h=5.3, ymax=53)
