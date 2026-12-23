"""CH16 2절 키 캡슐화(KEM): 비밀값과 캡슐이 한꺼번에 나온다. 크기는 ML-KEM-768 (light/dark PNG)."""
from _common import act, msg, note, sequence

sequence("16-kem", [
    ("j", "준호", "gray"),
    ("m", "민지", "gray"),
], [
    act("j", "공개키와 개인키를 만든다", "purple"),
    msg("j", "m", "공개키 (1,184바이트)"),
    act("m", "공개키로 비밀값과\n캡슐을 함께 만든다", "purple"),
    msg("m", "j", "캡슐 (1,088바이트)"),
    act("j", "개인키로 캡슐을 열어\n비밀값을 꺼낸다", "purple"),
    note("j", "m", "두 사람이 똑같은 32바이트 비밀값을 갖는다"),
], w=8.6)
