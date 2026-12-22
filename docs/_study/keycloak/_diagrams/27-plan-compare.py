"""CH27 5절 코드, 상태 파일, 서버를 Terraform이 견주고 맞추는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 24, 22, 12, P["gray"])
    d.text(13, 30, "코드 (main.tf)\n있어야 할 모습", size=10.6)
    d.box(39, 24, 22, 12, P["blue"])
    d.text(50, 30, "Terraform", size=12)
    d.box(76, 24, 22, 12, P["purple"])
    d.text(87, 30, "saessak Realm\n지금 모습", size=10.6)
    d.box(39, 4, 22, 11, P["chip"])
    d.text(50, 9.5, "상태 파일\nfarm_web = eb140472-…", size=10)
    d.box(76, 4, 22, 11, P["gray"])
    d.text(87, 9.5, "관리 콘솔\n(소라)", size=10.6)
    d.arrow(24.5, 30, 38.4, 30)
    d.text(31.4, 32.2, "읽는다", size=9.6, color=P["dim"])
    d.arrow(75.5, 32.8, 61.6, 32.8)
    d.text(68.5, 35.2, "plan: 견준다", size=9.6, color=P["dim"])
    d.arrow(61.6, 27.2, 75.5, 27.2)
    d.text(68.5, 24.6, "apply: 맞춘다", size=9.6, color=P["dim"])
    d.arrow(50, 23.6, 50, 15.5, style="<|-|>")
    d.text(51.5, 19.6, "이름과 ID를 잇는다", size=9.6, color=P["dim"], ha="left")
    d.arrow(87, 15.5, 87, 23.5, color=P["orange"])
    d.text(88.5, 19.6, "손으로 바꾼다", size=9.6, color=P["orange"], ha="left")


diagram("27-plan-compare", draw, w=10, h=3.9, ymax=39)
