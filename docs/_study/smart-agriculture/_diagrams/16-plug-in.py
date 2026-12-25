"""16장 3절: 살포기를 꽂은 뒤 화면이 뜨고, 밭에서 말을 주고받는 차례."""
from _common import act, msg, phase, sequence

sequence("16-plug-in", [
    ("tr", "트랙터의\n제어 장치", "brown"),
    ("im", "비료 살포기", "brown"),
    ("ui", "운전석 화면", "blue"),
    ("tc", "작업 관리자\n(TC)", "purple"),
], [
    act("im", "주소를 하나 맡는다", "brown"),
    msg("ui", "im", "화면이 여기 있다"),
    msg("im", "ui", "내 화면과 단추"),
    act("ui", "살포기의 화면을 띄운다", "blue"),
    msg("im", "tc", "폭 2.4 m, 뿌리는 양을 바꿀 수 있다"),
    phase("밭에 들어서면"),
    msg("tr", "im", "1초에 0.97 m"),
    msg("tc", "im", "여기는 1 ha에 150 kg"),
    msg("im", "tc", "실제로는 148 kg"),
], w=9.5)
