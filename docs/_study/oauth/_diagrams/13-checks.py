"""CH13 3절 ID 토큰의 값과 앱이 이미 아는 값을 견준다 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("서명", "맞는가", "발급자의 공개 키", "앱의 설정"),
    ("iss", "같은가", "믿기로 한 발급자", "앱의 설정"),
    ("aud", "들어 있는가", "우리 앱의 client_id", "앱의 설정"),
    ("exp", "지나지 않았는가", "지금 시각", "서버의 시계"),
    ("nonce", "같은가", "로그인을 시작할 때 만든 값", "브라우저의 세션"),
]


def draw(d):
    P = d.P
    d.box(1.5, 2, 25, 45, P["purple"])
    d.text(14, 43.8, "ID 토큰에 적힌 값", size=11.5)
    d.box(48.5, 2, 50, 45, P["blue"])
    d.text(73.5, 43.8, "앱이 이미 아는 값", size=11.5)
    for i, (claim, how, known, where) in enumerate(ROWS):
        y = 34.4 - i * 7.7
        d.box(4.5, y, 19, 5.6, P["bg"])
        d.text(14, y + 2.8, claim, size=11)
        d.arrow(24.2, y + 2.8, 50.8, y + 2.8, style="<|-|>")
        d.text(37.5, y + 4.9, how, size=10)
        d.box(51.5, y, 29, 5.6, P["bg"])
        d.text(66, y + 2.8, known, size=10.5)
        d.text(89.4, y + 2.8, where, size=10)


diagram("13-checks", draw, w=10.5, h=5.0, ymax=49)
