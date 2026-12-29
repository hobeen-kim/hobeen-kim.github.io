"""43장 4절: 거절 메시지의 다섯 조각이 롤바인딩과 롤의 칸에 하나씩 들어맞는다 (light/dark PNG)."""
from _common import diagram

# 메시지의 조각, 그 뜻, 옮겨 적을 칸
PARTS = [
    ('User "dev"', "누가", "롤바인딩의\nsubjects"),
    ("cannot get", "어떤 동작을", "롤의\nverbs"),
    ('resource "services"', "무엇에", "롤의\nresources"),
    ('in API group ""', "어느 API 그룹의", "롤의\napiGroups"),
    ('in the namespace "farm"', "어디서", "롤을 넣을\n네임스페이스"),
]
WIDTHS = [14, 14, 20.5, 17.5, 24]


def draw(d):
    P = d.P
    x = 1.5
    for (part, ask, field), w in zip(PARTS, WIDTHS):
        cx = x + w / 2
        color = "gray" if ask == "누가" else "chip" if ask == "어디서" else "purple"
        d.box(x, 23, w, 6.5, P["bg"], ec=P["orange"])
        d.text(cx, 26.2, part, size=10)
        d.text(cx, 19.4, ask, size=9.5, color=P["dim"])
        d.arrow(cx, 17.2, cx, 11.4)
        d.box(cx - 7, 1.5, 14, 9.2, P[color])
        d.text(cx, 6.1, field, size=10)
        x += w + 1.75


diagram("43-message-to-rule", draw, w=11, h=3.45, ymax=31)
