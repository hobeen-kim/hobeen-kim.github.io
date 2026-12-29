"""57장 1절: 고장을 만났을 때 어디부터 볼지 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("파드가 목록에 있나", "아니요", "만들지 못했다", "kubectl describe replicaset", "blue"),
    ("RESTARTS가 늘고 있나", "예", "떴다가 죽는다", "Last State, kubectl logs --previous", "blue"),
    ("STATUS가 Running인가", "아니요", "뜨기 전에 막혔다", "kubectl describe pod의 이벤트", "blue"),
    ("READY가 다 찼나", "아니요", "떠 있지만 준비되지 않았다", "프로브의 이벤트, kubectl logs", "blue"),
    ("부르면 답이 오나", "아니요", "가는 길에서 막혔다", "밖에서 안으로 한 걸음씩 (3절)", "green"),
]


def draw(d):
    P = d.P
    top, step, h = 44, 10.6, 7
    for i, (q, out, why, how, color) in enumerate(ROWS):
        y = top - i * step
        d.box(4, y, 30, h, P["gray"])
        d.text(19, y + h / 2, q, size=11.3)
        d.arrow(34.4, y + h / 2, 48.6, y + h / 2)
        d.text(41, y + h / 2 + 1.8, out, size=10, color=P["accent"])
        d.box(49, y, 47, h, P[color])
        d.text(72.5, y + h / 2 + 1.5, why, size=11)
        d.text(72.5, y + h / 2 - 1.7, how, size=9.6, color=P["dim"])
        if i < len(ROWS) - 1:
            d.arrow(19, y - 0.3, 19, y - step + h + 0.3)
            d.text(20.5, y - (step - h) / 2, "예" if out == "아니요" else "아니요", size=10, color=P["accent"], ha="left")


diagram("57-where-to-look", draw, w=10, h=5.4, ymax=52.6)
