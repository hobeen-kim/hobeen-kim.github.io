"""CH52 3절 SSH의 세 층이 차례로 하는 일 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note, phase

sequence("52-ssh-steps", [
    ("c", "소라의 PC\n(ssh)", "gray"),
    ("s", "web\n(sshd)", "blue"),
], [
    phase("전송 계층: 암호화한 통로를 만든다"),
    msg("c", "s", "쓸 수 있는 암호의 목록, 디피-헬먼 공개값"),
    ret("s", "c", "디피-헬먼 공개값, 호스트 키와 서명"),
    act("c", "호스트 키가 known_hosts에 적힌 것과 같은지 본다"),
    note("c", "s", "여기부터 모두 암호화된다"),
    phase("사용자 인증 계층: 누구인지 확인한다"),
    msg("c", "s", "sora, 공개키와 서명 (또는 비밀번호)"),
    act("s", "authorized_keys에 있는 키인지 본다"),
    ret("s", "c", "허용"),
    phase("연결 계층: 통로 하나를 나눠 쓴다"),
    msg("c", "s", "셸, 파일 전송(SFTP), 포트 전달"),
], w=9.5)
