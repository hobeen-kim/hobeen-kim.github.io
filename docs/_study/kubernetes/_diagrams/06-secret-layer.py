"""06장 5절: 지운 토큰이 아래층에 그대로 남는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 3, 52, 32, P["chip"])
    d.text(28, 32, "이미지에 쌓인 층", size=11.5)
    rows = [(22, "RUN rm /tmp/token.txt", "token.txt를 가린다는 표시", None),
            (13.2, "COPY token.txt /tmp/", "token.txt (tok-1234)", "orange"),
            (4.4, "FROM python:3.14-alpine", "파이썬과 알파인", None)]
    for y, cmd, body, ec in rows:
        d.box(4.5, y, 47, 7.4, P["brown"], ec=P[ec] if ec else None, lw=2.4 if ec else 1.4)
        d.text(28, y + 5, cmd, size=10)
        d.text(28, y + 2.2, body, size=9.5, color=P["orange"] if ec else P["text"])

    d.box(73, 21.4, 25, 8.6, P["blue"])
    d.text(85.5, 25.7, "컨테이너 안\ntoken.txt가 안 보인다", size=10)
    d.box(73, 8.6, 25, 8.6, P["gray"])
    d.text(85.5, 12.9, "층을 따로 꺼내 본 사람\ntok-1234를 읽는다", size=10)
    d.arrow(54.6, 25.7, 72.2, 25.7)
    d.text(63.4, 27.8, "docker run", size=9.5, color=P["accent"])
    d.arrow(54.6, 15.4, 72.2, 13.4, color=P["orange"])
    d.text(63.4, 17.4, "docker save", size=9.5, color=P["orange"])


diagram("06-secret-layer", draw, w=11, h=4.2, ymax=37)
