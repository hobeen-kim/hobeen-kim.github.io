"""53장 4절: 락을 쥔 채 멈췄다 깨어난 일꾼의 낡은 쓰기를, 번호표를 견준 저장소가 거절하는 순서 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("53-late-worker", [
    ("a", "일꾼 1", "gray"),
    ("r", "락\n(Redis)", "chip"),
    ("d", "출고 파일\n(데이터베이스)", "purple"),
    ("b", "일꾼 2", "gray"),
], [
    msg("a", "r", "락을 건다(30초)"),
    ret("r", "a", "번호표 7"),
    act("a", "40초 동안 멈춘다", "brown"),
    act("r", "30초가 지나 락이 풀린다", "chip"),
    msg("b", "r", "락을 건다(30초)"),
    ret("r", "b", "번호표 8"),
    msg("b", "d", "8번: 215건"),
    phase("일꾼 1이 깨어난다. 아직 락을 쥔 줄 안다"),
    msg("a", "d", "7번: 214건", "orange"),
    ret("d", "a", "0행. 8번이 이미 적었다"),
], w=10)
