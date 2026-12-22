"""CH04 4절 고객사 둘을 나눠 담는 세 가지 방법 (light/dark PNG)."""
from _common import diagram

W, GAP, X0 = 30.4, 3.2, 1.2


def customer(d, x, y, w, h, name, inside):
    P = d.P
    d.box(x, y, w, h, P["blue"])
    d.text(x + w / 2, y + h - 2.3, name, size=10.2)
    d.text(x + w / 2, y + (h - 3.6) / 2 + 0.2, inside, size=9.4, color=P["text"])


def draw(d):
    P = d.P
    titles = ["Realm을 나눈다", "그룹으로 묶는다", "Organizations를 쓴다"]
    for i, title in enumerate(titles):
        x = X0 + (W + GAP) * i
        d.text(x + W / 2, 41.4, title, size=12)
        if i == 0:
            for k, name in enumerate(("초록영농조합", "햇살농협")):
                bx = x + k * (W / 2 + 0.5)
                bw = W / 2 - 0.5
                d.box(bx, 3, bw, 35, P["bg"], ec=P["accent"], lw=1.8)
                d.text(bx + bw / 2, 35.2, "Realm", size=9.6, color=P["dim"])
                customer(d, bx + 1.2, 19.4, bw - 2.4, 13, name, "사용자")
                d.box(bx + 1.2, 5, bw - 2.4, 12.4, P["purple"])
                d.text(bx + bw / 2, 11.2, "앱 등록, 키,\n로그인 규칙", size=9.6)
            continue
        d.box(x, 3, W, 35, P["bg"], ec=P["accent"], lw=1.8)
        d.text(x + W / 2, 35.2, "Realm 하나", size=9.6, color=P["dim"])
        inside = "사용자" if i == 1 else "구성원, 도메인,\n로그인 서버"
        for k, name in enumerate(("초록영농조합", "햇살농협")):
            customer(d, x + 1.4 + k * (W / 2 - 0.4), 19.4, W / 2 - 2.4, 13, name, inside)
        d.box(x + 1.4, 5, W - 2.8, 12.4, P["purple"])
        d.text(x + W / 2, 11.2, "앱 등록, 키, 로그인 규칙", size=9.6)


diagram("04-customers", draw, w=11.4, h=4.8, ymax=44)
