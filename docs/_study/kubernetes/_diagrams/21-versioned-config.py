"""21장 5절: 같은 이름을 고쳐 쓸 때와 이름에 판을 붙일 때, 리비전이 가리키는 설정 (light/dark PNG)."""
from _common import diagram


def rev(d, x, y, no, note):
    P = d.P
    d.box(x, y, 16, 8, P["purple"])
    d.text(x + 8, y + 4, f"{no}\n{note}", size=9.5)


def draw(d):
    P = d.P
    for x, title in ((1.5, "같은 이름을 고쳐 쓴다"), (51.5, "이름에 판을 붙인다")):
        d.box(x, 1.5, 47, 33, P["chip"])
        d.text(x + 23.5, 37.3, title, size=11)
    # 왼쪽: 두 리비전이 하나를 가리킨다
    rev(d, 4, 22, "옛 리비전", "undo로 돌아온다")
    rev(d, 4, 6, "새 리비전", "지금")
    d.box(29, 12.2, 17.5, 11.6, P["brown"])
    d.text(37.75, 18, "farm-config\n고친 뒤의 값", size=9.5)
    d.arrow(20.5, 26, 28.6, 20.6, color=P["orange"])
    d.arrow(20.5, 10, 28.6, 15.4)
    d.text(37.75, 8.8, "옛 값은 어디에도 없다", size=9, color=P["dim"])
    # 오른쪽: 저마다 제 것을 가리킨다
    rev(d, 54, 22, "옛 리비전", "undo로 돌아온다")
    rev(d, 54, 6, "새 리비전", "지금")
    for y, name, note in ((22, "farm-config", "옛 값 그대로"), (6, "farm-config-2", "새 값")):
        d.box(79, y, 17.5, 8, P["brown"])
        d.text(87.75, y + 4, f"{name}\n{note}", size=9.5)
        d.arrow(70.5, y + 4, 78.6, y + 4)


diagram("21-versioned-config", draw, w=10.5, h=4.2, ymax=40)
