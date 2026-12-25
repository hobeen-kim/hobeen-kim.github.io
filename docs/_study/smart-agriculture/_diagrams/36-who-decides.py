"""36장 2절: 세 가지 물건의 약속을 누가 적고, 누가 시험하고, 무엇이 지키게 하나(2026년 12월)."""
from _common import diagram

ROWS = [
    ("트랙터와 콤바인", "농식품부의 검정기준\n(바탕은 ISO 18497 같은 국제 표준)", "한국농업기술진흥원", "법\n통과하지 못하면 팔 수 없다", "law"),
    ("온실의 센서와 제어기", "국가표준 KS X 3265~3288\n(국립전파연구원)", "한국농업기술진흥원", "보조 사업의 조건\n제 돈으로 살 때는 상관없다", "aid"),
    ("트랙터와 작업기의 말", "국제 표준 ISO 11783\n(ISOBUS)", "농기계 업계 단체 AEF가\n맡긴 시험소 다섯 곳", "없다\n사는 사람이 묻는다", "none"),
]


def draw(d):
    P = d.P
    for x, title in ((36, "적는다"), (62, "시험한다"), (87, "지키게 한다")):
        d.text(x, 38.4, title, size=13, weight="bold", color=P["dim"])
    for i, (name, write, test, force, kind) in enumerate(ROWS):
        y = 26.2 - i * 11.6
        d.text(20.5, y + 4.4, name, size=12, ha="right")
        d.box(23, y, 26, 8.8, P["purple"])
        d.text(36, y + 4.4, write, size=10.6)
        d.arrow(49.3, y + 4.4, 52.7, y + 4.4)
        d.box(53, y, 18, 8.8, P["blue"])
        d.text(62, y + 4.4, test, size=10.6)
        color = {"law": P["accent"], "aid": P["violet"], "none": P["orange"]}[kind]
        d.arrow(71.3, y + 4.4, 75.7, y + 4.4, color=color, ls="-" if kind == "law" else "--")
        d.box(76, y, 22.5, 8.8, P["green"] if kind == "law" else P["chip"], ec=color, lw=2)
        d.text(87.25, y + 4.4, force, size=10.6)


if __name__ == "__main__":
    diagram("36-who-decides", draw, w=11.6, h=4.9, ymax=41)
