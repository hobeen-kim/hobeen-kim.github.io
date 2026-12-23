"""CH73 1절 개발 단계마다 할 보안 활동과 도구 (light/dark PNG)."""
from _common import diagram

PHASES = [
    ("요구사항 분석", "지킬 것을\n요구사항에 적는다", None),
    ("설계", "위협 모델링,\n20항목을 정한다", None),
    ("구현", "시큐어 코딩,\n49개 약점을 피한다", "SAST, SCA"),
    ("시험", "모의해킹,\n지어낸 자료로 시험", "DAST, 퍼징,\n웹 프록시"),
    ("배포와 운영", "환경 분리,\n패치와 대응", "DAST와 SCA를\n되풀이한다"),
]


def draw(d):
    P = d.P
    left, w, step = 12, 14.6, 17.6
    for label, y in (("단계", 35), ("보안에서\n할 일", 20.5), ("도구", 6)):
        d.text(5.4, y, label, size=11.5, color=P["dim"])
    for i, (name, work, tool) in enumerate(PHASES):
        x = left + i * step
        d.box(x, 31, w, 8, P["blue"])
        d.text(x + w / 2, 35, name, size=12.5, weight="bold")
        if i < len(PHASES) - 1:
            d.arrow(x + w + 0.3, 35, x + step - 0.3, 35)
        d.box(x, 15.5, w, 10, P["chip"], ec=P["accent"])
        d.text(x + w / 2, 20.5, work, size=11)
        if tool:
            d.box(x, 1.5, w, 9, P["purple"])
            d.text(x + w / 2, 6, tool, size=11)


diagram("73-sdlc", draw, w=12, h=4.6, ymax=42)
