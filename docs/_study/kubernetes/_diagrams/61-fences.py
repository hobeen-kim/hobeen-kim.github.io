"""61장 1절: 통계 팀의 방에서 바깥으로 손대려는 네 가지를 네 울타리가 하나씩 막는다 (light/dark PNG)."""
from _common import diagram

# 하려는 일, 막는 울타리, 울타리의 색, 지키는 것
ROWS = [
    ("farm의 컨피그맵 지우기", "권한\n(롤바인딩)", "purple", "farm의\n오브젝트"),
    ("CPU를 혼자 다 잡기", "할당량", "purple", "노드의 자원"),
    ("farm-api 부르기", "네트워크 폴리시", "green", "farm의 파드"),
    ("노드의 파일 열기", "파드 보안\n(라벨)", "purple", "노드"),
]


def draw(d):
    P = d.P
    d.box(2, 2, 32, 41, P["chip"])
    d.text(18, 40, "stats: 통계 팀의 방", size=10.5)
    for i, (want, fence, color, kept) in enumerate(ROWS):
        y = 29.2 - i * 8.7
        d.box(4, y, 28, 6.6, P["blue"])
        d.text(18, y + 3.3, want, size=10)
        d.arrow(32.4, y + 3.3, 48.6, y + 3.3, color=P["orange"])
        d.box(49, y, 20, 6.6, P[color])
        d.text(59, y + 3.3, fence, size=10)
        d.box(80, y, 18, 6.6, P["gray"])
        d.text(89, y + 3.3, kept, size=10)
    d.text(59, 40, "울타리", size=10.5)
    d.text(89, 40, "지키는 것", size=10.5)


diagram("61-fences", draw, w=10.5, h=4.7, ymax=45)
