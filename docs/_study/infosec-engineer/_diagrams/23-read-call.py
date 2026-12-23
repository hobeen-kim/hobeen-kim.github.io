"""CH23 1절 프로그램이 사진 한 장을 읽을 때 시스템 호출과 인터럽트가 오가는 차례 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("23-read-call", [
    ("p", "resize\n(사용자 모드)", "gray"),
    ("k", "커널\n(커널 모드)", "blue"),
    ("d", "디스크", "green"),
], [
    msg("p", "k", "시스템 호출: 사진을 열어 달라"),
    act("k", "resize가 읽어도 되는\n파일인지 검사한다", "purple"),
    ret("k", "p", "열었다. 번호는 3"),
    msg("p", "k", "시스템 호출: 3번을 읽어 달라"),
    msg("k", "d", "사진이 든 자리를 읽어라"),
    note("p", "d", "그동안 resize는 기다리고, CPU는 다른 프로그램을 돌린다"),
    msg("d", "k", "인터럽트: 다 읽었다"),
    ret("k", "p", "사진의 내용"),
])
