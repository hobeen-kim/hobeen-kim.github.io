"""CH39 4절 위층에서 지운 파일이 아래층에 남는 모습 (light/dark PNG)."""
from _common import diagram

LAYERS = [
    ("RUN rm .env", ".env를 지웠다는 표시", "chip"),
    ("RUN npm ci", "라이브러리", "blue"),
    ("COPY . .", "앱의 코드와 .env(비밀번호)", "brown"),
    ("FROM node", "바탕 이미지", "blue"),
]


def draw(d):
    P = d.P
    h, step, top = 6.4, 7.8, 25.6
    d.text(12, 34.6, "Dockerfile의 줄", size=11.5, color=P["dim"])
    d.text(45, 34.6, "이미지에 쌓인 층", size=11.5, color=P["dim"])
    for i, (line, what, color) in enumerate(LAYERS):
        y = top - i * step
        d.text(12, y + h / 2, line, size=12)
        d.box(25, y, 40, h, P[color], ec=P["orange"] if color == "brown" else None, lw=2.4 if color == "brown" else 1.4)
        d.text(45, y + h / 2, what, size=12)
    d.box(77, top - 0.6, 22, 7.6, P["gray"])
    d.text(88, top + 3.2, "컨테이너 안에서는\n보이지 않는다", size=11)
    d.box(77, top - 2 * step - 0.6, 22, 7.6, P["chip"], ec=P["orange"], lw=2.4)
    d.text(88, top - 2 * step + 3.2, "이미지를 풀면\n그대로 나온다", size=11)
    d.arrow(65.6, top + 3.2, 76.6, top + 3.2)
    d.arrow(65.6, top - 2 * step + 3.2, 76.6, top - 2 * step + 3.2, color=P["orange"])


diagram("39-image-layers", draw, w=10.5, h=3.9, ymax=37)
