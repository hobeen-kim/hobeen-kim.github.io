"""CH50 2절 4단계 핸드셰이크 (light/dark PNG)."""
from _common import sequence, msg, note

sequence("50-four-way", [
    ("s", "준호의 휴대폰\n(단말)", "gray"),
    ("a", "공유기", "blue"),
], [
    note("s", "a", "둘 다 비밀번호와 SSID로 같은 PMK를 계산해 두었다"),
    msg("a", "s", "공유기의 난수"),
    note("s", "a", "휴대폰: 난수 둘과 MAC 주소 둘을 PMK에 섞어 PTK를 만든다"),
    msg("s", "a", "휴대폰의 난수 + MIC"),
    note("s", "a", "공유기: 똑같이 PTK를 만들고 MIC가 맞는지 본다"),
    msg("a", "s", "암호화한 그룹 키 + MIC"),
    msg("s", "a", "받았다는 확인 + MIC"),
    note("s", "a", "이제부터 프레임을 PTK로 암호화한다"),
], w=9.5)
