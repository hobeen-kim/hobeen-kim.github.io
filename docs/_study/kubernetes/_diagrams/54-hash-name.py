"""CH54 3절 내용이 이름이 되는 생성기 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    heads = ((14, "생성기에 적은 인사말"), (43, "컨피그맵의 이름"), (70, "디플로이먼트의 틀"), (91, "파드"))
    for x, t in heads:
        d.text(x, 33.5, t, size=10.5, color=P["dim"])
    rows = (
        (19, "새싹농장에 오신 것을\n환영합니다", "farm-config-\nkh8ktfm8g5", "앞의 틀", "앞의 파드", False),
        (3, "모종 철이\n시작됐습니다", "farm-config-\n55k8f4c9t2", "새 틀", "새 파드", True),
    )
    for y, msg, name, rs, pod, new in rows:
        ec = P["accent"] if new else None
        d.box(3, y, 22, 11, P["gray"])
        d.text(14, y + 5.5, msg, size=10.5)
        d.box(33.5, y, 19, 11, P["brown"], ec=ec)
        d.text(43, y + 5.5, name, size=11)
        d.box(61, y, 18, 11, P["purple"], ec=ec)
        d.text(70, y + 5.5, rs, size=11)
        d.box(85.5, y, 11, 11, P["blue"], ec=ec)
        d.text(91, y + 5.5, pod, size=10.5)
        d.arrow(25.6, y + 5.5, 33, y + 5.5)
        d.arrow(60.4, y + 5.5, 53.1, y + 5.5)
        d.arrow(79.6, y + 5.5, 85, y + 5.5)
        d.text(29.2, y + 8.1, "셈한다", size=9, color=P["dim"])
        d.text(56.8, y + 8.1, "가리킨다", size=9, color=P["dim"])
    d.arrow(14, 18.5, 14, 14.6)
    d.text(20.5, 16.5, "고친다", size=9.5, color=P["dim"])


diagram("54-hash-name", draw, w=11, h=4.4, ymax=36.5)
