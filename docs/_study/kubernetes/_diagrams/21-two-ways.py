"""21장 2절: 컨피그맵의 키가 환경 변수의 이름이 되거나 파일의 이름이 된다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    rows = [
        (24.5, "컨피그맵 farm-config", "GREETING: 새싹농장에 …", "envFrom", "파드 farm-api", "환경 변수", "GREETING=새싹농장에 …", 19),
        (3, "컨피그맵 farm-web", "default.conf: server { …", "volumes", "파드 farm-web", "폴더 /etc/nginx/conf.d", "default.conf", 19),
    ]
    for y, cm, data, how, pod, place, inside, h in rows:
        d.box(2, y + 2.5, 33, 14, P["brown"])
        d.text(18.5, y + 13.3, cm, size=10.5)
        d.box(4.5, y + 4.5, 28, 6, P["bg"])
        d.text(18.5, y + 7.5, data, size=9.5)

        d.arrow(35.8, y + 9.5, 56.2, y + 9.5)
        d.text(46, y + 11.8, how, size=10, color=P["dim"])

        d.box(57, y, 41, h, P["chip"])
        d.text(77.5, y + 16.4, pod, size=10.5)
        d.box(59.5, y + 1.8, 36, 12.2, P["blue"])
        d.text(77.5, y + 11.4, place, size=9.5)
        d.box(62, y + 3.4, 31, 5.6, P["bg"])
        d.text(77.5, y + 6.2, inside, size=9.5)


diagram("21-two-ways", draw, w=10.5, h=4.8, ymax=45.5)
