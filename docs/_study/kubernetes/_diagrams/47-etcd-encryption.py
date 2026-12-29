"""47장 3절: 저장할 때 암호화하면 etcd와 백업에는 잠긴 글자만 있고, API와 컨트롤 플레인 노드에서는 여전히 보인다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 컨트롤 플레인 노드
    d.box(30, 15, 45, 26, P["chip"])
    d.text(32, 38.4, "컨트롤 플레인 노드", size=11, ha="left")
    d.box(33, 21, 16, 11, P["purple"])
    d.text(41, 26.5, "API 서버", size=11)
    d.box(57, 21, 15, 11, P["brown"])
    d.text(64.5, 26.5, "etcd\n잠긴 글자", size=10.5)
    d.box(33, 33.4, 16, 3.6, P["gray"])
    d.text(41, 35.2, "열쇠 파일", size=9.5)
    d.arrow(49.4, 28, 56.6, 28)
    d.text(53, 30, "잠가서", size=9, color=P["dim"])
    d.arrow(56.6, 25, 49.4, 25)
    d.text(53, 22.9, "풀어서", size=9, color=P["dim"])

    # 백업
    d.box(83, 21, 14, 11, P["brown"])
    d.text(90, 26.5, "백업 파일\n잠긴 글자", size=10.5)
    d.arrow(72.4, 26.5, 82.6, 26.5)

    # 읽으려는 세 사람
    d.box(2, 21, 19, 11, P["gray"])
    d.text(11.5, 26.5, "시크릿을 읽을\n권한이 있는 사람", size=10)
    d.arrow(21.4, 26.5, 32.6, 26.5, color=P["orange"])
    d.text(25.6, 28.8, "보인다", size=9.5, color=P["orange"])

    d.box(31, 2, 20, 7.5, P["gray"])
    d.text(41, 5.75, "이 노드에 들어온 사람", size=10)
    d.arrow(41, 9.9, 41, 20.6, color=P["orange"])
    d.text(42, 12.4, "열쇠까지 보인다", size=9.5, color=P["orange"], ha="left")

    d.box(80, 2, 18, 7.5, P["gray"])
    d.text(89, 5.75, "백업을 가져간 사람", size=10)
    d.arrow(90, 9.9, 90, 20.6)
    d.text(88.8, 14.6, "읽지 못한다", size=9.5, color=P["dim"], ha="right")


diagram("47-etcd-encryption", draw, w=11, h=4.8, ymax=43)
