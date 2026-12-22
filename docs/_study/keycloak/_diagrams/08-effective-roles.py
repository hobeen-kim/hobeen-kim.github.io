"""CH08 4절 준호의 역할이 네 갈래에서 와서 하나로 모이는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    rows = [
        ("준호에게 직접", "worklog-reviewer", None),
        ("그룹 workers", "worker", "worklog-writer"),
        ("위 그룹 /farms", "field-viewer", None),
        ("모든 사용자의\n기본 역할", "default-roles-saessak", "offline_access,\numa_authorization,\naccount의 역할 셋"),
    ]
    d.text(11.5, 47.4, "어디에서", size=10.8, color=P["dim"])
    d.text(35, 47.4, "붙어 있는 역할", size=10.8, color=P["dim"])
    d.text(59, 47.4, "합성으로 딸려 온 역할", size=10.8, color=P["dim"])
    d.text(87.2, 47.4, "실제로 가진 역할", size=10.8, color=P["dim"])
    d.box(76.4, 2.4, 21.6, 41.6, P["bg"], ec=P["accent"], lw=1.8)
    for i, (where, role, more) in enumerate(rows):
        y = 36 - i * 11.2
        d.box(2, y, 19, 8, P["gray"])
        d.text(11.5, y + 4, where, size=11)
        d.box(25, y, 20, 8, P["purple"])
        d.text(35, y + 4, role, size=10.8)
        d.arrow(21.4, y + 4, 24.6, y + 4, lw=1.5)
        if more:
            d.box(49, y, 20, 8, P["purple"])
            d.text(59, y + 4, more, size=10.8 if "\n" not in more else 9.8)
            d.arrow(45.4, y + 4, 48.6, y + 4, lw=1.5)
        d.arrow(69.4 if more else 45.4, y + 4, 75.6, y + 4, lw=1.5)
        both = role if not more else f"{role}\n과 그 속의 다섯" if "\n" in more else f"{role}\n{more}"
        d.text(87.2, y + 4, both, size=10.8)


diagram("08-effective-roles", draw, w=10, h=5.0, ymax=50)
