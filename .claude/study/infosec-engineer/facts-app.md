# 사실 조사: 어플리케이션 보안, 침해사고와 포렌식, 이름난 취약점 (61~75장)

확인한 날은 2026-12-22다. 장 번호는 이날의 toc.md를 따른다. 목차 리뷰로 "API 보안과 웹 방화벽"이 새 장이 되면 뒤의 번호가 밀릴 수 있으니, 번호가 다르면 아래 표의 제목으로 찾는다.

읽는 법

- 출처는 문장 끝 괄호나 표 아래에 적었다. RFC는 번호만 적었고 주소는 모두 `https://www.rfc-editor.org/rfc/rfcNNNN.html` 꼴이다.
- **앞선 조사**: 이 저장소의 다른 사실 파일에서 가져온 것이다. 파일과 절을 함께 적었다.
- **[실습 확인]**: 함께 쓰는 실습 컨테이너(록키 리눅스 9.9, httpd 2.4.62, vsftpd 3.0.5, BIND 9.16.50, OpenSSL 3.5.10)에서 파일을 바꾸지 않고 읽거나 문법만 검사해 본 것이다.
- **직접 확인**: 이 컴퓨터에서 임시로 돌려 보고 지운 것이다(httpd 2.4.67, JDK 17).
- **[재확인]** 표시는 모두 뗐다. 2026-12-22에 꾸미지 않은 방법으로 다시 확인했다(O-1).
- "KISA 2026 가이드"는 「2026 주요정보통신기반시설 기술적 취약점 분석ㆍ평가 방법 상세가이드」(2025-12-24 게시, https://www.kisa.or.kr/2060204/form?postSeq=22)다. 항목의 번호와 이름, 양호 기준의 값만 옮겼고 문장은 옮기지 않았다(까닭은 O-1).
- 예로 든 설정과 로그의 이름과 주소는 모두 새로 지은 것이다(집필 지침의 새싹농장 전산망).

## 0. 장마다 볼 곳

| 장 | 제목 | 이 파일의 절 |
|---|---|---|
| 61 | FTP와 파일 전송 보안 | A |
| 62 | 이메일의 길과 암호화 | B-1, B-2, B-3, Q-5 |
| 63 | 스팸과 메일 서버 보안 | B-4 ~ B-8, Q-5 |
| 64 | HTTP와 TLS | C |
| 65 | 웹 서버 보안 설정과 로그 | D, Q-4 |
| 66 | 인젝션 공격 | E-1, E-2, E-4 |
| 67 | XSS, CSRF와 그 밖의 웹 공격 | E-1, E-3, E-4 |
| 68 | 소프트웨어 개발 보안 | F, Q-3 |
| 새 장 | API 보안과 웹 방화벽 | Q-1, Q-2, E-5 |
| 69 | DHCP와 DNS | G-1 ~ G-4 |
| 70 | DNS 공격과 방어 | G-5 ~ G-8, Q-6 |
| 71 | 데이터베이스 보안 | H, Q-7 |
| 72 | 전자상거래 보안 | I |
| 73 | 침해사고 대응 | J-1 ~ J-4 |
| 74 | 디지털 포렌식 | J-5 ~ J-12 |
| 75 | 이름난 취약점과 자바 보안 | K, L, Q-8 |
| 모든 장 | | M(교재와 달라진 것), N(헷갈리는 짝), O(미확인), P(올리기 직전에 볼 것) |

---

## A. FTP와 파일 전송 (61장)

### A-1. 두 연결과 두 방식

FTP는 명령을 주고받는 제어 연결과 파일이 오가는 데이터 연결을 따로 쓴다. 제어 연결은 세션 내내 열려 있고, 데이터 연결은 파일이나 목록을 하나 보낼 때마다 새로 열린다(RFC 959, 1985-10, 인터넷 표준).

| | 능동(active) | 수동(passive) |
|---|---|---|
| 제어 연결 | 클라이언트의 임의 포트 → 서버 21 | 같다 |
| 데이터에 쓸 포트를 정해 알려 주는 쪽 | 클라이언트(`PORT`) | 서버(`PASV`의 응답 227) |
| 데이터 연결을 거는 쪽 | **서버 20** → 클라이언트가 알려 준 포트 | **클라이언트의 임의 포트** → 서버가 알려 준 포트 |
| 방화벽에서 막히기 쉬운 곳 | 클라이언트 쪽(밖에서 안으로 거는 연결이 된다) | 서버 쪽(높은 번호의 포트를 열어 두어야 한다) |
| 대책 | 수동으로 바꾼다 | 서버에서 수동 포트의 범위를 좁게 정하고 그 범위만 연다 |

- 순서(능동): ① 클라이언트가 21번에 접속해 로그인 ② `PORT 192,168,30,11,19,137` ③ `RETR 파일` ④ 서버의 20번이 192.168.30.11의 5001번으로 접속.
- 순서(수동): ① 21번에 접속해 로그인 ② `PASV` ③ 서버가 `227 Entering Passive Mode (192,168,10,40,195,80)` ④ 클라이언트가 192.168.10.40의 50000번으로 접속 ⑤ `RETR 파일`.
- **포트 계산**: 여섯 숫자의 앞 넷은 IP 주소, 뒤 둘 p1, p2로 포트 = p1 × 256 + p2. 위의 19,137은 19 × 256 + 137 = 5001, 195,80은 195 × 256 + 80 = 50000이다. 실기에서 셈으로 묻기 좋은 자리다.
- IPv6까지 쓰는 명령은 EPRT와 EPSV다(RFC 2428). `EPSV`의 응답은 229이고 포트만 알려 준다. 방화벽과 NAT 뒤에서는 수동을 권한다(RFC 1579, 2428).

### A-2. 명령과 응답 번호 (RFC 959)

응답의 첫 자리: 1 시작했다(예비), 2 끝났다, 3 더 필요하다, 4 잠깐 안 된다, 5 안 된다. 둘째 자리: 0 문법, 1 정보, 2 연결, 3 인증, 5 파일 시스템. 이 규칙만 알면 처음 보는 번호도 읽힌다.

| 명령 | 하는 일 | 대표 응답 |
|---|---|---|
| USER / PASS | 사용자 이름 / 비밀번호 | 331(비밀번호를 달라) / 230(로그인됨), 530(로그인 안 됨) |
| PORT / PASV | 능동 / 수동 | 200 / 227 |
| TYPE | 전송 형식(A 글자, I 이진) | 200 |
| LIST / NLST | 목록 / 이름만 | 150 → 226 |
| RETR / STOR | 내려받기 / 올리기 | 150(또는 125) → 226 |
| CWD / PWD / MKD / RMD | 옮기기 / 지금 위치 / 만들기 / 지우기 | 250 / 257 / 257 / 250 |
| DELE | 파일 지우기 | 250 |
| RNFR → RNTO | 이름 바꾸기(두 번에 나눠) | 350 → 250 |
| SYST / STAT / NOOP | 시스템 종류 / 상태 / 아무것도 안 함 | 215 / 211 / 200 |
| SITE | 서버마다 다른 추가 명령 | 200 |
| QUIT | 끝내기 | 221 |

| 번호 | 뜻 | 번호 | 뜻 |
|---|---|---|---|
| 150 | 데이터 연결을 열려고 한다 | 421 | 서비스할 수 없어 끊는다 |
| 220 | 새 사용자를 받을 준비 | 425 | 데이터 연결을 열 수 없다 |
| 221 | 제어 연결을 닫는다 | 426 | 연결이 끊겨 전송이 멈췄다 |
| 226 | 데이터 연결을 닫는다(전송 끝) | 450 | 파일을 쓸 수 없다(사용 중) |
| 227 | 수동 방식으로 들어간다 | 500, 501 | 명령, 인자의 문법 오류 |
| 230 | 로그인됨 | 530 | 로그인하지 않았다 |
| 250 | 파일 작업 끝 | 550 | 파일이 없거나 권한이 없다 |
| 331 | 이름은 맞다, 비밀번호를 달라 | 553 | 쓸 수 없는 파일 이름 |

### A-3. TFTP, FTPS, SFTP

| | FTP | TFTP | FTPS | SFTP |
|---|---|---|---|---|
| 전송 계층 | TCP | **UDP** | TCP + TLS | TCP + SSH |
| 포트 | 21(제어), 20(능동의 데이터) | **69** | 명시적 21, **암시적 990(제어)과 989(데이터)** | **22** |
| 연결의 수 | 둘 | 연결이 없다. 512바이트씩 보내고 확인 | 둘 | 하나 |
| 로그인 | 있다(익명도 된다) | **없다** | 있다 | 있다(SSH의 비밀번호나 공개키) |
| 암호화 | 없다 | 없다 | TLS | SSH |
| 문서 | RFC 959 | RFC 1350 | RFC 4217 | RFC가 되지 못한 초안(draft-ietf-secsh-filexfer) |

- TFTP의 메시지 다섯: 1 RRQ(읽기 요청), 2 WRQ(쓰기 요청), 3 DATA, 4 ACK, 5 ERROR. 첫 요청만 69번으로 가고 그다음은 서로 고른 임의 포트를 쓴다(RFC 1350). 디스크 없는 장비의 부팅이나 네트워크 장비의 설정 백업에 쓰인다.
- FTPS의 **명시적** 방식은 21번에서 평문으로 시작해 `AUTH TLS`(응답 234)로 암호화를 켜고 `PBSZ 0`, `PROT P`로 데이터 연결까지 암호화한다. `PROT C`면 데이터는 평문이다. RFC 4217은 명시적 방식만 정의한다. **암시적** 방식은 처음부터 TLS로 붙고, 990과 989는 IANA에 등록된 번호다(https://www.iana.org/assignments/service-names-port-numbers/).
- 무엇이 다른가: **FTPS는 FTP에 TLS를 입힌 것이고, SFTP는 이름만 비슷한 SSH의 파일 전송이다.** SFTP는 FTP 명령(PORT, PASV)을 쓰지 않고 방화벽에서 22번 하나만 열면 된다.

### A-4. FTP를 노리는 공격과 막는 법

| 위협 | 원리 | 알아보기 | 막기 |
|---|---|---|---|
| **바운스 공격** | `PORT` 명령에 자기 주소가 아니라 제3자의 주소와 포트를 적는다. 서버가 그곳으로 대신 접속하므로 공격자의 주소가 숨고, 서버를 통해 포트가 열렸는지 알아내거나 방화벽을 넘는다 | 제어 연결의 상대와 `PORT`의 주소가 다르다. 1024 미만 포트를 가리킨다 | 다른 주소로 가는 데이터 연결을 거절, 1024 미만 포트 거절(응답 504), 능동 방식 끄기, 올린 파일을 바로 내려받지 못하게 하기 (RFC 2577) |
| 스니핑 | 아이디와 비밀번호와 파일이 평문이다 | 패킷에 `USER`, `PASS`가 보인다 | SFTP나 FTPS로 바꾼다 |
| 무차별 대입 | 로그인을 되풀이한다 | 530이 잇따른다 | 실패 3~5회에서 421로 끊기, 응답 늦추기, 계정마다 접근 제한 (RFC 2577) |
| 사용자 이름 알아내기 | 없는 사용자에게 다른 답을 주면 계정 목록이 드러난다 | `USER`만 되풀이 | 없는 사용자에게도 331로 답한다 (RFC 2577) |
| 익명 FTP 악용 | 로그인 없이 올리고 내려받는다 | 로그의 접근 방식이 `a` | 익명 접속을 끄고, 꼭 필요하면 쓰기를 막는다 |
| 데이터 포트 훔치기 | 수동 포트가 차례로 늘면 다음 번호를 맞혀 먼저 붙는다 | | 포트를 무작위로 고르고 두 연결의 상대 주소를 견준다 (RFC 2577) |
| TFTP 악용 | 로그인이 없어 이름만 알면 받아 간다 | 69/UDP 요청 | 끈다. 꼭 쓰면 전용 디렉터리로 가두고 방화벽으로 좁힌다 |

### A-5. vsftpd의 보안 설정 (최신판 3.0.5, 2021-08)

"프로그램 기본"은 설정 파일에 그 줄이 없을 때의 값이고, "록키 9"은 패키지의 설정 파일에 적혀 있는 값이다 [실습 확인]. 둘이 다르다는 것이 함정이다.

| 설정 | 프로그램 기본 | 록키 9의 파일 | 뜻 |
|---|---|---|---|
| anonymous_enable | **YES** | NO | 익명 접속 |
| local_enable | NO | YES | 서버 계정으로 로그인 |
| write_enable | NO | YES | 올리기, 지우기 같은 쓰기 명령 |
| anon_upload_enable, anon_mkdir_write_enable | NO | 없음 | 익명의 올리기, 디렉터리 만들기 |
| chroot_local_user | NO | 없음 | YES면 로그인한 사용자를 자기 홈에 가둔다 |
| chroot_list_enable, chroot_list_file | NO | 없음 | 목록에 적힌 사용자만 가둔다. **chroot_local_user=YES와 함께 켜면 뜻이 뒤집혀 목록의 사용자만 풀어 준다** |
| userlist_enable | NO | YES | user_list를 본다 |
| userlist_deny | YES | 없음 | YES면 목록의 사용자를 비밀번호도 묻지 않고 거절, NO면 목록의 사용자만 허용 |
| xferlog_enable | NO | YES | 전송 기록을 남긴다 |
| xferlog_std_format | NO | YES | YES면 xferlog 형식(`/var/log/xferlog`), NO면 vsftpd 형식(`/var/log/vsftpd.log`) |
| port_enable / pasv_enable | YES / YES | 없음 | 능동 / 수동을 허용 |
| port_promiscuous / pasv_promiscuous | NO / NO | 없음 | YES면 데이터 연결의 상대 주소를 확인하지 않는다. **NO로 두어야 바운스 공격을 막는다** |
| pasv_min_port, pasv_max_port | 0(아무 포트) | 없음 | 수동 포트의 범위. 방화벽과 함께 정한다 |
| connect_from_port_20 | NO | YES | 능동에서 20번을 쓴다 |
| ftpd_banner | 없음(판 정보가 나온다) | 없음 | 첫 인사말을 바꾼다 |
| max_login_fails | 3 | 없음 | 이만큼 틀리면 끊는다 |
| idle_session_timeout | 300 | 없음 | 명령이 없으면 끊는 시간(초) |
| local_umask | 077 | 022 | 올린 파일의 권한 |
| max_clients, max_per_ip | 0(제한 없음) | 없음 | 동시 접속 수 |
| ssl_enable | NO | 없음 | FTPS를 켠다. force_local_logins_ssl과 force_local_data_ssl은 기본이 YES |
| implicit_ssl | NO | 없음 | 암시적 FTPS |
| tcp_wrappers | NO | 없음 | `/etc/hosts.allow`, `hosts.deny`를 본다 |

출처: https://security.appspot.com/vsftpd/vsftpd_conf.html , https://security.appspot.com/vsftpd.html , 3.0.5의 소스. 3.0.4부터 TLS 1.2 이상만 기본으로 켜지는데(ssl_tlsv1=NO) 누리집의 설명서는 옛 판이라 YES로 적혀 있다(불일치).

### A-6. ProFTPD의 보안 설정

안정판 1.3.9g, 다음 판의 후보 1.3.10rc7(2026-12-16).

| 지시자 | 기본 | 뜻 |
|---|---|---|
| RootLogin | off | root 로그인 |
| UseFtpUsers | on | `/etc/ftpusers`에 있으면 거절 |
| RequireValidShell | on | `/etc/shells`에 없는 셸이면 거절 |
| DefaultRoot | 없음 | `DefaultRoot ~`로 홈에 가둔다(chroot) |
| AllowForeignAddress | off | 데이터 연결의 주소가 제어 연결과 다르면 거절한다. **바운스 공격 대책** |
| MaxLoginAttempts | 3 | 이만큼 틀리면 끊는다 |
| ServerIdent | on | 첫 인사말에 이름과 판을 보인다. `ServerIdent off`로 숨긴다 |
| PassivePorts | 없음 | 수동 포트의 범위 |
| MaxClients, TimeoutIdle | 제한 없음, 600초 | 동시 접속, 놀고 있는 연결 |
| TransferLog | `/var/log/xferlog` | 전송 기록 |
| `<Limit LOGIN>` | 없음 | 주소나 사용자로 로그인을 좁힌다(Order, Allow from, Deny from, AllowUser, DenyAll) |

출처: http://www.proftpd.org/docs/modules/mod_core.html , http://www.proftpd.org/docs/modules/mod_auth.html

### A-7. ftpusers와 user_list

| | ftpusers | user_list |
|---|---|---|
| 보는 쪽 | PAM(`/etc/pam.d/vsftpd`의 `pam_listfile.so item=user sense=deny file=/etc/vsftpd/ftpusers`) [실습 확인] | vsftpd 자신 |
| 뜻 | **언제나 거부 목록** | `userlist_deny=YES`면 거부 목록, `NO`면 **허용 목록** |
| 거절하는 때 | 비밀번호를 받은 뒤 인증 단계 | 비밀번호를 묻기 전 |
| 켜는 설정 | 따로 없다(PAM 설정에 이미 있다) | `userlist_enable=YES` |

- 그래서 user_list의 허용 목록에 이름을 넣어도 ftpusers에 같은 이름이 있으면 로그인되지 않는다. 두 목록을 함께 본다.
- 록키 9의 ftpusers에는 root, bin, daemon 같은 시스템 계정이 처음부터 들어 있다 [실습 확인].
- 불일치: KISA 2026 가이드는 userlist_enable이 NO면 ftpusers를, YES면 user_list를 쓴다고 둘 중 하나처럼 설명한다. 실제 패키지는 PAM이 ftpusers를 늘 본다(https://src.fedoraproject.org/rpms/vsftpd/raw/rawhide/f/vsftpd.user_list). 시험에서 "root의 접속을 막는 파일"을 물으면 ftpusers로 답하는 것이 두 설명 모두에 맞는다.

### A-8. xferlog 한 줄 읽기

```text
Tue Dec 22 10:15:02 2026 3 198.51.100.23 1048576 /pub/farm-map.zip b _ o a guest@ ftp 0 * c
```

| 칸 | 예 | 뜻 |
|---|---|---|
| 1 | Tue Dec 22 10:15:02 2026 | 전송이 끝난 시각(빈칸으로 다섯 토막) |
| 2 | 3 | 걸린 시간(초) |
| 3 | 198.51.100.23 | 상대 호스트 |
| 4 | 1048576 | 보낸 바이트 |
| 5 | /pub/farm-map.zip | 파일 이름(빈칸은 _로 바뀐다) |
| 6 | b | 전송 형식. a 글자, b 이진 |
| 7 | _ | 특수 동작. C 압축, U 압축 풂, T tar로 묶음, _ 없음 |
| 8 | **o** | 방향. **o 서버에서 나감(내려받기), i 들어옴(올리기)**, d 지움 |
| 9 | **a** | 접근 방식. **a 익명, g 손님(guest), r 실제 계정** |
| 10 | guest@ | 사용자 이름. 익명이면 비밀번호 자리에 적은 글(보통 메일 주소) |
| 11 | ftp | 서비스 이름 |
| 12 | 0 | 인증 방법. 0 없음, 1 RFC 931 |
| 13 | * | 인증된 사용자 ID. 없으면 * |
| 14 | **c** | 끝난 상태. **c 완료, i 미완료** |

- 읽는 요령: 뒤에서부터 본다. 마지막이 c인지, 방향이 i인지(누가 올렸나), 접근 방식이 a인지(익명인가)를 차례로 본다.
- 방향의 o와 i는 **서버를 기준으로** 한다. 사용자가 내려받으면 서버에서 나가므로 o다.
- 출처: https://raw.githubusercontent.com/proftpd/proftpd/master/src/xferlog.5.in , vsftpd 3.0.5의 logging.c. 손님(g)의 표시는 문서에 따라 빠져 있지만 vsftpd 소스에 있다.

### A-9. 점검 항목 (KISA 2026 가이드)

| 번호 | 항목 | 등급 | 볼 것 |
|---|---|---|---|
| U-35 | 공유 서비스의 익명 접근 제한 | 상 | anonymous_enable=NO, ProFTPD의 Anonymous 구역 없음 |
| U-44 | tftp, talk 서비스 비활성화 | 상 | 서비스가 꺼져 있나 |
| U-53 | FTP 서비스 정보 노출 제한 | 하 | ftpd_banner, ServerIdent off |
| U-54 | 암호화되지 않는 FTP 비활성화 | 중 | 끄거나 SFTP, FTPS로 바꾼다 |
| U-55 | FTP 계정 shell 제한 | 중 | ftp 계정의 셸이 `/bin/false`나 `/sbin/nologin` |
| U-56 | FTP 서비스 접근 제어 설정 | 하 | ftpusers의 소유자 root, 권한 640 이하, 접근 IP 제한 |
| U-57 | Ftpusers 파일 설정 | 중 | root가 목록에 있나 |

2021년 고시의 번호와 다르다. 옛 번호는 M-1을 본다.

---

## B. 메일 (62, 63장)

### B-1. 길과 포트와 명령

보내는 사람의 프로그램(MUA) → 제출 서버(MSA) → 전달 서버(MTA)들 → 배달(MDA) → 받는 사람의 편지함 → 받는 사람의 프로그램(MUA). 앞의 화살표들은 SMTP이고, 마지막에 편지함을 여는 것만 POP3나 IMAP이다.

| 프로토콜 | 평문(또는 STARTTLS) | 처음부터 TLS | 하는 일 |
|---|---|---|---|
| SMTP(서버 사이) | 25 | 없다(25번에서 STARTTLS) | 전달 |
| 제출(submission) | 587(STARTTLS) | **465**(submissions) | 사용자가 자기 서버에 맡긴다 |
| POP3 | 110 | **995**(POP3S) | 내려받고 보통 서버에서 지운다 |
| IMAP | 143 | **993**(IMAPS) | 서버에 둔 채 여러 기기에서 본다 |

출처: IANA 포트 등록부, RFC 8314. 지금 IMAP의 표준은 IMAP4rev2(RFC 9051)이고 3501을 대신한다. SMTP(5321)와 메일 형식(5322)의 개정판(rfc5321bis-45, rfc5322bis-12)은 RFC 편집자의 대기열에 있어 곧 새 번호가 붙는다.

| SMTP 명령 | 하는 일 | SMTP 명령 | 하는 일 |
|---|---|---|---|
| HELO / EHLO | 인사 / 확장 기능을 물으며 인사 | VRFY | 그 사용자가 있는지 묻는다 |
| MAIL FROM | 봉투의 보낸 사람 | EXPN | 메일링 리스트의 구성원을 펼쳐 보인다 |
| RCPT TO | 봉투의 받는 사람 | RSET | 이번 거래를 되돌린다 |
| DATA | 본문 시작. 점 하나만 있는 줄로 끝난다 | NOOP / HELP | 아무것도 안 함 / 도움말 |
| STARTTLS | TLS로 바꾼다(RFC 3207) | AUTH | 로그인(RFC 4954) |
| QUIT | 끝낸다 | | |

| 응답 | 뜻 | 응답 | 뜻 |
|---|---|---|---|
| 220 / 221 | 준비됨 / 닫음 | 450 / 451 / 452 | 편지함을 잠깐 쓸 수 없음 / 처리 오류 / 저장 공간 부족 |
| 250 / 251 / 252 | 됐다 / 내 사용자가 아니라 넘겨준다 / 확인은 못 하지만 받아 보겠다 | 500 / 501 / 502 / 503 / 504 | 문법 / 인자 문법 / 없는 명령 / 순서가 틀림 / 없는 인자 |
| 354 | 본문을 보내라 | 550 / 551 / 552 / 553 | 거절(없거나 정책) / 내 사용자가 아님 / 용량 넘음 / 쓸 수 없는 주소 |
| 421 | 서비스할 수 없어 닫는다 | 554 | 거래 실패 |

출처: RFC 5321 4.2.3절. 첫 자리의 뜻은 FTP와 같다(4 잠깐, 5 영구). VRFY를 꺼 둔 서버는 252를 돌려주어야 한다(RFC 5321 7.3절).

### B-2. 메일 헤더 읽기

```text
Return-Path: <notice@bank.example>
Received: from mail.saessak.example (192.168.10.20) by file.saessak.example; Tue, 22 Dec 2026 10:15:09 +0900
Received: from relay.isp.example (relay.isp.example [198.51.100.77]) by mail.saessak.example with ESMTP id 5BM1F2ab002211; Tue, 22 Dec 2026 10:15:07 +0900
Received: from bank.example (unknown [198.51.100.23]) by relay.isp.example with SMTP; Tue, 22 Dec 2026 10:15:03 +0900
From: "은행" <notice@bank.example>
```

- 서버마다 자기 `Received`를 **맨 위에 덧붙인다**(RFC 5321 4.4절: 반드시 앞에 붙이고 이미 있는 줄의 순서를 바꾸지 않는다). 그래서 **아래에서 위로** 읽으면 메일이 온 길이 된다.
- `from` 바로 뒤의 이름은 상대가 EHLO로 **스스로 댄 이름**이라 꾸밀 수 있다. 괄호 안의 IP 주소는 받은 서버가 TCP 연결에서 본 것이다. 맨 아래의 `Received`는 `bank.example`이라고 댔지만 실제 주소는 198.51.100.23이다.
- 믿을 수 있는 것은 **우리 서버가 붙인 줄부터 그 위**다. 그 아래 줄은 보낸 쪽이 미리 써 넣었을 수 있다.
- `Return-Path`는 마지막에 배달한 서버가 봉투의 보낸 사람(MAIL FROM)을 옮겨 적은 것이다. 화면에 보이는 `From`과 다를 수 있고, 이 틈을 SPF와 DMARC가 다룬다.

### B-3. PGP와 S/MIME과 PEM

| | PGP(OpenPGP) | S/MIME | PEM |
|---|---|---|---|
| 지금 문서 | **RFC 9580**(2024-07) | **4.0, RFC 8551**(2019-04) | RFC 1421~1424(1993-02), 모두 옛 문서(HISTORIC) |
| 공개키를 믿는 법 | **신뢰망**(web of trust). 사용자끼리 서명해 준다 | **인증기관(CA)의 X.509 인증서** | 뿌리(IPRA) → 정책(PCA) → CA의 엄격한 계층 |
| 나온 곳 | 필 짐머만이 만든 프로그램에서 시작해 IETF 표준(OpenPGP) | IETF 표준 | IETF의 첫 메일 보안 문서 |
| 쓰는 모양 | 글자(Base64)로 감싼 메시지, 파일 암호화에도 쓴다 | MIME에 넣는다(`application/pkcs7-mime`, `multipart/signed`) | 글자 메시지만, MIME을 모른다 |
| 하는 일 | 기밀성, 인증과 무결성과 부인방지(서명), 압축, 전자우편 호환(Base64), 분할 | 기밀성, 인증과 무결성과 부인방지(서명) | 기밀성, 인증, 무결성 |
| 옛 알고리즘(교재) | 대칭키 IDEA, 3DES, CAST5 / 공개키 RSA, ElGamal / 서명 RSA, DSS / 해시 MD5, SHA-1 | 대칭키 3DES, RC2 / RSA / SHA-1, MD5 | DES-CBC / RSA / MD2, MD5 |
| **지금 알고리즘** | AES-128 필수(AES-256 권고), SHA-256 필수, Ed25519와 X25519 필수, 인증 암호화는 OCB 필수. **IDEA, 3DES, CAST5로 새로 암호화하지 않고 MD5, SHA-1로 새로 서명하지 않는다** | AES-128과 256 GCM 필수, SHA-256과 SHA-512, ECDSA P-256과 Ed25519 필수, ChaCha20-Poly1305 권고 | 쓰지 않는다 |

- PGP가 메일을 만드는 순서: ① 해시를 내어 보내는 사람의 **개인키로 서명** ② 메시지와 서명을 **압축** ③ 한 번 쓸 세션 키(대칭키)로 **암호화** ④ 세션 키를 받는 사람의 **공개키로 암호화** ⑤ Base64로 **글자 바꾸기** ⑥ 길면 **나누기**. "서명, 압축, 암호화" 순서와 "압축은 암호화보다 먼저"를 자주 묻는 까닭은, 암호문은 무작위처럼 보여 압축되지 않기 때문이다.
- PGP의 다섯 기능과 쓰이는 것: 인증(전자서명), 기밀성(대칭키와 공개키), 압축(ZIP), 전자우편 호환(Radix-64, 곧 Base64에 검사값을 더한 것), 분할과 재조립(RFC 4880의 `BEGIN PGP MESSAGE, PART X/Y`. RFC 9580에서는 이 머리글이 없어졌다).
- **PGP와 S/MIME이 주지 않는 것**: 제목과 받는 사람 같은 머리글은 기본으로 암호화되지 않는다. S/MIME에는 머리글까지 지키는 방법이 RFC 9788(2025-08)로 더해졌다. 받는 사람의 개인키 하나로 세션 키를 풀기 때문에, 보관된 개인키가 새면 지난 메일도 풀린다(추론: 구조에서 따라 나오는 성질이다).
- 무엇이 다른가: 기능은 거의 같고 **공개키를 누가 보증하느냐**가 다르다. PGP는 사용자들, S/MIME은 인증기관이다.

### B-4. SPF, DKIM, DMARC 한눈에

| | SPF | DKIM | DMARC |
|---|---|---|---|
| 확인하는 것 | 보낸 **서버의 IP**가 허락된 것인가 | 메일이 **서명한 도메인**의 것이고 바뀌지 않았나 | 화면에 보이는 **From의 도메인**이 SPF나 DKIM과 맞나, 안 맞으면 어떻게 할까 |
| 보는 도메인 | 봉투의 MAIL FROM(없으면 HELO) | 서명의 `d=` | 헤더의 From |
| DNS에 두는 곳 | `도메인`의 TXT | `선택자._domainkey.도메인`의 TXT | `_dmarc.도메인`의 TXT |
| 문서 | RFC 7208 | RFC 6376(+ 8301, 8463) | **RFC 9989**(2026-05). 7489를 대신한다 |
| 약한 곳 | 메일이 전달되면 서버가 바뀌어 실패한다 | 중간에서 제목이나 본문이 바뀌면 실패한다 | 둘 다 실패하는 전달, 메일링 리스트에서 정상 메일이 걸릴 수 있다 |

```text
saessak.example.                  IN TXT "v=spf1 ip4:203.0.113.20 mx -all"
s2027._domainkey.saessak.example. IN TXT "v=DKIM1; k=rsa; p=(공개키를 Base64로 적은 값)"
_dmarc.saessak.example.           IN TXT "v=DMARC1; p=quarantine; sp=reject; adkim=s; aspf=r; rua=mailto:dmarc@saessak.example"
```

**SPF 문법**

| 자리 | 값 |
|---|---|
| 판 | `v=spf1`(맨 앞) |
| 한정자 | `+` 통과(생략하면 이것), `-` 실패, `~` 약한 실패, `?` 중립 |
| 메커니즘 | `all`, `include:`, `a`, `mx`, `ip4:`, `ip6:`, `exists:`, `ptr`(쓰지 말라고 한다) |
| 수식 | `redirect=`, `exp=` |
| 결과 | pass, fail, softfail, neutral, none, temperror, permerror |

- 왼쪽부터 견주어 처음 맞는 것에서 멈춘다. 그래서 `all`은 맨 끝에 둔다. `-all`은 "적힌 곳이 아니면 실패", `~all`은 "의심스러우니 표시만".
- 한 도메인에 SPF 레코드는 하나뿐이다. 둘이면 permerror다. DNS를 더 물어야 하는 메커니즘은 모두 합쳐 10번까지이고 넘으면 permerror다(RFC 7208).

**DKIM 서명 헤더의 칸**: `v` 판, `a` 알고리즘(rsa-sha256), `d` 서명한 도메인, `s` 선택자, `h` 서명에 넣은 헤더 목록, `bh` 본문의 해시, `b` 서명 값, `c` 정규화(simple 또는 relaxed), `t` 시각, `x` 만료, `l` 서명한 본문 길이, `i` 서명한 사람, `q` 공개키를 묻는 법, `z` 원래 헤더의 사본. **rsa-sha1은 서명과 검증 모두 금지**이고 RSA 키는 1024비트 이상 필수, 2048비트 이상 권고다(RFC 8301). Ed25519 서명은 RFC 8463.

**DMARC 태그(RFC 9989)**

| 태그 | 뜻 | 값 |
|---|---|---|
| v | 판. 맨 앞 | DMARC1 |
| p | 정책 | **none**(그대로 두고 보고만), **quarantine**(의심. 보통 스팸함), **reject**(거절). 없으면 none으로 본다 |
| sp / np | 있는 하위 도메인 / **없는** 하위 도메인의 정책 | p와 같은 값. np는 새로 들어왔다 |
| adkim / aspf | 정렬의 엄격함 | r 느슨(같은 조직이면 됨, 기본), s 엄격(똑같아야 함) |
| rua / ruf | 모아 보내는 보고 / 실패마다 보내는 보고의 주소 | `mailto:` |
| fo | 실패 보고를 보낼 조건 | 0(기본, 모두 실패), 1(하나라도 실패), d, s |
| psd | 공개 접미사 도메인인가 | y, n, u(기본) |
| **t** | 시험 중 | y면 정책을 한 단계 낮춰 적용한다(reject → quarantine, quarantine → none) |

- **정렬(alignment)**: SPF나 DKIM이 통과해도 그 도메인이 화면의 From과 맞아야 DMARC가 통과다. 둘 가운데 하나만 맞으면 된다.
- 올리는 순서: p=none으로 한 달 넘게 보고를 모은 뒤 quarantine, reject로 올린다. reject를 쓰려면 SPF만 믿지 말고 DKIM 서명을 꼭 붙인다. 일반 사용자가 메일링 리스트에 글을 쓰는 도메인은 reject를 피하라고 한다(RFC 9989).
- ARC(RFC 8617, 실험 문서)는 전달하는 서버가 원래의 인증 결과를 이어 적는 방법이다. 역사적 문서로 돌리자는 초안이 있으나 결정되지 않았다. DKIM2는 아직 초안이다.

### B-5. 대량 발송자의 요건

| | 구글(개인 Gmail) | 야후 | 마이크로소프트(outlook.com, hotmail.com, live.com) |
|---|---|---|---|
| 대상 | 하루 5,000통에 가깝거나 넘게 | 대량 발송자(숫자를 밝히지 않는다) | 하루 5,000통 넘게 |
| 시작 | 2024-02-01 | 2024-02부터 차례로(원클릭 수신거부는 2024-06) | **2025-05-05** |
| 인증 | SPF와 DKIM 둘 다, DMARC(p=none이면 된다), From과 정렬 | 같다 | 같다 |
| 수신거부 | 원클릭(RFC 8058의 List-Unsubscribe-Post) | 원클릭, 이틀 안에 처리 | 쉬운 수신거부 권고 |
| 신고율 | 0.1% 아래를 지키고 0.3%를 넘지 않는다 | 0.3% 미만 | 밝히지 않는다 |
| 어기면 | 2025-11부터 임시와 영구 거절을 늘렸다 | 스팸함, 거절 | `550 5.7.515`로 거절 |

출처: https://support.google.com/a/answer/81126 , https://support.google.com/a/answer/14229414 , https://senders.yahooinc.com/best-practices/ , https://senders.yahooinc.com/faqs/ , https://techcommunity.microsoft.com/blog/microsoftdefenderforoffice365blog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730 (같은 글에 먼저 스팸함으로 보낸다는 옛 문장이 남아 있다). 우리나라에서 광고 메일을 보낼 때의 동의와 표기 의무는 facts-law.md 4.8절.

### B-6. 메일을 노리는 공격과 거르는 방법

| 거르는 방법 | 하는 일 |
|---|---|
| RBL(DNSBL) | 스팸을 보낸 IP의 목록을 DNS로 묻는다. 목록에 있으면 거절한다 |
| SPF, DKIM, DMARC | 보낸 곳을 속인 메일을 가려낸다 |
| 회색 목록(greylisting, RFC 6647) | 처음 보는 상대는 4xx로 한 번 돌려보낸다. 정상 서버는 다시 보낸다 |
| 내용 거르기 | 낱말, 주소, 첨부, 통계(베이즈)로 점수를 매긴다 |
| **SpamAssassin** | 규칙과 베이즈와 RBL의 점수를 더해 문턱을 넘으면 스팸으로 표시한다. 지금 판 4.0.3(2026-12-17) |
| **Procmail** | 배달하는 순간에 조건을 보고 메일을 나누거나 버린다. 스팸 점수를 매기는 도구가 아니라 **분류기**다. 지금 판 3.24 |
| sendmail의 접근 데이터베이스 | 주소와 도메인과 IP로 받고 거절한다(B-7) |
| Inflex | 첨부 파일을 검사하는 도구로 교재에 나온다. 공식 페이지가 없어 확인하지 못했다(미확인) |

- **KISA의 화이트도메인 제도는 2024-06-28에 끝났다**(https://spam.kisa.or.kr/spam/na/ntt/selectNttInfo.do?mi=1019&bbsId=1001&nttSn=2361). 교재에 "화이트도메인 등록"이 대책으로 실려 있으면 지금은 SPF, DKIM, DMARC다. KISA RBL을 끝낸다는 공지는 찾지 못했다(미확인).
- 악성 메일의 갈래(피싱, 스피어 피싱, 첨부 악성코드)와 APT는 22장과 39장이 갖는다.

### B-7. sendmail의 접근 설정

`/etc/mail/access`에 적고 `makemap`으로 바꿔야 적용된다.

```text
# 왼쪽: 누구를      오른쪽: 어떻게
Connect:192.168.30          RELAY
Connect:198.51.100.23       REJECT
From:ads.example            DISCARD
From:trap.example           ERROR:5.7.1:"550 Mail from this domain is refused"
To:sora@saessak.example     OK
```

```bash
makemap hash /etc/mail/access < /etc/mail/access
```

| 값 | 뜻 |
|---|---|
| **OK** | 다른 규칙이 막더라도 받는다. **릴레이까지 허락하는 것은 아니다** |
| **RELAY** | 이 상대의 메일을 다른 곳으로 **중계해 준다**(OK를 포함한다) |
| **REJECT** | 거절하고 보낸 쪽에 오류를 알린다 |
| **DISCARD** | 받는 척하고 버린다. **보낸 쪽에 알리지 않는다** |
| `ERROR:번호 글`, `ERROR:D.S.N:번호 글` | 그 번호와 글로 거절한다. 옛 꼴인 `550 글`도 되지만 더는 권하지 않는다 |
| QUARANTINE:까닭 | 대기열에 가둬 둔다 |
| SKIP | 이 항목에서 찾기를 멈춘다 |

- 꼬리표 `Connect:`(붙어 온 서버), `From:`(봉투의 보낸 사람), `To:`(봉투의 받는 사람)를 붙이는 것이 지금 문법이다. 꼬리표 없는 옛 꼴은 더는 권하지 않는다. **봉투의 주소와 연결만 본다. 화면의 From은 보지 않는다.**
- 숫자는 SMTP 응답의 뜻 그대로다: 501 문법이 틀린 주소, 550 거절, 553 쓸 수 없는 주소(RFC 5321).
- 출처: https://raw.githubusercontent.com/freebsd/freebsd-src/main/contrib/sendmail/cf/README . sendmail 최신판 8.18.2(2025-12-27).
- 헷갈리는 짝: `/etc/mail/access`는 **받을지와 중계할지**, `/etc/aliases`는 **누구의 편지함으로 보낼지**(`newaliases`로 적용), `/etc/mail/local-host-names`는 **내 도메인으로 볼 이름**, `/etc/mail/sendmail.cf`는 전체 설정이다.

### B-8. 릴레이와 정보 노출의 점검

- **열린 릴레이**: 우리와 관계없는 사람이 우리 서버로 제3자에게 메일을 보낼 수 있는 상태. 스팸의 발판이 되고 서버가 RBL에 오른다. sendmail은 8.9부터 릴레이를 기본으로 막는다. 옛 동작으로 되돌리는 `promiscuous_relay` 기능이 `sendmail.mc`의 FEATURE 줄에 있으면 취약하다.
- Postfix의 기본: `smtpd_relay_restrictions = permit_mynetworks, permit_sasl_authenticated, defer_unauth_destination`. 우리 망과 로그인한 사용자만 중계한다. 지금 판 3.11.8(2026-11-22).
- **EXPN과 VRFY**: 계정이 있는지, 메일링 리스트에 누가 있는지를 알려 주므로 끈다.

| 서버 | 끄는 법 |
|---|---|
| sendmail | `sendmail.cf`의 `O PrivacyOptions=authwarnings,novrfy,noexpn,restrictqrun` |
| Postfix | `disable_vrfy_command = yes`(기본 no). EXPN은 처음부터 지원하지 않는다 |

| PrivacyOptions의 값 | 뜻 |
|---|---|
| noexpn / novrfy | EXPN / VRFY를 끈다 |
| goaway | 정보를 흘리는 명령을 한꺼번에 막는다. 단 **restrictmailq, restrictqrun, restrictexpand, noreceipts, noetrn, nobodyreturn은 들어 있지 않다**(공식 설명서) |
| restrictqrun | 일반 사용자가 대기열을 처리하지(`-q`) 못하게 한다 |
| restrictmailq | 일반 사용자가 대기열을 보지 못하게 한다 |
| authwarnings | 의심스러운 요청을 헤더에 적는다 |

- 불일치: KISA 2026 가이드는 goaway에 nobodyreturn이 들어 있다고 적었다. 공식 설명서(contrib/sendmail/doc/op/op.me)는 빠진다고 한다.

| KISA 번호 | 항목 | 등급 |
|---|---|---|
| U-45 | 메일 서비스 버전 점검 | 상 |
| U-46 | 일반 사용자의 메일 서비스 실행 방지(sendmail은 restrictqrun, Postfix는 postsuper, Exim은 exiqgrep의 다른 사용자 실행 권한 제거) | 상 |
| U-47 | 스팸 메일 릴레이 제한 | 상 |
| U-48 | expn, vrfy 명령어 제한 | 중 |

---

## C. HTTP와 TLS (64장)

### C-1. 메서드와 상태 번호 (RFC 9110, 2022-06, 인터넷 표준)

| 메서드 | 하는 일 | 안전(바꾸지 않음) | 멱등(여러 번 해도 같음) |
|---|---|---|---|
| GET | 가져온다 | O | O |
| HEAD | 머리글만 가져온다 | O | O |
| OPTIONS | 쓸 수 있는 메서드를 묻는다 | O | O |
| TRACE | 보낸 요청을 그대로 돌려받는다(진단용) | O | O |
| **QUERY** | 본문에 조건을 담아 조회한다(RFC 10008, 2026-06에 새로) | O | O |
| PUT | 통째로 바꿔 놓는다 | X | O |
| DELETE | 지운다 | X | O |
| POST | 처리를 맡긴다(만들기 등) | X | X |
| PATCH | 일부를 바꾼다(RFC 5789) | X | X |
| CONNECT | 프록시에 터널을 뚫는다 | X | X |

서버가 꼭 지원해야 하는 것은 GET과 HEAD뿐이다. 점검에서 말하는 "불필요한 메서드"는 쓰지 않는 PUT, DELETE, TRACE, CONNECT를 가리킨다. REST API가 쓰는 PUT과 DELETE는 그 자체로 취약한 것이 아니라 인가를 확인하지 않을 때 문제가 된다.

| 번호 | 뜻 | 번호 | 뜻 |
|---|---|---|---|
| 200 / 201 / 204 / 206 | 됐다 / 만들었다 / 돌려줄 내용 없음 / 일부만 | 405 | 이 자원에 못 쓰는 메서드(`Allow` 머리글을 꼭 붙인다) |
| 301 / 308 | 아주 옮김 / 아주 옮김(메서드 유지) | 408 | 요청이 다 오지 않아 시간이 다 됐다 |
| 302 / 303 / 307 | 잠깐 옮김 / GET으로 다른 곳을 보라 / 잠깐 옮김(메서드 유지) | 409 | 지금 상태와 부딪친다 |
| 304 | 바뀌지 않았으니 캐시를 써라 | 413 / 414 / 415 | 내용이 너무 큼 / 주소가 너무 김 / 받지 않는 형식 |
| 400 | 요청의 문법이 틀렸다 | 429 | 요청이 너무 잦다(RFC 6585) |
| **401** | **누구인지 모른다**(인증 필요, `WWW-Authenticate`를 꼭 붙인다) | 500 / 502 / 503 / 504 | 서버 오류 / 게이트웨이가 잘못된 답을 받음 / 잠깐 못 함 / 게이트웨이 시간 초과 |
| **403** | **누구인지 알지만 권한이 없다** | 505 | 지원하지 않는 HTTP 판 |
| 404 | 없다(있어도 숨기려고 쓰기도 한다) | | |

### C-2. HTTP의 판

| | HTTP/1.1 | HTTP/2 | HTTP/3 |
|---|---|---|---|
| 문서 | RFC 9112 | RFC 9113 | RFC 9114 |
| 모양 | 글자 | 이진 프레임 | 이진 프레임 |
| 아래 계층 | TCP | TCP(실제로는 TLS 위) | **QUIC(UDP 443)**. TLS 1.3이 안에 들어 있다 |
| 여러 요청 | 차례로 | 한 연결에서 섞어 보낸다(다중화) | 섞어 보낸다 |
| 줄 막힘(HOL) | 응답이 앞의 것을 기다린다 | HTTP에서는 풀렸지만 **TCP에서는 남는다** | 스트림마다 따로 움직여 풀렸다 |
| 머리글 압축 | 없음 | HPACK | QPACK |

HTTP는 상태를 기억하지 않는다(무상태). 그래서 세션과 쿠키가 필요하다. 쿠키의 표준은 RFC 6265이고 개정판(rfc6265bis-22)이 RFC 편집자의 대기열에 있다. 세션 쿠키의 속성(Secure, HttpOnly, SameSite)은 E-3을 본다.

### C-3. TLS 1.2의 연결 과정 (RFC 5246)

```text
클라이언트                                     서버
ClientHello              -------->
                                               ServerHello
                                               Certificate*
                                               ServerKeyExchange*
                                               CertificateRequest*
                         <--------             ServerHelloDone
Certificate*
ClientKeyExchange
CertificateVerify*
[ChangeCipherSpec]
Finished                 -------->
                         <--------             [ChangeCipherSpec]
                                               Finished
응용 데이터               <------->             응용 데이터
```

별표는 상황에 따라 보내는 것이다. 왕복 두 번(2-RTT)이 든다.

| 메시지 | 하는 일 |
|---|---|
| ClientHello | 지원하는 TLS 판, 암호 스위트 목록, 난수, 세션 ID를 보낸다 |
| ServerHello | 그 가운데 하나씩 고르고 서버의 난수를 보낸다 |
| Certificate | 서버의 인증서 |
| ServerKeyExchange | 인증서만으로 모자랄 때(ECDHE, DHE) 키 교환 값을 서명해 보낸다 |
| CertificateRequest | 클라이언트 인증서를 달라고 한다(상호 인증) |
| ClientKeyExchange | 클라이언트의 키 교환 값. RSA 방식이면 pre-master secret을 서버 공개키로 암호화한 것 |
| CertificateVerify | 클라이언트가 인증서의 개인키를 가졌음을 서명으로 보인다 |
| ChangeCipherSpec | 이제부터 정한 키로 암호화한다는 신호. 핸드셰이크 메시지가 아니라 별도 프로토콜이다 |
| Finished | 지금까지의 대화를 해시로 확인한다. 처음으로 암호화해 보내는 메시지 |

TLS를 이루는 프로토콜: 레코드(나누고 암호화), 핸드셰이크(합의), Change Cipher Spec(전환), Alert(경고와 끊기), 그리고 Heartbeat(확장).

### C-4. TLS 1.3 (RFC 9846, 2026-07)

```text
클라이언트                                     서버
ClientHello + key_share  -------->
                                               ServerHello + key_share
                                               {EncryptedExtensions}
                                               {CertificateRequest*}
                                               {Certificate*}
                                               {CertificateVerify*}
                         <--------             {Finished}
{Certificate*}
{CertificateVerify*}
{Finished}               -------->
[응용 데이터]             <------->             [응용 데이터]
```

중괄호는 이미 암호화된 메시지다. **왕복 한 번(1-RTT)**이면 끝난다. 전에 붙어 본 서버에는 첫 메시지에 자료를 실어 보낼 수도 있다(0-RTT, 재전송 공격에 약해 GET 같은 안전한 요청에만 쓴다).

| | TLS 1.2 | TLS 1.3 |
|---|---|---|
| 왕복 | 2번 | 1번(다시 붙을 때 0번도 된다) |
| 키 교환 | RSA, DH, DHE, ECDHE | (EC)DHE와 PSK만. 인증서로 붙으면 **언제나 순방향 비밀성**이 있다(PSK만 쓰는 방식은 예외) |
| 대칭 암호 | CBC, RC4, 3DES까지 | **인증 암호화(AEAD)만**: AES-GCM, AES-CCM, ChaCha20-Poly1305 |
| 암호화가 시작되는 곳 | Finished부터 | ServerHello 바로 뒤부터(인증서도 숨는다) |
| ServerKeyExchange, ClientKeyExchange | 있다 | 없다(key_share 확장으로 들어갔다) |
| ChangeCipherSpec | 있다 | 없다(옛 장비를 속이려고 껍데기만 보내기도 한다) |
| 압축, 재협상, 정적 RSA와 DH, 수출용 암호 | 있다 | **없다** |
| 다시 붙기 | 세션 ID, 세션 티켓 | PSK 하나로 합쳤다 |
| 키 유도 | PRF | HKDF |

- **문서 번호가 바뀌었다**: TLS 1.3의 지금 문서는 RFC 8446(2018-08)이 아니라 **RFC 9846**(2026-07)이다. 내용은 1.3 그대로이고 판 번호도 그대로다. TLS 1.2의 문서(RFC 5246)는 2018년에 8446이 나올 때 이미 대체된 것으로 표시됐지만, 그렇다고 TLS 1.2를 쓰지 말라는 뜻은 아니다. 금지된 것은 1.1까지다.
- **TLS 1.2의 옛 키 교환이 금지됐다**(RFC 10015, 2026-07): TLS 1.2에서도 정적 RSA 키 교환과 유한체 DH(DH, DHE)를 제안하거나 고르지 않는다(MUST NOT). 정적 ECDH는 권하지 않는다(SHOULD NOT). 남는 것은 ECDHE다.
- TLS 1.0과 1.1은 RFC 8996(2021-03)으로 금지됐다. SSL 2.0은 RFC 6176, SSL 3.0은 RFC 7568이 금지했다. 새 프로토콜은 1.3을 꼭 지원해야 하고(RFC 9852) 1.2에는 새 기능을 더하지 않는다(RFC 9851).
- 서버 이름까지 숨기는 ECH가 RFC 9849(2026-03)로 표준이 되었다. 양자내성 키 교환을 섞는 방법은 RFC 9954와 10024.

### C-5. 암호 스위트의 이름 읽기

```text
TLS 1.2   TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256
              |     |        |   |   |    |
              |     |        |   |   |    키 유도(와 MAC)에 쓰는 해시
              |     |        |   |   운영 모드
              |     |        |   키 길이
              |     |        대칭 암호
              |     인증(서명) 방식 = 인증서의 종류
              키 교환

TLS 1.3   TLS_AES_128_GCM_SHA256      키 교환과 인증은 이름에서 빠졌다(따로 협상)
```

- 권하는 네 스위트(TLS 1.2, RFC 9325): `TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256`, `..._AES_256_GCM_SHA384`, `TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256`, `..._AES_256_GCM_SHA384`.
- TLS 1.3의 스위트: `TLS_AES_128_GCM_SHA256`(필수), `TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256`(둘은 권고).
- 고르면 안 되는 표시: `NULL`(암호화 없음), `EXPORT`(일부러 약하게), `anon`(인증 없음), `RC4`, `3DES`, `CBC`(1.2의 옛 방식), `MD5`, 키 교환 자리에 `RSA`만 있는 것.

### C-6. TLS를 노린 이름난 공격

| 이름 | 번호 | 노린 것 | 막기 |
|---|---|---|---|
| **BEAST** | CVE-2011-3389 | TLS 1.0 이하의 CBC에서 다음 초기화 벡터가 예측된다 | TLS 1.2 이상 |
| **CRIME** | CVE-2012-4929 | **TLS의 압축**. 압축된 길이의 차이로 쿠키를 알아낸다 | TLS 압축을 끈다 |
| **BREACH** | CVE-2013-3587 | **HTTP 본문의 압축**. 원리는 CRIME과 같고 TLS의 판과 무관하다 | 비밀값과 사용자 입력을 같은 응답에 싣지 않기, CSRF 토큰을 요청마다 다르게, 그런 응답은 압축하지 않기 |
| Lucky13 | CVE-2013-0169 | CBC의 패딩 검사에 걸리는 시간의 차이 | AEAD 스위트 |
| **Heartbleed** | CVE-2014-0160 | **OpenSSL 1.0.1~1.0.1f의 구현 실수**. Heartbeat의 길이를 확인하지 않아 서버 메모리가 새어 나온다. 프로토콜의 결함이 아니다 | 1.0.1g 이상, 그리고 **개인키와 인증서를 새로 만들고 비밀번호를 바꾼다** |
| **POODLE** | CVE-2014-3566 | **SSL 3.0**의 CBC 패딩을 확인하지 않는 것. 판을 낮추게 만든 뒤 노린다 | SSL 3.0을 끈다 |
| **FREAK** | CVE-2015-0204 | 512비트 **수출용 RSA**로 낮추기 | 수출용 스위트를 끈다 |
| **Logjam** | CVE-2015-4000 | 512비트 **수출용 DH**로 낮추기 | 수출용 스위트를 끄고 DH는 2048비트 이상 또는 ECDHE |
| **DROWN** | CVE-2016-0800 | **SSL 2.0을 켜 둔 서버**가 있으면, 같은 키를 쓰는 다른 서버의 TLS까지 풀린다 | 그 키를 쓰는 모든 서버에서 SSL 2.0을 끈다 |
| **스트리핑** | 없음 | 처음 접속이 HTTP인 틈에 중간자가 HTTPS로 넘어가지 못하게 한다 | HSTS, 처음부터 HTTPS |

- 묶어서 외우기: 압축을 노린 것(CRIME, BREACH), 옛 판과 약한 암호로 **낮추는** 것(POODLE, FREAK, Logjam), 켜 둔 옛 판을 이용하는 것(DROWN), 구현 실수(Heartbleed), 암호화를 아예 못 하게 하는 것(스트리핑).
- 출처: RFC 7457, https://cveawg.mitre.org/api/cve/ 의 번호별 기록, https://drownattack.com , https://weakdh.org , https://breachattack.com , https://heartbleed.com

### C-7. HSTS와 서버 설정

```text
Strict-Transport-Security: max-age=31536000; includeSubDomains
```

- 브라우저가 이 머리글을 HTTPS로 한 번 받으면 `max-age` 초 동안 그 사이트에 HTTPS로만 붙고, 인증서 오류를 무시하는 길도 막는다. HTTP로 받은 머리글은 무시한다(RFC 6797). 첫 접속은 지키지 못하므로 브라우저에 미리 넣는 목록(preload)이 따로 있다. preload는 RFC에 없는 말이다.
- Apache: `SSLProtocol -all +TLSv1.2 +TLSv1.3`(기본은 `all -SSLv3`), `Header always set Strict-Transport-Security "max-age=31536000"`. nginx: `ssl_protocols TLSv1.2 TLSv1.3;`(지금 기본값과 같다), `add_header Strict-Transport-Security "max-age=31536000" always;` (https://httpd.apache.org/docs/2.4/mod/mod_ssl.html , https://nginx.org/en/docs/http/ngx_http_ssl_module.html)

### C-8. 웹 인증서의 유효기간이 줄고 있다

| 발급하는 날 | 최장 유효기간 | 도메인 확인을 다시 쓰는 기간 |
|---|---|---|
| ~ 2026-03-14 | 398일 | 398일 |
| **2026-03-15 ~** | **200일** | 200일 |
| **2027-03-15 ~** | **100일** | 100일 |
| 2029-03-15 ~ | 47일 | 10일 |

2027년 시험을 보는 독자에게는 "지금 200일, 2027년 3월 15일부터 100일"이다. 출처: CA/브라우저 포럼 기본 요구사항 2.3.2판(2026-12-03) https://github.com/cabforum/servercert/blob/main/docs/BR.md . 공개로 신뢰받는 웹 서버 인증서에만 적용되고, 회사 안에서 쓰는 사설 인증서나 우리나라의 공동인증서와는 상관없다.

---

## D. 웹 서버 (65장)

### D-1. Apache 2.4의 보안 지시자

지금 판 2.4.72(2026-12-09). 실습 컨테이너는 2.4.62다.

| 지시자 | 문서의 기본값 | 권하는 값 | 뜻 |
|---|---|---|---|
| Options | FollowSymlinks(2.3.11 전에는 All) | `Options -Indexes -FollowSymLinks` | 디렉터리에서 되는 기능. Indexes 목록 보이기, FollowSymLinks 심볼릭 링크 따라가기, ExecCGI CGI 실행, Includes SSI |
| AllowOverride | None | None(로그인 설정이 필요하면 AuthConfig) | `.htaccess`가 바꿀 수 있는 범위 |
| Require | 없음 | `Require all denied`에서 시작해 필요한 곳만 연다 | 접근 제어. `all granted`, `ip 192.168.30.0/24`, `host`, `user`, `valid-user`, `not`. `<RequireAll>`, `<RequireAny>`, `<RequireNone>`으로 묶는다 |
| `<LimitExcept>` | 없음 | 쓸 메서드만 열기(아래 예) | 적은 메서드가 **아닌** 것에 적용. `<Limit>`은 적은 메서드에 적용. GET을 적으면 HEAD도 포함된다 |
| LimitRequestBody | 1073741824(1GB). 2.4.53까지는 0(제한 없음) | 서비스에 맞게(예: 5242880) | 요청 본문의 최대 바이트. 넘으면 413 |
| **ServerTokens** | **Full** | Prod | 응답의 Server 머리글. Prod "Apache", Major, Minor, Min(판), OS(운영체제까지), Full(모듈까지) |
| ServerSignature | Off | Off | 오류 페이지 아래의 서버 정보 |
| **TraceEnable** | **on** | off | TRACE 메서드. off면 405 |
| User, Group | 배포판의 설정 파일(록키 9는 apache) | root가 아닌 전용 계정 | 자식 프로세스의 권한 |
| Timeout, KeepAliveTimeout | 60, 5(초) | | 느린 요청 공격과 관계있다 |
| ErrorDocument | 없음 | `ErrorDocument 404 /error/404.html` | 오류 페이지를 바꿔 정보를 숨긴다 |

출처: https://httpd.apache.org/docs/2.4/mod/core.html , https://httpd.apache.org/docs/2.4/mod/mod_authz_core.html

설정의 예. 2.4.67로 잠깐 띄워 요청을 보내 확인했다(직접 확인).

```apache
ServerTokens Prod
ServerSignature Off
TraceEnable off

<Directory "/var/www/html">
    Options -Indexes -FollowSymLinks
    AllowOverride None
    LimitRequestBody 5242880
    <Limit GET POST>
        Require all granted
    </Limit>
    <LimitExcept GET POST>
        Require all denied
    </LimitExcept>
</Directory>
```

| 요청 | 이 설정의 답 | 배포되는 기본값에 가까운 설정의 답 |
|---|---|---|
| GET, HEAD, POST | 200 | 200 |
| PUT, DELETE | 403 | 405(정적 파일이라 처리할 것이 없다) |
| OPTIONS | 403 | 200 |
| TRACE | 405 | **200** |
| 목록만 있는 폴더 | 403 | **200(파일 목록이 보인다)** |
| 6MB짜리 본문의 POST | 413 | 200 |
| Server 머리글 | `Apache` | `Apache/2.4.67 (Unix)` |

- **함정**: `<LimitExcept>` 바깥에 `Require all granted`를 두면 안쪽의 `Require all denied`가 듣지 않는다. 나란히 놓인 Require는 하나만 맞아도 통과하기 때문이다. 실제로 OPTIONS가 200으로 통과했다. 옛 문법(2.2)의 `<LimitExcept GET POST>` 안에 `Order deny,allow`와 `Deny from all`을 쓰던 예를 2.4로 그대로 옮길 때 생기는 실수다. 시험의 답안에서는 "LimitExcept로 허용할 메서드를 적고 나머지를 거부한다"까지 쓰면 된다.

**기본값의 함정**: 문서의 기본값과 배포되는 설정 파일이 다르다. 배포 설정의 `/var/www/html`에는 **`Options Indexes FollowSymLinks`**가 적혀 있어 목록 보이기가 켜져 있다 [실습 확인].

문법 검사로 확인한 것 [실습 확인, httpd 2.4.62의 `httpd -t`]

| 이렇게 쓰면 | 결과 |
|---|---|
| `Options Indexes -FollowSymLinks` | 오류. 부호를 붙이려면 **모두** 붙이고, 아니면 모두 뗀다 |
| `<Directory>` 안의 `ServerTokens` | 오류. 서버 전체 설정에서만 쓴다 |
| `<Directory>` 안의 `TraceEnable` | 오류. 서버나 가상 호스트에서만 쓴다 |
| `<Limit TRACE>` | 오류. TRACE는 Limit으로 막지 못한다. **TraceEnable off**를 쓴다 |
| `LimitRequestBody 5M` | 오류. 크기 글자(K, M, G)는 2.4.72부터다. 바이트로 적는다 |
| `<Directory>` 안의 `ServerSignature Off` | 된다 |

옛 문법(2.2)은 `Order deny,allow`, `Deny from all`, `Allow from 192.168.30.0/24`다. 2.4에서는 `Require`로 바뀌었고, 옛 문법은 mod_access_compat 모듈로만 돌아간다. 교재와 기출에는 옛 문법도 나온다. 읽는 법: `Order A,B`에서 **나중에 적힌 B가 이기고 기본값도 된다**.

### D-2. nginx의 짝

안정판 1.30.9, 개발판 1.31.11.

| nginx | 기본값 | Apache의 짝 |
|---|---|---|
| `autoindex off;` | off | Options -Indexes |
| `server_tokens off;` | **on** | ServerTokens Prod(nginx는 off여도 "nginx"라는 이름은 남는다) |
| `client_max_body_size 5m;` | 1m(넘으면 413, 0이면 검사하지 않음) | LimitRequestBody |
| `limit_except GET POST { deny all; }` | 없음(location 안에서만) | LimitExcept |
| `disable_symlinks on;` | off | Options -FollowSymLinks |
| `allow 192.168.30.0/24; deny all;` | 없음(위에서부터 처음 맞는 것) | Require ip |
| `ssl_protocols TLSv1.2 TLSv1.3;` | TLSv1.2 TLSv1.3 | SSLProtocol |
| `user nginx;` | nobody | User, Group |
| `error_page 404 /404.html;` | 없음 | ErrorDocument |

출처: https://nginx.org/en/docs/http/ngx_http_core_module.html , https://nginx.org/en/docs/http/ngx_http_autoindex_module.html . nginx에는 `.htaccess`가 없다.

### D-3. IIS와 Tomcat

| IIS | 볼 것 |
|---|---|
| 디렉터리 검색 | `directoryBrowse enabled="false"`(기본 false) |
| 업로드 크기 | `requestLimits maxAllowedContentLength`(기본 30,000,000바이트, 약 28.6MB) |
| 상위 경로 | `enableParentPaths="false"`(ASP의 `..`) |
| Server 머리글 | `removeServerHeader="true"`(IIS 10부터) |
| 쓰지 않는 확장자 매핑 | .htr .idc .stm .shtm .shtml .printer .htw .ida .idq를 처리기 매핑에서 지운다 |
| 로그 | 기본은 W3C 확장 형식, `%SystemDrive%\inetpub\logs\LogFiles`. **시각이 UTC**라 우리 시각과 9시간 차이가 난다 |

| Tomcat | 볼 것 |
|---|---|
| 디렉터리 목록 | `web.xml`의 `listings`가 false(기본 false) |
| 쓰기 | 기본 서블릿의 `readonly`가 true(기본 true). false면 PUT으로 올릴 수 있다 |
| 관리자 화면 | Manager는 기본 사용자가 없다. 접근 IP를 좁히고 쉬운 이름과 비밀번호를 쓰지 않는다 |
| 계정 파일 | `tomcat-users.xml` 권한 600 |
| AJP(8009) | 평문이다. 쓰지 않으면 끄고, 쓰면 믿는 망에서만(Ghostcat, Q-8) |
| 정보 숨기기 | Connector의 `server` 속성, ErrorReportValve의 `showServerInfo="false"`, `showReport="false"` |
| 지금 판 | 11.0.30, 10.1.63, 9.0.125. **9.0.x는 2027-03-31에 지원이 끝나고** 8.5는 2024-03-31에 끝났다 |

출처: https://learn.microsoft.com/en-us/iis/configuration/system.webserver/ , https://tomcat.apache.org/tomcat-11.0-doc/security-howto.html , https://tomcat.apache.org/whichversion.html

### D-4. 결합 로그(combined) 한 줄

```text
198.51.100.23 - minji [22/Dec/2026:10:15:02 +0900] "GET /orders?id=1042 HTTP/1.1" 200 5120 "https://www.saessak.example/list" "Mozilla/5.0"
```

| 자리 | 기호 | 예 | 뜻 |
|---|---|---|---|
| 1 | %h | 198.51.100.23 | 클라이언트(앞에 프록시가 있으면 프록시의 주소) |
| 2 | %l | - | identd가 알려 준 이름. 거의 언제나 - |
| 3 | %u | minji | HTTP 인증을 한 사용자. 없으면 - |
| 4 | %t | [22/Dec/2026:10:15:02 +0900] | 일/월/년:시:분:초 시간대 |
| 5 | "%r" | "GET /orders?id=1042 HTTP/1.1" | 요청줄(메서드, 주소, 판) |
| 6 | %>s | 200 | 마지막 상태 번호 |
| 7 | %b | 5120 | 보낸 바이트(머리글 제외). 없으면 - |
| 8 | "%{Referer}i" | | 어디서 왔나. 꾸밀 수 있다 |
| 9 | "%{User-Agent}i" | | 어떤 프로그램인가. 꾸밀 수 있다 |

- 공통 형식(common)은 7까지다. nginx의 combined도 순서가 같다.
- POST의 본문은 기록되지 않는다. 그래서 본문으로 들어온 공격은 접근 로그에 주소만 남는다.
- 록키 9의 파일: `/var/log/httpd/access_log`, `error_log` [실습 확인]. 데비안 계열은 `/var/log/apache2/access.log`.
- 읽는 요령: 같은 주소에서 404가 잇따르면 숨은 경로 찾기, 401이나 로그인 주소의 POST가 잇따르면 대입, `../`나 따옴표가 주소에 보이면 경로 조작이나 SQL 인젝션 시도, 그 뒤의 200과 큰 바이트는 성공을 의심한다.

### D-5. 점검 항목 (KISA 2026 가이드의 WEB-01~26, 새로 생긴 묶음)

2021년 고시에서는 유닉스 항목(U-35~U-41)과 윈도우 항목에 흩어져 있던 웹 서버 점검이 **WEB-** 번호로 따로 묶였다. Apache, Nginx, Tomcat, IIS, WebtoB, JEUS를 함께 다룬다.

| 번호 | 항목 | 등급 | 번호 | 항목 | 등급 |
|---|---|---|---|---|---|
| 01 | 기본 관리자 계정 이름 변경 | 상 | 14 | 경로 내 파일의 접근 통제 | 상 |
| 02 | 취약한 비밀번호 사용 제한 | 상 | 15 | 불필요한 스크립트 매핑 제거 | 상 |
| 03 | 비밀번호 파일 권한(600 이하) | 상 | 16 | 헤더 정보 노출 제한 | 중 |
| 04 | 디렉터리 리스팅 방지 | 상 | 17 | 가상 디렉터리 삭제 | 중 |
| 05 | CGI/ISAPI 실행 제한 | 상 | 18 | WebDAV 비활성화 | 상 |
| 06 | 상위 디렉터리 접근 제한 | 상 | 19 | SSI 사용 제한 | 중 |
| 07 | 불필요한 파일 제거 | 중 | 20 | SSL/TLS 활성화 | 상 |
| 08 | 업로드와 다운로드 용량 제한 | 하 | 21 | HTTP 리디렉션 | 중 |
| 09 | 프로세스 권한 제한 | 상 | 22 | 에러 페이지 관리 | 하 |
| 10 | 불필요한 프록시 제한 | 상 | 23 | LDAP 알고리즘 구성 | 중 |
| 11 | 웹 서비스 경로 설정 | 중 | 24 | 별도의 업로드 경로와 권한 | 중 |
| 12 | 링크 사용 금지 | 중 | 25 | 보안 패치 | 상 |
| 13 | 설정 파일 노출 제한 | 상 | 26 | 로그 디렉터리와 파일 권한 | 중 |

- 대상은 항목마다 다르다. 가이드의 예시 값: LimitRequestBody 5000000(약 5MB), Tomcat maxPostSize 5242880.
- 가이드와 공식 문서가 다른 곳(불일치, 본문에는 공식 문서대로 쓴다): ServerTokens를 `<Directory />` 안에 적은 예(실제로는 문법 오류다 [실습 확인]), ServerTokens의 기본값을 OS로 표시(공식은 Full), nginx 예시에 `<Directory />`를 쓴 것(nginx에 없는 문법), WEB-12의 Tomcat 속성을 `allowLiking`으로 적은 것(공식 이름은 `allowLinking`).

---

## E. 웹 취약점 (66, 67장)

### E-1. 점검 항목의 새 판: 28개에서 21개로

근거 고시가 바뀌었다. 「주요정보통신기반시설 취약점 분석ㆍ평가 기준」 **과학기술정보통신부고시 제2025-62호(2025-12-24 시행)**가 제2021-103호를 대신했다. 상 등급 항목은 해마다 한 번 반드시 점검하고, 중과 하는 기관이 골라 점검한다.

**지금의 웹 21항목 (모두 상)**

| 코드 | 이름 | 한 줄 뜻 |
|---|---|---|
| **CI** | 코드 인젝션 | 입력이 명령이나 질의로 해석된다. **LDAP, 운영체제 명령, SSI, XPath, XXE, SSTI를 하나로 합쳤다** |
| SI | SQL 인젝션 | 입력이 SQL의 일부가 된다 |
| DI | 디렉터리 인덱싱 | 파일 목록이 보인다 |
| EP | 에러 페이지 적용 미흡 | 기본 오류 페이지가 정보를 흘린다 |
| IL | 정보 누출 | 주석, 오류, 응답에 중요한 정보가 있다 |
| XS | 크로스사이트 스크립트 | 남의 브라우저에서 스크립트가 돈다 |
| CF | 크로스사이트 요청 위조(CSRF) | 로그인한 사용자가 모르게 요청이 나간다 |
| **SF** | **서버사이드 요청 위조(SSRF)** | 서버가 공격자가 정한 곳으로 요청을 보낸다 |
| BF | 약한 비밀번호 정책 | 쉬운 비밀번호, 끝없는 시도 |
| IA | 불충분한 인증 절차 | 중요한 화면에서 다시 확인하지 않는다 |
| IN | 불충분한 권한 검증 | 값만 바꿔 남의 자료를 본다 |
| PR | 취약한 비밀번호 복구 절차 | 비밀번호 찾기가 약하다 |
| PV | 프로세스 검증 누락 | 순서를 건너뛰어도 된다 |
| FU | 악성 파일 업로드 | 실행되는 파일을 올린다 |
| FD | 파일 다운로드 | 경로를 바꿔 다른 파일을 받는다 |
| IS | 불충분한 세션 관리 | 예측되거나 만료되지 않는 세션 |
| SN | 데이터 평문 전송 | 암호화하지 않고 보낸다 |
| CC | 쿠키 변조 | 쿠키 값을 바꾸면 통한다 |
| AE | 관리자 페이지 노출 | 주소를 짐작할 수 있다 |
| AU | 자동화 공격 | 자동 프로그램을 막지 않는다 |
| WM | 불필요한 메서드 악용 | 쓰지 않는 PUT, DELETE, TRACE |

**2021년 판의 28항목(교재에 실린 것)**: BO 버퍼 오버플로, FS 포맷 스트링, LI LDAP 인젝션, OC 운영체제 명령 실행, SI SQL 인젝션, SS SSI 인젝션, XI XPath 인젝션, DI 디렉터리 인덱싱, IL 정보 누출, CS 악성 콘텐츠, XS 크로스사이트 스크립팅, BF 약한 문자열 강도, IA 불충분한 인증, PR 취약한 패스워드 복구, CF CSRF, SE 세션 예측, IN 불충분한 인가, SC 불충분한 세션 만료, **SF 세션 고정**, AU 자동화 공격, PV 프로세스 검증 누락, FU 파일 업로드, FD 파일 다운로드, AE 관리자 페이지 노출, PT 경로 추적, PL 위치 공개, SN 데이터 평문 전송, CC 쿠키 변조.

- **같은 코드 SF의 뜻이 바뀌었다**: 옛 판은 세션 고정, 새 판은 SSRF다. 세션 관련 셋(SE, SC, SF)은 IS 하나로 합쳐졌다. 코드만 쓰지 말고 이름을 함께 쓴다.
- 새로 들어온 것: EP, SF(SSRF), WM. 빠진 것: BO, FS, CS, PT, PL.
- 출처: 고시 붙임(https://www.law.go.kr/행정규칙/주요정보통신기반시설취약점분석ㆍ평가기준), KISA 2026 가이드. 가이드 본문은 AU 항목의 머리에 CC라고 잘못 찍혀 있다.

### E-2. 인젝션의 갈래와 막는 법

원리는 모두 같다. **입력(자료)과 명령(코드)이 한 줄에 섞여 해석기에 들어간다.** 그래서 막는 법의 첫째도 같다. 둘을 처음부터 따로 넘긴다.

| 갈래(OWASP) | 답을 받는 길 | 기법 |
|---|---|---|
| 대역 안(in-band) | 같은 화면에 결과가 보인다 | **Union**(다른 표의 결과를 이어 붙임), **Error based**(오류 메시지에 값을 실어 냄) |
| 추론(inferential, **Blind**) | 결과가 보이지 않는다 | **Boolean**(참과 거짓에 따라 달라지는 화면), **Time delay**(참이면 늦게 답하게 해서 시간으로 안다) |
| 대역 밖(out-of-band) | DNS나 HTTP 같은 다른 길로 값을 내보낸다 | Out-of-band |

그 밖에 책에서 만나는 이름(이름만 적는다. 원문을 따로 열지는 않았다): Stored Procedure를 이용하는 것, 저장된 값이 나중에 질의에 쓰일 때 터지는 2차(second order) SQL 인젝션, 여러 문장을 이어 붙이는 것(piggy-backed, stacked), 자동으로 많은 사이트에 심는 Mass SQL 인젝션.

| 막는 법 | 순서와 이유 |
|---|---|
| **매개변수화 질의**(Prepared Statement) | 첫째. SQL의 모양을 먼저 정하고 값은 따로 넘겨서, 값이 명령으로 읽힐 일이 없다 |
| 안전하게 짠 저장 프로시저 | 안에서 문자열을 이어 붙이지 않을 때만 안전하다 |
| 허용 목록 | 표 이름, 정렬 순서처럼 값으로 넘길 수 없는 자리에 쓴다 |
| 직접 이스케이프 | OWASP는 **강하게 말린다**. 다른 방법이 없을 때의 마지막 수단 |
| 최소 권한, 뷰 | 뚫려도 읽을 수 있는 것을 줄인다 |
| 입력값 검증, 웹 방화벽, 오류 숨기기 | 보조 수단. 이것만으로 막았다고 하지 않는다 |

| 다른 인젝션 | 노리는 해석기 | 첫째로 할 일 |
|---|---|---|
| 운영체제 명령 | 셸 | 셸을 부르지 않는다. 꼭 부르면 명령과 인자를 나눠 넘기는 함수를 쓰고 허용 목록으로 검증 |
| LDAP | 디렉터리 질의 | 특수 문자를 문맥에 맞게 이스케이프, 허용 목록 |
| XPath | XML 질의 | 매개변수화, 허용 목록 |
| **XXE**(XML 외부 개체) | XML 해석기 | 외부 개체와 **DTD 처리를 끈다**(CWE-611) |
| SSI | 웹 서버의 끼워 넣기 | SSI를 끈다 |
| SSTI | 서버의 템플릿 엔진 | 사용자의 입력을 템플릿으로 쓰지 않는다 |
| 파일 포함(LFI, RFI) | PHP의 include | 주소로 가져오는 기능을 끄고(Q-4) 파일 이름을 허용 목록에서 고른다 |

출처: https://owasp.org/www-project-web-security-testing-guide/v42/ (4-Web_Application_Security_Testing의 07-Input_Validation_Testing), https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html , https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html , https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html

### E-3. XSS, CSRF, SSRF와 그 밖

| XSS의 종류 | 스크립트가 있는 곳 | 특징 |
|---|---|---|
| **저장형**(Stored, Type II) | 서버의 데이터베이스(게시글, 댓글) | 그 글을 보는 모두가 당한다 |
| **반사형**(Reflected, Type I) | 요청의 값. 응답에 그대로 되돌아온다 | 링크를 눌러야 한다 |
| **DOM 기반**(Type 0) | 브라우저의 자바스크립트가 주소의 값을 화면에 써 넣는 자리 | **서버의 응답은 정상**이라 서버 로그와 웹 방화벽에 안 보일 수 있다 |

- XSS 막기: **나가는 자리에 맞춘 출력 인코딩**(HTML 본문, 속성, 자바스크립트, URL마다 다르다)이 첫째다. HTML을 받아야 하면 정화 라이브러리를 쓴다. 콘텐츠 보안 정책(CSP)과 HttpOnly 쿠키는 보조다.

| | XSS | CSRF |
|---|---|---|
| 무엇이 다른가 | 공격자의 **스크립트가 사용자의 브라우저에서 돈다** | 사용자의 브라우저가 **공격자가 만든 요청을 보낸다**. 스크립트가 없어도 된다 |
| 이용하는 믿음 | 사용자가 사이트를 믿는 것 | 사이트가 사용자의 브라우저(쿠키)를 믿는 것 |
| 로그인이 필요한가 | 없어도 된다 | 로그인된 상태여야 한다 |
| 당하는 쪽 | 사용자(브라우저) | 서버에 저장된 사용자의 자료 |
| 막기 | 출력 인코딩 | CSRF 토큰 |

- CSRF 막기: 요청마다 서버가 확인하는 **토큰**(동기화 토큰, 또는 서명한 이중 제출 쿠키), `Sec-Fetch-Site` 머리글 확인, 중요한 동작에 다시 인증. SameSite 쿠키(Strict, Lax, None)는 보조다. GET으로 상태를 바꾸지 않는다. **XSS가 있으면 CSRF 방어는 모두 뚫린다.**
- SSRF 막기: 갈 수 있는 곳의 허용 목록, 리다이렉트를 따라가지 않기, 네트워크 층에서 내부와 메타데이터 주소를 막기, 클라우드에서는 IMDSv2. 차단 목록은 마지막 수단이다. 실제 사례와 설정은 앞선 조사 facts-defense.md D-2.
- 파일 업로드 막기: 확장자 허용 목록, `Content-Type`을 믿지 않기, 서버가 이름을 새로 짓기, 크기 제한, **웹 루트 밖이나 실행이 꺼진 곳에 저장**, 로그인한 사용자만.
- 경로 조작(파일 다운로드) 막기: 사용자가 준 이름을 경로에 잇지 않고 번호로 찾기, 경로를 정규화한 뒤 정해 둔 디렉터리 안인지 확인.
- 세션을 노리는 공격: **세션 하이재킹**(살아 있는 세션 ID를 훔침), **세션 고정**(공격자가 정한 ID로 로그인하게 함 → 로그인할 때 ID를 새로 만든다), 세션 예측(짐작할 수 있는 ID → 안전한 난수). 쿠키 속성: Secure(HTTPS로만), HttpOnly(스크립트가 못 읽음), SameSite.
- 출처: https://owasp.org/www-community/Types_of_Cross-Site_Scripting , https://cheatsheetseries.owasp.org 의 Cross_Site_Scripting_Prevention, Cross-Site_Request_Forgery_Prevention, Server_Side_Request_Forgery_Prevention, File_Upload, Session_Management

### E-4. 로그에서 알아보기 (고전적인 모양까지만)

| 로그에 보이는 것 | 의심 |
|---|---|
| 값에 `'`(`%27`), `--`, `UNION`, `OR 1=1` | SQL 인젝션 시도 |
| `../`(`%2e%2e%2f`)가 되풀이 | 경로 조작 |
| `<script>`(`%3Cscript%3E`) | XSS 시도 |
| 값에 `http://`로 시작하는 바깥 주소, `php://` | 파일 포함, SSRF 시도 |
| `;`, `\|`, `&&` 뒤에 명령 이름 | 운영체제 명령 삽입 시도 |
| 업로드 디렉터리의 `.php`, `.jsp`가 200 | 웹셸 의심 |
| 짧은 시간에 여러 확장자와 경로의 404 | 숨은 파일 찾기 |
| 같은 주소에서 로그인 POST가 수십 번, 그 뒤 다른 크기의 응답 | 비밀번호 대입 성공 의심 |

주소에 보이는 값은 URL 인코딩을 풀어서 읽는다. 상태 번호 200은 "요청을 처리했다"는 뜻이지 공격이 성공했다는 뜻이 아니다. 바이트 수와 오류 로그, 데이터베이스 로그를 함께 본다.

### E-5. OWASP의 두 목록

**OWASP Top 10:2025(정식)**. 앞선 조사 facts-defense.md A-4.

| 2025 | 이름 | 2021과 견주면 |
|---|---|---|
| A01 | Broken Access Control(접근통제 실패) | 그대로 1위. **SSRF(2021 A10)가 여기로 합쳐졌다** |
| A02 | Security Misconfiguration(보안 설정 오류) | 5위에서 올랐다 |
| A03 | Software Supply Chain Failures(소프트웨어 공급망 실패) | "취약하고 오래된 구성 요소"(2021 A06)를 넓혔다 |
| A04 | Cryptographic Failures(암호화 실패) | 2위에서 내렸다 |
| A05 | Injection(인젝션) | 3위에서 내렸다. XSS도 여기에 든다 |
| A06 | Insecure Design(안전하지 않은 설계) | 4위에서 내렸다 |
| A07 | Authentication Failures(인증 실패) | 이름만 다듬었다 |
| A08 | Software or Data Integrity Failures(소프트웨어나 데이터의 무결성 실패) | 그대로 |
| A09 | Security Logging & Alerting Failures(로그와 경보 실패) | 이름의 Monitoring이 Alerting으로 바뀌었다 |
| A10 | Mishandling of Exceptional Conditions(예외 상황의 잘못된 처리) | **새로 들어왔다** |

API를 위한 목록(OWASP API Security Top 10 2023)은 Q-1에 있다. 두 목록은 따로 만들어지고 번호도 다르다.

---

## F. 소프트웨어 개발 보안 (68장)

### F-1. 고시와 안내서의 지금 판

- 근거: 「행정기관 및 공공기관 정보시스템 구축ㆍ운영 지침」 **행정안전부고시 제2025-1호(2025-01-02 시행)** 제50조~제54조와 별표 3 (https://www.law.go.kr/행정규칙/행정기관및공공기관정보시스템구축ㆍ운영지침).
- 새로 만드는 시스템은 설계 산출물과 소스 코드 전체, 유지관리는 바뀐 부분 전체에 적용한다. 상용 소프트웨어는 뺀다.
- 안내서는 「소프트웨어 개발보안 가이드」(2021-11-29 게시)와 「소프트웨어 보안약점 진단가이드」(2021-11-30 게시)다. KISA의 지침 목록 20건(2026-12-22에 봄)에 두 안내서의 새 판은 없다(https://www.kisa.or.kr/2060204 , https://www.kisa.or.kr/2060204/form?postSeq=5).

### F-2. 설계 단계 20항목 (별표 3)

| 갈래 | 개수 | 항목 |
|---|---:|---|
| 입력데이터 검증 및 표현 | 10 | DBMS 조회 및 결과 검증, XML 조회 및 결과 검증, 디렉터리 서비스 조회 및 결과 검증, 시스템 자원 접근 및 명령어 수행 입력값 검증, 웹 서비스 요청 및 결과 검증, 웹 기반 중요 기능 수행 요청 유효성 검증, HTTP 프로토콜 유효성 검증, 허용된 범위 내 메모리 접근, 보안기능 입력값 검증, 업로드ㆍ다운로드 파일 검증 |
| 보안기능 | 8 | 인증 대상 및 방식, 인증 수행 제한, 비밀번호 관리, 중요자원 접근통제, 암호키 관리, 암호연산, 중요정보 저장, 중요정보 전송 |
| 에러처리 | 1 | 예외처리 |
| 세션통제 | 1 | 세션통제 |

### F-3. 구현 단계 49항목, 일곱 유형 (별표 3)

| 유형 | 개수 | 항목 |
|---|---:|---|
| 1. **입력데이터 검증 및 표현** | 17 | SQL 삽입, 코드 삽입, 경로 조작 및 자원 삽입, 크로스사이트 스크립트, 운영체제 명령어 삽입, 위험한 형식 파일 업로드, 신뢰되지 않는 URL 주소로 자동접속 연결, 부적절한 XML 외부 개체 참조, XML 삽입, LDAP 삽입, 크로스사이트 요청 위조, 서버사이드 요청 위조, HTTP 응답분할, 정수형 오버플로우, 보안기능 결정에 사용되는 부적절한 입력값, 메모리 버퍼 오버플로우, 포맷 스트링 삽입 |
| 2. **보안기능** | 16 | 적절한 인증 없는 중요기능 허용, 부적절한 인가, 중요한 자원에 대한 잘못된 권한 설정, 취약한 암호화 알고리즘 사용, 암호화되지 않은 중요정보, 하드코드된 중요정보, 충분하지 않은 키 길이 사용, 적절하지 않은 난수 값 사용, 취약한 비밀번호 허용, 부적절한 전자서명 확인, 부적절한 인증서 유효성 검증, 사용자 하드디스크에 저장되는 쿠키를 통한 정보 노출, 주석문 안에 포함된 시스템 주요정보, 솔트 없이 일방향 해쉬 함수 사용, 무결성 검사 없는 코드 다운로드, 반복된 인증시도 제한 기능 부재 |
| 3. **시간 및 상태** | 2 | 경쟁조건: 검사 시점과 사용 시점(TOCTOU), 종료되지 않는 반복문 또는 재귀 함수 |
| 4. **에러처리** | 3 | 오류 메시지 정보노출, 오류상황 대응 부재, 부적절한 예외 처리 |
| 5. **코드오류** | 5 | Null Pointer 역참조, 부적절한 자원 해제, 해제된 자원 사용, 초기화되지 않은 변수 사용, 신뢰할 수 없는 데이터의 역직렬화 |
| 6. **캡슐화** | 4 | 잘못된 세션에 의한 데이터 정보 노출, 제거되지 않고 남은 디버그 코드, Public 메소드부터 반환된 Private 배열, Private 배열에 Public 데이터 할당 |
| 7. **API 오용** | 2 | DNS lookup에 의존한 보안결정, 취약한 API 사용 |

- 지금의 고시는 **49개**다. 47개라고 적은 교재가 있으면 옛 고시의 수로 보이지만, 그 고시의 원문은 열어 보지 못했다(미확인). 시험에서 개수를 물으면 49로 답한다.
- 일곱 유형의 이름과 순서를 외우는 자리다. "입력, 보안기능, 시간, 에러, 코드, 캡슐화, API".

### F-4. 개발 보안 방법론

| 방법론 | 뼈대 | 특징 |
|---|---|---|
| **MS-SDL** | 교육 → 요구사항 → 설계 → 구현 → 검증 → 배포 → 대응 | 다섯 핵심 단계의 앞뒤에 교육과 대응이 붙는다. 설계에서 위협 모델링을 한다 |
| **Seven Touchpoints** (McGraw) | 효과가 큰 순서로 ① 코드 검토 ② 구조 위험 분석 ③ 모의침투 ④ 위험 기반 보안 시험 ⑤ 오용 사례 ⑥ 보안 요구사항 ⑦ 보안 운영 | 개발 과정을 바꾸지 않고 이미 나오는 산출물(코드, 설계서)에 보안 활동을 얹는다 |
| **CLASP** (OWASP) | 다섯 관점: 개념, 역할 기반, 활동 평가, 활동 구현, 취약성. 24개 활동 | 역할과 활동 중심이라 이미 돌고 있는 개발 과정에 붙이기 쉽다. 지금은 관리되지 않는 옛 문서다 |

- 마이크로소프트의 지금 안내는 단계 대신 **열 가지 실천**이다: 표준과 거버넌스, 검증된 기능과 언어, 설계 검토와 위협 모델링, 암호 표준, 공급망, 개발 환경, 보안 시험, 운영 플랫폼, 감시와 대응, 교육(https://www.microsoft.com/en-us/securityengineering/sdl/practices). 시험의 답은 위의 단계형이다.
- 출처: https://learn.microsoft.com/en-us/compliance/assurance/assurance-microsoft-security-development-lifecycle , http://www.swsec.com/resources/touchpoints/ , https://wiki.owasp.org/index.php/CLASP_Concepts

### F-5. 약점과 취약점에 붙는 이름표

| 이름 | 무엇인가 | 만드는 곳 |
|---|---|---|
| **CWE** | 약점의 **종류**에 붙는 번호(예: CWE-89 SQL 인젝션) | MITRE |
| **CVE** | 특정 제품에서 발견된 **취약점 하나**에 붙는 번호(예: CVE-2021-44228) | CVE 프로그램 |
| **CVSS** | 취약점의 **심각도 점수**(0.0~10.0) | FIRST |
| **EPSS** | 앞으로 30일 안에 **악용될 확률** | FIRST |
| **KEV** | **실제로 악용된** 취약점의 목록 | 미국 CISA |
| CCE | 보안 **설정 항목**에 붙는 번호 | NIST(원문을 열지 못했다: 미확인) |

**무엇이 다른가**: CWE는 종류, CVE는 낱개, CVSS는 심각한 정도, EPSS는 확률, KEV는 이미 일어난 일이다. EPSS와 KEV의 지금 상태, 미국 연방의 새 기준(BOD 26-04)은 앞선 조사 facts-defense.md B절.

**CVSS 4.0의 지표 묶음 넷**

| 묶음 | 무엇을 | 지표 |
|---|---|---|
| Base(기본) | 변하지 않는 성질 | 공격 쪽 AV, AC, **AT**(새로), PR, UI / 취약한 시스템의 영향 VC, VI, VA / 뒤따르는 시스템의 영향 SC, SI, SA |
| Threat(위협) | 지금 악용되고 있나 | E |
| Environmental(환경) | 우리 조직에서의 중요도 | CR, IR, AR와 고친 기본 지표 |
| Supplemental(보충) | 점수에 들어가지 않는 참고 | S, AU, R, V, RE, U |

- 등급: 없음 0.0, 낮음 0.1~3.9, 보통 4.0~6.9, 높음 7.0~8.9, **심각(Critical) 9.0~10.0**. 표기는 CVSS-B, BT, BE, BTE로 어느 묶음까지 넣었는지 밝힌다.
- 3.1에서 바뀐 것: Temporal이 Threat으로, Scope(범위)가 없어지고 영향이 두 시스템으로 나뉘었다. 출처: https://www.first.org/cvss/v4.0/specification-document

**CWE Top 25 2026판(2026-12-16 공개)**: 1 CWE-79 XSS, 2 CWE-78 운영체제 명령 삽입, 3 CWE-89 SQL 삽입, 4 CWE-306 중요 기능의 인증 누락, 5 CWE-284 부적절한 접근통제, 6 CWE-94 코드 삽입, 7 CWE-22 경로 조작, 8 CWE-502 역직렬화, 9 CWE-416 해제된 메모리 사용, 10 CWE-862 인가 누락. 올해부터 KEV와 EPSS를 점수에 넣어 순위가 크게 움직였다. CSRF(CWE-352)는 3위에서 44위로 밀려 목록에서 빠졌다. 출처: https://cwe.mitre.org/top25/archive/2026/2026_cwe_top25.html , https://cwe.mitre.org/top25/archive/2026/2026_key_insights.html

### F-6. 개발 보안 도구

| 도구 | 보는 것 | 언제 | 잘하는 것 | 못하는 것 |
|---|---|---|---|---|
| **SAST** 정적 분석 | 소스나 바이너리를 돌리지 않고(화이트박스) | 코딩, 빌드 | 줄 번호까지 짚는다, 일찍 찾는다 | 오탐이 많고 설정이나 실행 환경의 문제는 모른다 |
| **DAST** 동적 분석 | 돌고 있는 앱을 밖에서 두드린다(블랙박스) | 시험, 운영 | 설정과 인증의 문제까지 본다, 언어를 가리지 않는다 | 코드의 어디인지 모르고 닿지 못한 화면은 놓친다 |
| **IAST** 상호작용 분석 | 앱 안에 심은 센서가 시험 중에 본다 | 시험 | 둘의 장점을 합쳐 오탐이 적다 | 센서를 심어야 하고 지원 언어가 정해져 있다 |
| **SCA** 구성 요소 분석 | 가져다 쓴 라이브러리의 목록과 알려진 취약점, 라이선스 | 빌드 | Log4Shell 같은 문제를 찾는다. SBOM을 만든다 | 직접 짠 코드는 보지 않는다 |
| **퍼징** | 비정상 입력을 많이 만들어 넣고 죽는지 본다 | 시험 | 메모리 오류처럼 예상 못 한 것을 찾는다 | 논리의 잘못은 못 찾고 오래 걸린다 |

출처: https://owasp.org/www-community/Source_Code_Analysis_Tools , https://owasp.org/www-community/Vulnerability_Scanning_Tools , https://owasp.org/www-community/Component_Analysis , https://owasp.org/www-community/Fuzzing , https://owasp.org/www-project-devsecops-guideline/

---

## G. DHCP와 DNS (69, 70장)

### G-1. DHCP의 네 단계 (RFC 2131)

| 순서 | 메시지 | 누가 | 어떻게 | 내용 |
|---|---|---|---|---|
| 1 | **DISCOVER** | 클라이언트 | 방송(출발지 0.0.0.0) | 서버가 있나요 |
| 2 | **OFFER** | 서버 | 방송 또는 유니캐스트 | 이 주소를 쓰겠나요(임대 시간, 서버 식별자) |
| 3 | **REQUEST** | 클라이언트 | **방송** | 이 서버의 이 주소를 쓰겠다. 방송이라 고르지 않은 서버도 알고 거둬들인다 |
| 4 | **ACK** | 서버 | 방송 또는 유니캐스트 | 확정 |

- 앞 글자로 DORA라고 외운다. 그 밖의 메시지: NAK(안 된다), DECLINE(받은 주소를 이미 누가 쓰고 있다), RELEASE(돌려준다), INFORM(주소는 있으니 설정만 달라).
- 포트: **서버 67/UDP, 클라이언트 68/UDP**. DHCPv6는 서버 547, 클라이언트 546이고 지금 문서는 RFC 9915(8415를 대신한다)다.
- 임대 갱신: 임대 시간의 **50%(T1)**에 준 서버에 유니캐스트로 묻고, **87.5%(T2)**가 되면 아무 서버에나 방송으로 묻는다.

### G-2. DHCP를 노리는 공격

| 공격 | 원리 | 결과 | 막기 |
|---|---|---|---|
| **고갈(starvation)** | MAC 주소를 꾸며 DISCOVER와 REQUEST를 쏟아 내 주소를 모두 빌린다 | 정상 단말이 주소를 받지 못한다. 가짜 서버를 세우는 앞 단계가 되기도 한다 | 스위치 포트마다 배울 MAC 수 제한(포트 보안) |
| **가짜 서버(rogue DHCP, DHCP 스푸핑)** | 진짜보다 먼저 OFFER를 보내 게이트웨이나 DNS를 자기 주소로 알려 준다 | 중간자 공격, 파밍 | **DHCP 스누핑** |

- **DHCP 스누핑**: 스위치가 포트를 신뢰(서버 쪽)와 비신뢰(단말 쪽)로 나누고, 비신뢰 포트에서 오는 **서버의 메시지(OFFER, ACK)를 버린다.** 그러면서 IP, MAC, 포트, VLAN, 임대 시간의 표를 만든다. 이 표를 동적 ARP 검사(DAI)와 IP 소스 가드가 쓴다(41장, 52장).
- RFC 2131의 7절이 스스로 인증이 없어 가짜 서버와 주소를 독차지하는 단말에 약하다고 적어 두었다. 인증 옵션(RFC 3118)은 있으나 거의 쓰이지 않는다(쓰이는 정도는 추론). 중계 장비가 어느 포트에서 온 요청인지 적는 옵션 82는 RFC 3046.
- 출처: https://www.juniper.net/documentation/us/en/software/junos/security-services/topics/topic-map/example-configuring-port-limiting.html , https://www.juniper.net/documentation/us/en/software/junos/security-services/topics/concept/port-security-dhcp-snooping-els.html

### G-3. DNS의 질의 순서와 레코드

`www.saessak.example`을 처음 묻는 단말의 길

1. 단말이 자기 **hosts 파일과 DNS 캐시**를 본다(윈도우는 hosts의 내용을 캐시에 미리 올려 둔다).
2. 없으면 설정된 **재귀 서버**(통신사나 회사의 서버)에 묻는다. 이것이 **재귀 질의**다: "답을 끝까지 찾아서 달라"(RD=1).
3. 재귀 서버가 자기 캐시를 보고, 없으면 **루트 → 최상위(TLD) → 그 도메인의 권한 있는 서버** 순으로 묻는다. 이것이 **반복 질의**다: 상대는 답이나 "저기에 물어보라"는 위임을 준다.
4. 재귀 서버가 답을 TTL 동안 캐시하고 단말에 돌려준다.

출처: RFC 1034 4.3.1절과 5.3.3절, https://learn.microsoft.com/en-us/windows-server/networking/dns/queries-lookups . **재귀 질의는 단말과 재귀 서버 사이, 반복 질의는 재귀 서버와 나머지 서버 사이**다.

| 레코드 | 번호 | 뜻 | 레코드 | 번호 | 뜻 |
|---|---:|---|---|---:|---|
| A | 1 | 이름 → IPv4 | TXT | 16 | 글(SPF, DKIM, DMARC) |
| NS | 2 | 이 구역의 이름 서버 | AAAA | 28 | 이름 → IPv6 |
| CNAME | 5 | 별명 → 진짜 이름 | SRV | 33 | 서비스의 호스트와 포트 |
| SOA | 6 | 구역의 시작과 관리 정보 | DS | 43 | 하위 구역 키의 지문 |
| PTR | 12 | IP → 이름(역방향) | RRSIG | 46 | 레코드 묶음의 서명 |
| MX | 15 | 메일 서버(숫자가 **작을수록 먼저**) | NSEC / NSEC3 | 47 / 50 | 없다는 증명 |
| IXFR / AXFR | 251 / 252 | 바뀐 만큼 / 통째로 존 전송 | DNSKEY | 48 | 구역의 공개키 |
| ANY | 255 | 있는 것 모두(증폭 공격에 쓰인다) | CAA | 257 | 인증서를 발급해도 되는 CA |

머리글의 표시: QR(질의 0, 응답 1), AA(권한 있는 답), **TC(잘렸으니 TCP로 다시)**, RD(재귀를 바란다), RA(재귀를 해 준다), AD(DNSSEC으로 확인됐다), CD(확인하지 말라). 응답 번호(RCODE): 0 정상, 1 형식 오류, 2 SERVFAIL, **3 NXDOMAIN(그런 이름이 없다)**, 4 미구현, 5 REFUSED.

### G-4. 존 파일과 존 전송

```text
$TTL 3600
@       IN SOA  ns.saessak.example. admin.saessak.example. (
                2026122201 ; 일련번호(serial)
                7200       ; 새로 고침(refresh)
                1800       ; 다시 시도(retry)
                1209600    ; 만료(expire)
                600 )      ; 부정 응답의 캐시 시간(minimum)
        IN NS   ns.saessak.example.
        IN NS   ns2.saessak.example.
        IN MX   10 mail.saessak.example.
        IN A    203.0.113.10
ns      IN A    203.0.113.30
ns2     IN A    203.0.113.31
mail    IN A    203.0.113.20
www     IN CNAME saessak.example.
```

`named-checkzone`으로 확인한 파일이다 [실습 확인].

| SOA의 칸 | 뜻 |
|---|---|
| MNAME | 주 서버의 이름 |
| RNAME | 관리자 메일. **@ 대신 점**을 쓴다(admin.saessak.example. = admin@saessak.example) |
| SERIAL | 판 번호. 고칠 때마다 올려야 보조 서버가 알아챈다 |
| REFRESH | 보조 서버가 바뀌었는지 물으러 오는 간격 |
| RETRY | 실패했을 때 다시 물어보는 간격 |
| EXPIRE | 끝내 연락이 안 되면 자료를 버리는 때 |
| MINIMUM | **없다는 답(부정 응답)을 캐시하는 시간**(RFC 2308부터). 옛 교재에는 "기본 TTL"로 적혀 있다 |

- 이름 끝의 점을 빼면 뒤에 구역 이름이 덧붙는다. 존 파일에서 가장 흔한 실수다.
- **존 전송**은 보조 서버가 주 서버의 구역을 베끼는 일이다. AXFR은 통째로, IXFR은 바뀐 만큼(RFC 1995). **AXFR은 TCP 53만** 쓴다(RFC 5936). 아무에게나 허용하면 서버의 이름과 주소가 통째로 드러난다.
- 일반 질의는 UDP 53이지만 TCP도 반드시 지원해야 한다(RFC 7766). 답이 커서 잘리면(TC=1) TCP로 다시 묻는다. "DNS는 UDP만 쓴다"는 틀린 말이다. TLS로 감싼 존 전송은 RFC 9103.

### G-5. 캐시 포이즈닝과 카민스키 공격

- 재귀 서버는 네 가지가 맞으면 답을 받아들인다: 질문이 같고, ID가 같고, 물어본 서버의 주소에서 왔고, 내가 물을 때 쓴 주소와 포트로 왔다(RFC 5452).
- **캐시 포이즈닝**: 진짜 답보다 먼저, ID를 맞힌 가짜 답을 넣어 캐시를 오염시킨다. 그 서버를 쓰는 모두가 TTL 동안 가짜 주소로 간다.
- **카민스키 공격**(2008, CVE-2008-1447, https://www.kb.cert.org/vuls/id/800113 ): 전에는 한 번 실패하면 진짜 답이 캐시되어 TTL이 끝날 때까지 기다려야 했다. 이 공격은 **있지도 않은 하위 이름을 계속 바꿔 물어** 기다림 없이 되풀이하고, 가짜 답의 **권한과 추가 부분**에 이름 서버의 주소를 실어 도메인 전체를 가로챈다. 당시에는 출발지 포트가 고정인 서버가 많아 맞힐 것이 ID 16비트뿐이었다.
- 막기: **출발지 포트와 ID를 무작위로**(16비트에 16비트 가까이를 더한다), 구역 밖의 덤 자료는 받지 않기, 의심스러우면 TCP로 다시 묻기, 재귀는 내부에만 열기. 근본 대책은 **DNSSEC**이다.
- 알아보기: 같은 도메인의 있지도 않은 하위 이름 질의가 쏟아지고, ID만 다른 응답이 한꺼번에 들어온다.

### G-6. DNSSEC

| 레코드 | 하는 일 |
|---|---|
| DNSKEY | 구역의 공개키. KSK(키에 서명하는 키)와 ZSK(자료에 서명하는 키) |
| RRSIG | 레코드 묶음(RRset)의 서명 |
| **DS** | **상위 구역**에 두는, 하위 구역 KSK의 해시. 이것으로 믿음이 루트에서 아래로 이어진다 |
| NSEC / NSEC3 | 없는 이름임을 증명. NSEC은 다음 이름을 보여 구역이 통째로 드러나고(존 워킹), NSEC3는 이름을 해시로 바꿔 이를 줄인다 |

| 제공하는 것 | **제공하지 않는 것** |
|---|---|
| 자료의 출처 인증 | **기밀성**(질의와 답은 평문이다) |
| 자료의 무결성 | 접근 통제 |
| 부재 증명 | **서비스 거부 방어**(답이 커져 증폭에 쓰이기 쉽다) |
| | 존 전송과 동적 갱신의 보호(TSIG, RFC 8945가 맡는다) |

- 출처: RFC 4033~4035. 알고리즘은 8(RSASHA256), 13(ECDSA P-256), 15(Ed25519)를 권하고, SHA-1을 쓰는 5와 7은 RFC 9905(2025-12)로 폐기됐다. NSEC3의 반복 횟수는 0이 권고다(RFC 9276).
- 질의 내용을 숨기는 것은 DNSSEC이 아니라 다음 셋이다: **DoT**(853/TCP, RFC 7858), **DoH**(443, RFC 8484), DoQ(853/UDP, RFC 9250). DoH는 웹 통신과 섞여 회사가 골라 막기 어렵다.

**루트 키 교체 일정**

| 때 | 일 |
|---|---|
| 2026-10-11 14:00 UTC | 새 KSK-2024(태그 **38696**)가 서명을 시작했다. 끝났다 |
| **2027-01-11** | 옛 KSK-2017(태그 20326)에 폐기 표시 |
| **2027-03-22** | 옛 키를 루트에서 제거 |
| 2027-04-30 예정 | 다음 키(KSK-2027) 만들기 |

2026-12-22에 루트 서버(k.root-servers.net)에 물어 서명 키가 38696이고 두 KSK가 함께 실려 있음을 확인했다. 출처: https://www.icann.org/resources/pages/ksk-rollover , https://www.iana.org/dnssec/files . 교재에 "루트 키는 2018년에 한 번 바뀌었다"고 적혀 있으면 이제 두 번째다.

### G-7. BIND 9의 판과 기본값

| 판 | 상태 (2026-12-22) |
|---|---|
| **9.20**(9.20.32) | 지금의 안정판(ESV) |
| 9.18 | **2026-06에 끝났다** |
| 9.21(9.21.29) | 개발판. 여기서 나올 9.22는 2026년 4분기 뒤로 미뤄졌다 |
| 9.16 | 끝났지만 록키 9(RHEL 9)이 자체 관리로 쓴다. 실습 컨테이너는 9.16.50 |

| 설정 | 9.20의 기본 | 권하는 값 |
|---|---|---|
| **allow-transfer** | **none**(9.20부터. **9.18까지는 any였다**) | 보조 서버의 주소나 TSIG 키만 |
| allow-query | any | 권한 서버는 any, 재귀 서버는 내부만 |
| recursion | yes | 권한 서버는 no |
| allow-recursion | localnets, localhost | 내부 대역만. any면 **열린 재귀 서버**가 되어 증폭 공격에 쓰인다 |
| version | 진짜 판을 답한다 | `"none"` 같은 다른 글 |
| rate-limit | 꺼짐(responses-per-second 0) | 권한 서버에서 켠다(Q-6) |
| dnssec-validation | auto | auto |
| allow-update | none | none 또는 TSIG 키. IP만으로 허용하면 위험하다고 경고한다 |
| minimal-any | no | yes면 ANY에 짧게 답한다 |

- 실습 컨테이너(9.16.50)의 내장 기본값을 `named -C`로 읽으면 `allow-transfer {any;}`다 [실습 확인]. **독자의 실습 화면은 옛 기본값**이라, 설정을 적지 않으면 존 전송이 열린다. 본문에서 이 차이를 밝힌다.
- 출처: https://bind9.readthedocs.io/en/stable/reference.html , https://kb.isc.org/docs/aa-00896 , https://www.isc.org/download/

### G-8. DNS 점검 항목 (KISA 2026 가이드)

| 번호 | 항목 | 등급 | 볼 것 |
|---|---|---|---|
| U-49 | DNS 보안 버전 패치 | 상 | `named -v` |
| U-50 | DNS Zone Transfer 설정 | 상 | `allow-transfer { 보조 서버 IP; };`. 옛 BIND 4의 named.boot에서는 `xfrnets` |
| U-51 | 취약한 동적 업데이트 설정 금지 | 중 | `allow-update { none; };` |

---

## H. 데이터베이스 보안 (71장)

### H-1. 무결성과 트랜잭션

| 무결성 | 뜻 | 지키는 도구 |
|---|---|---|
| **개체 무결성** | 기본키는 비거나 겹치지 않는다 | PRIMARY KEY, UNIQUE |
| **참조 무결성** | 외래키는 상대 테이블에 있는 값이거나 비어 있다 | FOREIGN KEY |
| **도메인 무결성** | 칸의 값이 정해진 형식과 범위 안에 있다 | 자료형, CHECK, NOT NULL, DEFAULT |
| 사용자 정의 무결성 | 업무의 규칙(예: 주문량은 재고를 넘지 않는다) | 트리거, 저장 프로시저, CHECK |

출처: https://learn.microsoft.com/en-us/previous-versions/sql/sql-server-2008-r2/ms184276(v=sql.105)

| 성질 | 뜻 | 깨지면 |
|---|---|---|
| **원자성**(Atomicity) | 모두 되거나 하나도 안 된다 | 돈이 빠져나가기만 한다 |
| **일관성**(Consistency) | 끝난 뒤에도 규칙이 지켜진다 | 규칙에 어긋난 자료가 남는다 |
| **격리성**(Isolation) | 동시에 돌아도 서로의 중간을 보지 못한다 | 남이 고치는 중인 값을 읽는다 |
| **지속성**(Durability) | 끝난 결과는 고장이 나도 남는다 | 확정한 거래가 사라진다 |

출처: https://www.postgresql.org/docs/current/glossary.html

### H-2. 집성, 추론, 다중 실체화

| | 뜻 | 막기 |
|---|---|---|
| **집성**(aggregation) | 하나하나는 낮은 등급인 자료를 **모으면** 더 높은 등급의 비밀이 된다(지점별 판매량 → 회사 전체 실적) | 모아 볼 수 있는 양을 제한, 접근 기록 |
| **추론**(inference) | 볼 수 있는 자료에서 볼 수 없는 자료를 **이끌어 낸다**(통계 질의를 조금씩 바꿔 한 사람의 값을 알아냄) | 질의 제한, 결과에 잡음 섞기, 다중 실체화 |
| **다중 실체화**(polyinstantiation) | 같은 이름(기본키)의 자료를 **보안 등급마다 다른 값으로 여러 벌** 둔다 | 낮은 등급의 사용자가 "없다"나 "거절"에서 비밀의 존재를 추론하지 못하게 하는 **추론 대책**이다 |

- 무엇이 다른가: 집성은 **모으기**, 추론은 **짐작하기**다. 집성한 자료로 추론하기도 한다.
- 출처: NCSC TR-005 제1권과 제3권(https://wiretapped.mirrorservice.org/info/reference/ncsc-publications/NCSC-TR-005-1.txt , NCSC-TR-005-3.txt)

### H-3. 세 가지 통제

| 통제 | 막으려는 것 | 예 |
|---|---|---|
| **접근 통제**(access control) | 권한 없는 사용자가 자료에 직접 닿는 것 | GRANT, 뷰, 역할 |
| **추론 통제**(inference control) | 허락된 결과를 엮어 비밀을 알아내는 것 | 최소 응답 수, 잡음, 겹치는 질의 제한 |
| **흐름 통제**(flow control) | 자료가 높은 등급에서 낮은 등급으로 옮겨 가는 것 | 등급 붙이기, 복사 제한 |

데닝 부부의 1979년 논문(https://faculty.nps.edu/dedennin/publications/DataSecurity.pdf)은 여기에 암호 통제를 더해 넷으로 나눈다. 셋이라고 하면 암호를 뺀 것이다.

### H-4. 암호화 방식 견주기

| 방식 | 암호화하는 곳 | 좋은 점 | 나쁜 점 |
|---|---|---|---|
| **API** | 응용 서버(앱이 암호 함수를 부른다) | DB의 부담이 없고 앱에서 DB까지 암호문으로 간다 | **앱을 고쳐야 한다** |
| **플러그인**(Plug-in) | DB 서버에 얹은 모듈 | 앱을 거의 고치지 않는다 | **DB 서버의 부담이 크다.** 앱과 DB 사이는 평문이다 |
| **하이브리드** | 둘을 섞는다(무거운 것은 API, 나머지는 플러그인) | 성능과 편의를 맞춘다 | 구성이 복잡하다 |
| **TDE** | DBMS 엔진이 파일에 쓰고 읽을 때 | **앱을 고치지 않는다.** 색인을 그대로 쓴다 | 권한 있는 사용자의 질의에는 모두 풀려 나온다. 저장된 파일만 지킨다. 지원하는 DBMS만 된다 |
| **파일 암호화** | 운영체제의 파일 층 | DBMS를 가리지 않고 로그와 백업 파일까지 된다 | 지키는 구간이 가장 짧다. DB에 로그인한 사람은 막지 못한다 |
| 토큰화 | 토큰 서버 | 길이와 형식이 그대로다 | 쓸 수 있는 자료형이 정해져 있다 |

- 질문의 요령: "앱을 고치지 않는다"면 TDE나 플러그인이나 파일 암호화, "DB 서버에 부담이 없다"면 API, "디스크를 훔쳐 가도 못 읽지만 로그인한 관리자에게는 보인다"면 TDE.
- 출처: 개인정보보호위원회 「개인정보의 암호화 조치 안내서」(2020.12, https://www.pipc.go.kr 게시글 7041). **지금은 "과거 안내서"로 옮겨졌고**, 2026.11의 안전성 확보조치 기준 안내서(게시글 12611)에는 이 비교표가 없다. 개념은 그대로 유효하다. TDE가 저장된 자료만 지킨다는 것은 https://learn.microsoft.com/en-us/sql/relational-databases/security/encryption/transparent-data-encryption
- 안내서 안에서 표끼리 다른 곳이 있다(DB 서버 암호화를 누가 요청하는지, 표 6과 표 8~12): 불일치.

### H-5. 접근제어 솔루션의 구성

| 방식 | 놓는 법 | 좋은 점 | 나쁜 점 |
|---|---|---|---|
| **에이전트** | DB 서버에 프로그램을 깐다 | 서버에 직접 앉아 하는 접속(콘솔)까지 통제하고 기록한다 | 서버에 부담이 되고 장애가 번질 수 있다 |
| **게이트웨이**(프록시) | 모든 접속이 거쳐 가게 한다 | 접속과 질의를 **막을 수 있다** | 우회해 직접 붙는 길을 따로 막아야 하고, 장비가 서면 접속이 끊긴다(이중화) |
| **스니핑**(미러링, TAP) | 지나가는 통신을 복사해 본다 | 서비스에 영향이 없다 | **감사가 중심이고 막기는 어렵다** |
| 하이브리드 | 게이트웨이나 스니핑에 에이전트를 더한다 | 빈틈을 메운다 | 비싸고 복잡하다 |

- 불일치: 스니핑 방식으로 막을 수 있는지. 한 논문은 막지 못한다고, 다른 논문은 세션을 끊는 방식으로 막을 수 있다고 적었다. 시험에서는 "감사 중심"이 답이다.
- 출처: 한국콘텐츠학회논문지 14(6) 2014(https://koreascience.kr/article/JAKO201420249946609.pdf), 한국컴퓨터정보학회논문지 19(12) 2014(https://koreascience.kr/article/JAKO201402755362920.pdf)

### H-6. DBMS 점검

| DBMS | 포트(TCP) | 볼 것 |
|---|---|---|
| Oracle | 1521(리스너) | 기본 계정(scott, system, sys, dbsnmp)의 초기 비밀번호, PUBLIC에 준 권한, `REMOTE_OS_AUTHENT=FALSE`, 리스너, 감사 |
| MySQL, MariaDB | 3306 | 기본 계정 root의 비밀번호, 호스트가 `%`인 계정(어디서나 접속), `mysql.user` 같은 시스템 테이블의 접근 권한 |
| MS SQL Server | 1433(1434/UDP는 Browser) | sa 계정, **xp_cmdshell**, 레지스트리 프로시저, Windows 인증 모드 |
| PostgreSQL | 5432 | `pg_hba.conf`의 접속 주소와 인증 방식 |

Oracle의 1521은 널리 쓰는 값이지만 IANA에는 다른 이름(ncube-lm)으로 등록돼 있다.

**KISA 2026 가이드 D-01~26**

| 번호 | 항목 | 등급 | 번호 | 항목 | 등급 |
|---|---|---|---|---|---|
| 01 | 기본 계정의 비밀번호와 정책 변경 | 상 | 14 | 주요 파일의 접근 권한 | 중 |
| 02 | 불필요한 계정 제거나 잠금 | 상 | 15 | 리스너 로그와 trace 파일 변경 제한 | 하 |
| 03 | 비밀번호 사용 기간과 복잡도 | 상 | 16 | Windows 인증 모드 사용 | 하 |
| 04 | 관리자 권한은 꼭 필요한 계정에만 | 상 | 17 | Audit Table은 관리자 계정만 | 하 |
| 05 | 비밀번호 재사용 제약 | 중 | 18 | Role이 Public으로 설정되지 않게 | 상 |
| 06 | 사용자마다 따로 계정 | 중 | 19 | OS_ROLES, REMOTE_OS_AUTHENTICATION, REMOTE_OS_ROLES를 FALSE | 상 |
| 07 | root 권한으로 서비스 구동 제한 | 중 | 20 | 인가되지 않은 Object Owner 제한 | 하 |
| 08 | 안전한 암호화 알고리즘(SHA-256 이상) | 상 | 21 | 인가되지 않은 GRANT OPTION 제한 | 중 |
| 09 | 로그인 실패 시 잠금 | 중 | 22 | 자원 제한 기능 TRUE | 하 |
| 10 | 원격 접속 제한 | 상 | 23 | xp_cmdshell 사용 제한 | 상 |
| 11 | 시스템 테이블 접근 제한 | 상 | 24 | Registry Procedure 권한 제한 | 상 |
| 12 | 안전한 리스너 비밀번호 | 상 | 25 | 보안 패치 | 상 |
| 13 | 불필요한 ODBC/OLE-DB 제거 | 중 | 26 | 감사 기록 설정 | 상 |

- 2021년 고시의 D-1~D-11과 번호가 다르다(M-1). 대상은 Oracle, MS SQL, MySQL, Altibase, Tibero, PostgreSQL, Cubrid다.
- **xp_cmdshell**은 SQL Server에서 운영체제 명령을 실행하는 확장 저장 프로시저다. SQL 인젝션이 서버 장악으로 번지는 길이라 끈다. 끄는 값은 **0**이고 기본도 꺼져 있다: `EXEC sp_configure 'xp_cmdshell', 0; RECONFIGURE;` (먼저 `show advanced options`를 1로). **가이드 D-23의 끄는 예시에는 1로 잘못 적혀 있다**(불일치, https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/xp-cmdshell-server-configuration-option).
- 리스너 비밀번호(D-12)는 Oracle 12c R2부터 없어진 기능이다. 그 뒤의 판은 로컬 운영체제 인증을 쓴다.
- D-10의 도구: Oracle `sqlnet.ora`의 `tcp.validnode_checking=yes`와 `tcp.invited_nodes`, MySQL의 계정 호스트, PostgreSQL의 `pg_hba.conf`.

---

## I. 전자상거래 보안 (72장)

### I-1. 전자지불의 종류와 전자화폐의 조건

- 법의 갈래: 「전자금융거래법」 제2조 11호는 **전자지급수단**을 전자자금이체, 직불전자지급수단, 선불전자지급수단, 전자화폐, 신용카드, 전자채권과 그 밖의 전자적 방법으로 든다(법률 제21205호, 2026-12-17 시행, https://www.law.go.kr/법령/전자금융거래법). 교재의 "전자화폐형, 신용카드형, 전자수표형, 계좌이체형"은 학계의 갈래라 법의 갈래와 다르다.

**이상적인 전자화폐의 조건** (오카모토와 오타의 "Universal Electronic Cash", CRYPTO '91, https://link.springer.com/content/pdf/10.1007/3-540-46766-1_27.pdf , 같은 저자들의 특허 https://patents.google.com/patent/US5224162A/en)

| 조건 | 뜻 |
|---|---|
| 독립성(디지털 정보화) | 안전이 종이나 카드 같은 물리적 조건에 기대지 않는다. 그래서 네트워크로 보낼 수 있다 |
| 안전성(**재사용 불가**) | 복사해 두 번 쓰거나 위조하지 못한다 |
| **익명성**(추적 불가) | 누가 무엇을 샀는지 아무도 이을 수 없다 |
| **오프라인성** | 낼 때마다 은행에 물어보지 않아도 된다 |
| **양도성** | 다른 사람에게 넘길 수 있다 |
| **분할 이용** | 큰 금액을 나눠 쓸 수 있다 |

- 뒤의 두 가지는 편하게 쓰려는 조건이다. 익명성과 재사용 방지는 부딪친다. 두 번 썼을 때만 신원이 드러나게 하는 방법과 은닉서명(12장)으로 푼다.
- 우리 법이 전자화폐로 인정하는 요건은 다르다(제2조 15호): 정한 수 이상의 지역과 가맹점에서 쓸 수 있고, 발행한 곳이 아닌 제3자의 물건을 살 수 있고, 살 수 있는 업종이 다섯 이상으로 정한 수를 넘고, **현금이나 예금과 같은 값으로 바꿔 발행**되고, **현금이나 예금으로 다시 바꿔 줄 것을 발행자가 보장**해야 한다. 앞의 둘째 요건이 가리키는 "제14호 가목"은 2023-09-14 개정으로 지워졌는데 조문에는 그대로 남아 있다.

### I-2. SET과 이중서명

SET(Secure Electronic Transaction)은 비자와 마스터카드가 1997-05-31에 1.0판을 낸 신용카드 지불 규약이다(https://www.maithean.com/docs/set_bk1.pdf). 지금은 쓰이지 않지만 이중서명 때문에 시험에 나온다.

| 참여자 | 하는 일 |
|---|---|
| 카드 소지자 | 산다. 전자지갑을 쓴다 |
| 상점 | 판다 |
| 발급사 | 카드를 준 은행 |
| 매입사 | 상점과 계약하고 대금을 처리하는 은행 |
| **지불 게이트웨이** | 인터넷의 지불 메시지를 기존 카드망에 이어 준다. 매입사나 매입사가 정한 제3자가 맡는다 |
| 인증기관(CA) | 참여자 모두의 인증서를 준다 |

**이중서명(dual signature)**: 상점에는 카드 번호를, 은행에는 산 물건을 알리지 않으면서, 두 정보가 한 거래임을 보증한다.

```text
주문 정보(OI) → 해시 = H(OI) ┐
                             ├ 이어 붙여 다시 해시 = H( H(PI) || H(OI) ) → 카드 소지자의 개인키로 서명 = 이중서명
지불 정보(PI) → 해시 = H(PI) ┘
```

| 받는 쪽 | 볼 수 있는 것 | 받은 해시 | 확인하는 법 |
|---|---|---|---|
| 상점 | 주문 정보 | H(PI) | 주문 정보를 직접 해시하고 H(PI)와 이어 해시한 값이, 서명을 카드 소지자의 공개키로 푼 값과 같은지 |
| 지불 게이트웨이 | 지불 정보 | H(OI) | 지불 정보를 직접 해시하고 H(OI)와 이어 해시해 같은지 |

- 지불 정보는 한 번 쓰는 대칭키로 암호화하고 그 키를 **지불 게이트웨이의 공개키**로 감싼다. 상점은 전달만 하고 열지 못한다. 이것을 전자봉투라고 한다.
- 순서: 카드 소지자 → 상점(주문 정보, 암호화된 지불 정보, 이중서명) → 지불 게이트웨이 → 발급사 승인 → 상점 → 배송 → 대금 청구.
- 해시를 이어 붙이는 차례는 책마다 다르게 그려진다. 원문은 두 해시를 이어 붙인다고만 하면 되므로 문제에서 차례를 묻지 않는다.

| | SET | SSL/TLS |
|---|---|---|
| 목적 | 카드 지불 전용 | 어떤 통신이든 |
| 지키는 구간 | 카드 소지자에서 은행까지 | 브라우저에서 상점 서버까지 |
| 상점이 카드 번호를 보나 | **보지 못한다** | **본다** |
| 부인방지 | 된다(서명) | 안 된다 |
| 인증 | 모두 인증서(카드 소지자의 인증서는 브랜드가 정하면 생략할 수 있었다) | 보통 서버만 |
| 널리 쓰였나 | 퍼지지 못했다(참여자 모두가 인증서와 전용 프로그램을 갖춰야 했던 것이 까닭으로 꼽힌다: 추론) | 표준이 되었다 |

### I-3. 지금의 카드 결제

| | 하는 일 | 지금 |
|---|---|---|
| **3-D Secure 2**(EMV 3DS) | 카드 없이 하는 결제에서 발급사가 본인을 확인한다. 기기와 거래 정보를 보고 위험이 낮으면 그대로 승인(마찰 없는 흐름), 높으면 일회용 비밀번호나 생체로 더 확인(추가 인증) | 2.3.1 계열. 2.4는 초안이고 의견을 2027-01-08까지 받는다 |
| **결제 토큰화** | 카드 번호(PAN)를 토큰으로 바꾸고 그 상점이나 기기에서만 쓰이게 묶는다. 새어도 다른 곳에서 못 쓴다 | EMV 규격. 같은 카드의 토큰들을 잇는 번호가 PAR |
| **PCI DSS** | 카드 정보를 저장하고 처리하고 전송하는 모든 곳의 보안 기준 | **4.0.1(2024-06-11 공개)만 유효하다** |

- 이름의 3-D는 발급사, 매입사, 상호운용의 세 영역(domain)을 뜻하는 말로 알려져 있으나 규격의 원문에서 확인하지는 못했다(미확인).
- PCI DSS: 3.2.1은 2024-03-31, 4.0은 2024-12-31에 끝났고, 미뤄 둔 새 요구사항은 2025-03-31부터 의무다. 2026-06-03~07-20에 다음 개정을 위한 의견을 받았으나 새 판의 날짜는 나오지 않았다.
- 우리나라: 「여신전문금융업법」(법률 제21065호, 2025-10-01 시행) 제19조 3항 가맹점은 **등록된 단말기**로 거래해야 하고, 제27조의4 단말기는 기술기준에 맞춰 금융위원회에 등록한다(업무는 여신전문금융업협회장에게 위탁). 제54조의5는 신용정보의 보호.
- 출처: https://www.emvco.com/emv-technologies/3-d-secure/ , https://www.emvco.com/emv-technologies/payment-tokenisation/ , https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1 , https://blog.pcisecuritystandards.org/request-for-comments-pci-data-security-standard-pci-dss-v4.0.1

### I-4. XML 보안과 ebXML

| 이름 | 하는 일 | 지금 문서 |
|---|---|---|
| **XML Signature** | XML의 전체나 **일부**에 서명. 서명이 자료 안에(enveloped), 자료를 감싸며(enveloping), 따로(detached) | 1.1(2013-04-11, W3C) |
| **XML Encryption** | XML의 전체나 일부를 암호화 | 1.1(2013-04-11, W3C) |
| **XKMS** | 공개키의 등록과 확인을 맡기는 서비스. X-KISS(찾기와 검증), X-KRSS(등록, 갱신, 폐기) | 2.0(2005-06-28, W3C) |
| **SAML** | 인증과 속성과 인가의 **주장(assertion)을 주고받는다**. 통합 로그인에 쓴다 | 2.0(2005-03, OASIS). 앞선 조사 oauth/facts-standards.md J |
| **XACML** | **접근통제 정책을 적고** 결정하는 틀. PEP(문지기), PDP(판단), PAP(정책 관리), PIP(정보 제공) | 3.0(OASIS). 위원회가 이름을 ACAL로 바꾸고 4.0을 만들고 있다 |

- 무엇이 다른가: SAML은 "이 사람은 이런 사람이다"를 **전하는** 것이고, XACML은 "이런 사람은 이것을 해도 된다"를 **정하는** 것이다.
- **ebXML**: 기업끼리(B2B) XML로 거래하려는 표준 묶음. 비즈니스 프로세스(BPSS), 핵심 컴포넌트(Core Components), 협업 규약의 프로파일과 합의(**CPP/CPA**), 메시지 서비스(MSH), 등록기와 저장소(**RIM/RS**)로 이루어진다. CPP는 한 기업이 할 수 있는 것을 적은 문서, CPA는 두 기업이 맺은 약속이다.
- 출처: https://www.w3.org/TR/xmldsig-core1/ , https://www.w3.org/TR/xmlenc-core1/ , https://www.w3.org/TR/xkms2/ , https://www.oasis-open.org/tc-acal/ , https://www.ebxml.org/specs/index.htm

### I-5. 무선 전자상거래: WPKI

| | PKI | WPKI(WAP-217, 2001-04-24) |
|---|---|---|
| 쓰는 곳 | 유선 인터넷 | WAP을 쓰던 옛 휴대전화 |
| 서버 인증서 | X.509 | 작은 **WTLS 인증서** |
| 클라이언트 인증서 | X.509 | X.509. 다만 기기에는 **인증서의 URL만** 저장 |
| 등록 | RA, CA | **PKI 포털**이 RA의 일을 한다 |
| 폐기 확인 | CRL, OCSP | **수명이 아주 짧은 인증서**(예: 48시간)로 대신 |
| 서명 | | WMLScript의 signText |

출처: https://www.openmobilealliance.org/tech/affiliates/wap/wap-217-wpki-20010424-a.pdf . WAP의 게이트웨이에서 WTLS와 TLS가 바뀌며 잠깐 평문이 되는 문제(WAP gap)는 48장과 함께 본다. 스마트폰은 유선과 같은 TLS와 X.509를 쓰므로 WPKI는 지금 쓰이지 않는다(추론).

---

## J. 침해사고 대응과 포렌식 (73, 74장)

### J-1. 대응의 7단계

일곱 단계의 이름과 순서는 아래 세 출처에서 같다(2026-12-22에 확인).

- 한국정보보호진흥원(지금의 KISA) 「침해사고 분석 절차 가이드」(2007.9) 2장 1절: https://t1.daumcdn.net/cfile/tistory/13554C1E49DD45F82E (블로그에 올라 있는 사본)
- 안랩 「침해사고 대응 절차」(2007-09-28, 2023-12-26 고침): https://www.ahnlab.com/ko/contents/content-center/10897 . KISA의 일곱 단계와 NIST의 네 단계를 함께 싣는다.
- 위 가이드가 참고 문헌 첫 줄에 적은 책, 맨디아 등의 Incident Response & Computer Forensics(2003) 2장: http://media.techtarget.com/searchNetworking/Downloads/IncidentResponseChapter2.pdf . 일곱 요소가 pre-incident preparation, detection of incidents, initial response, formulate response strategy, investigate the incident, reporting, resolution의 순서다.

글에 출처를 달 때는 안랩의 글을 건다. KISA에는 2010년판 「침해사고 분석절차 안내서」(제2010-8호, 2016-02-24 게시, https://www.kisa.or.kr/2060204/form?postSeq=11)가 올라 있으나 그 본문은 근거로 쓰지 않았다(O-1).

| 단계 | 하는 일 |
|---|---|
| 1. 사고 전 준비 | 대응팀과 비상 연락망, 도구와 문서 양식, 정책, 교육 훈련을 갖춘다 |
| 2. 사고 탐지 | 보안 장비의 경보, 사용자 신고, 관리자의 발견으로 이상을 알아챈다 |
| 3. 초기 대응 | 초기 조사로 정황을 기록하고 대응팀을 모으고 관련 부서에 알린다 |
| 4. 대응 전략 체계화 | 가장 알맞은 전략을 정하고 관리자의 승인을 받는다. 소송이나 수사기관과의 공조를 판단한다 |
| 5. 사고 조사 | 자료를 모으고 분석해 언제, 누가, 어떻게를 밝힌다 |
| 6. 보고서 작성 | 결정하는 사람이 이해할 수 있게 정확히 적는다 |
| 7. 해결 | 막고 되돌리고, 다시 일어나지 않게 정책과 절차를 바꾼다 |

- 헷갈리는 자리: **초기 대응(3)은 상황 파악과 소집**이고, 자료를 본격적으로 모으고 분석하는 것은 **사고 조사(5)**다. 전략(4)은 조사 앞에 온다.
- 이름이 조금 다르게 적힌 곳: 2007년 가이드의 절 제목은 4단계를 "대응 전략 수립", 7단계를 "복구 및 해결 과정"이라고 적는다. 같은 단계다.
- 2007년 가이드가 말하는 살아 있는 시스템의 자료 모으기 세 가지: 초기(Initial), 깊이 있는(In-depth), 전체(Full) Live Response.
- 보호나라의 「정보통신분야 침해사고 대응 안내서(개정본)」(2025-08-29 게시, 첨부 이름의 앞머리 261001, https://www.boho.or.kr/kr/bbs/view.do?menuNo=205021&bbsId=B0000127&nttId=72205)는 게시글의 목차로 보면 신고, 유형별 점검과 조치를 다루고 일곱 단계를 다루는 장이 없다. 본문은 받지 못했다(미확인).

### J-2. 미국 기준의 변화: SP 800-61

| | 2판(2012) | **3판(2025-04)** |
|---|---|---|
| 뼈대 | 준비 → 탐지와 분석 → 억제, 제거, 복구 → 사후 활동의 **네 단계 순환** | 네 단계 그림을 버리고 **CSF 2.0의 여섯 기능**(거버넌스, 식별, 보호, 탐지, 대응, 복구)에 맞췄다 |
| 까닭 | 사고가 드물고 끝이 있다고 보았다 | 사고가 늘 일어나므로 대응을 위험 관리 전체에 녹인다 |

앞선 조사 facts-defense.md A-3. 교재에는 네 단계가 실려 있다. 우리 시험의 "7단계"는 J-1이다.

### J-3. 법이 정한 침해사고

정보통신망법 제2조 1항 7호(법률 제21988호, 2026-10-02 시행): 다음 방법으로 정보통신망이나 관련 정보시스템을 공격해 생긴 일.

- 가. 해킹, 컴퓨터바이러스, 논리폭탄, 메일폭탄, 서비스 거부, 고출력 전자기파 등
- 나. 정상적인 보호나 인증 절차를 **우회**해 접근할 수 있게 하는 프로그램이나 기술적 장치를 설치하는 것(백도어)

신고 기한(안 때부터 24시간)과 과태료, 개인정보 유출 신고와의 차이는 facts-law.md 4.7절과 6절. 나.목을 빠뜨린 옛 정의가 교재에 남아 있다.

### J-4. 증거를 지키며 조사하기 (RFC 3227)

**휘발성 순서(먼저 사라지는 것부터 모은다)**

| 순서 | 자료 |
|---|---|
| 1 | CPU의 레지스터와 캐시 |
| 2 | 라우팅 표, ARP 캐시, 프로세스 표, 커널 통계, **메모리** |
| 3 | 임시 파일 시스템 |
| 4 | 디스크 |
| 5 | 그 시스템과 관련된 원격의 로그와 감시 자료 |
| 6 | 물리 구성과 네트워크 구성 |
| 7 | 보관 매체(백업, CD) |

하지 말 것

- 자료를 다 모으기 전에 **끄지 않는다.** 메모리가 사라지고, 끄는 스크립트를 공격자가 바꿔 두었을 수 있다.
- 그 시스템의 프로그램을 믿지 않는다. 깨끗한 매체에 담아 간 도구를 쓴다.
- 모든 파일의 접근 시각을 바꾸는 명령(tar, xcopy 같은)을 쓰지 않는다.
- 네트워크를 갑자기 떼면 이를 감지해 증거를 지우는 프로그램이 있을 수 있다.

증거의 다섯 요건(RFC 3227 2.4절): 받아들여질 수 있고(admissible), 진짜이고(authentic), 완전하고(complete), 믿을 만하고(reliable), 이해할 수 있어야(believable) 한다.

### J-5. 포렌식의 다섯 원칙

| 원칙 | 뜻 | 어기면 |
|---|---|---|
| **정당성** | 적법한 절차로 얻는다. 위법하게 얻은 증거와 거기서 나온 증거는 쓸 수 없다(독수독과) | 증거로 쓰지 못한다 |
| **무결성** | 모은 뒤 바뀌지 않았다. 해시로 보인다 | 조작을 의심받는다 |
| **연계보관성**(chain of custody) | 획득, 이송, 보관, 분석, 제출마다 **누가 언제 어디서 어떻게** 다뤘는지가 끊기지 않는다 | 바꿔치기를 의심받는다 |
| **재현성** | 같은 조건에서 다시 하면 같은 결과가 나온다 | 믿을 수 없다 |
| **신속성** | 사라지기 전에 빠르게 한다 | 휘발성 자료를 잃는다 |

- 출처: 정보보호학회논문지 30(3) 2020(https://koreascience.or.kr/article/JAKO202019163740244.pdf). 이 다섯 원칙을 정한 공식 표준은 찾지 못했다(미확인). 책에 따라 순서와 이름이 조금 다르다.

### J-6. 절차

| NIST SP 800-86 (2006) | 우리나라 TTA의 휴대전화 포렌식 지침(2007-12-26) |
|---|---|
| ① 수집(Collection): 찾고 이름 붙이고 기록하고 무결성을 지키며 얻는다 | ① 수사 준비 ② 초기 대응 ③ 증거 수집 |
| | ④ 포장, 운송, 보관(정전기 방지 봉투, 쓰기 방지) |
| ② 조사(Examination): 모은 자료에서 필요한 것을 골라낸다 | ⑤ 조사와 분석 |
| ③ 분석(Analysis): 물음에 답이 되는 사실을 끌어낸다 | |
| ④ 보고(Reporting): 한 일과 까닭과 결과를 적는다 | ⑥ 보고서 |

- 무엇이 다른가: 조사(examination)는 **골라내기**, 분석(analysis)은 **뜻을 찾기**다.
- 출처: https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-86.pdf , TTA 지침은 위의 2020년 논문이 정리한 것(원문은 보지 못했다).

### J-7. 이미징, 쓰기 방지, 해시

- **논리 백업**은 파일과 디렉터리만 베낀다. **비트 스트림 이미징**은 지운 파일의 조각이 남은 **빈 공간과 슬랙 공간까지** 그대로 뜬다. 증거로 쓸 것이면 비트 스트림으로 뜨고 원본은 봉인하고 **사본으로 분석한다**(SP 800-86 4.2절).
- **슬랙 공간**: 파일이 할당 단위를 다 채우지 못해 남은 자리. 전에 있던 자료가 남아 있을 수 있다.
- **쓰기 방지 장치**(write blocker): 저장 장치로 가는 쓰기를 막는다. 하드웨어 방식은 저장 장치와 분석 컴퓨터 사이에 끼운다. 미국 NIST가 시험 규격을 두고 제품을 시험한다(https://www.nist.gov/itl/ssd/software-quality-group/computer-forensics-tool-testing-program-cftt).
- **해시 순서**: ① 뜨기 **전에** 원본의 해시 ② 뜬 뒤 사본의 해시를 견준다 ③ 원본을 다시 해시해 뜨는 동안 바뀌지 않았음을 보인다 ④ 값을 적고 서명한다. SP 800-86(2006)은 SHA-1을 예로 들지만 지금은 SHA-256을 쓴다. SHA-1과 MD5는 서로 다른 두 파일이 같은 값을 갖게 만들 수 있다(10장).

| 이미지 형식 | 특징 |
|---|---|
| **raw(dd)** | 비트 그대로. 어디서나 읽히지만 압축도 메타데이터도 없어 해시와 정보를 따로 적어야 한다 |
| **E01(EWF)** | EnCase의 형식. 압축, 나누기, 사건 정보, 구역마다 검사값과 전체 해시를 담는다. 뒤이은 것이 Ex01, 골라 담은 파일 묶음은 L01 |
| **AFF** | 공개 형식. 압축, 메타데이터, 전자서명 |
| **AFF4** | 여러 곳에 나눠 담고 이어 붙이는 틀. zip에 담는다 |

출처: 미국 의회도서관의 형식 해설 https://www.loc.gov/preservation/digital/formats/fdd/fdd000406.shtml , fdd000408, fdd000412, fdd000413

### J-8. 윈도우에서 보는 흔적

| 흔적 | 어디에 | 알 수 있는 것 |
|---|---|---|
| **프리페치** | `C:\Windows\Prefetch\프로그램이름-해시.pf` | 그 프로그램을 **실행했다는 것**, 실행 횟수, 마지막 실행 시각(윈도우 8부터 최근 여덟 번), 함께 읽은 파일. 윈도우 10부터 압축돼 있다. 레지스트리의 EnablePrefetcher가 0이면 남지 않는다 |
| **레지스트리** 하이브 | `%SystemRoot%\System32\Config`의 SAM, SECURITY, SOFTWARE, SYSTEM과 사용자 폴더의 NTUSER.DAT | 아래 표 |
| **이벤트 로그** | `%SystemRoot%\System32\winevt\Logs\*.evtx` | 로그인, 서비스 설치, 로그 지우기 |
| **LNK**(바로가기) | 최근 문서 폴더, 바탕화면 | 가리키는 파일의 **만든, 읽은, 쓴 시각**과 크기, 볼륨의 종류와 일련번호와 이름. 원본이나 USB가 없어져도 남는다 |
| **브라우저 기록** | 크롬은 `History`(SQLite), 파이어폭스는 `places.sqlite` | 찾아간 주소와 시각과 횟수, 직접 친 횟수(typed_count), 내려받은 파일과 저장한 곳, 검색어 |
| 파일 시스템 | NTFS의 `$MFT`, `$LogFile`, `$UsnJrnl` | 파일의 네 시각, 만들고 지운 기록 |

| 레지스트리에서 볼 곳 | 알 수 있는 것 |
|---|---|
| `HKLM\...\CurrentVersion\Run`, `RunOnce`와 HKCU의 같은 자리 | 로그인할 때 자동 실행되는 것(악성코드의 단골 자리) |
| `HKCU\...\Explorer\UserAssist` | 탐색기로 실행한 프로그램과 횟수와 시각 |
| `HKCU\...\Explorer\RunMRU`, `RecentDocs`, `TypedPaths` | 실행 창에 친 명령, 최근 문서, 주소창에 친 경로 |
| `HKLM\SYSTEM\CurrentControlSet\Enum\USBSTOR` | 꽂았던 USB 저장 장치의 제조사, 모델, 일련번호 |
| `HKLM\SYSTEM\...\Session Manager\AppCompatCache` | 있었던 실행 파일의 경로(심캐시) |
| `HKLM\SYSTEM\...\Services\bam` | 사용자(SID)마다 실행한 프로그램과 시각(윈도우 10부터) |
| `HKLM\SYSTEM\...\Control\TimeZoneInformation` | 시간대. **모든 시각을 읽기 전에 먼저 본다** |

| 이벤트 ID | 뜻 | 이벤트 ID | 뜻 |
|---|---|---|---|
| 4624 / 4625 | 로그인 성공 / 실패 | 4688 | 새 프로세스 |
| 4634 | 로그오프 | 4697 | 서비스 설치 |
| 4648 | 다른 자격 증명을 적어 로그인 시도 | 4720 | 계정 만들기 |
| 4672 | 특별한 권한으로 로그인 | **1102** | **보안 로그를 지웠다** |

| 로그인 유형 | 뜻 | 로그인 유형 | 뜻 |
|---|---|---|---|
| 2 | 그 자리에서 직접 | 7 | 잠금 풀기 |
| **3** | 네트워크(공유 폴더) | 8 | 네트워크, 비밀번호가 평문으로 |
| 4 | 예약 작업(배치) | **10** | **원격 데스크톱** |
| 5 | 서비스 | 11 | 저장된 자격 증명으로 |

출처: https://github.com/libyal/libscca (프리페치), https://github.com/libyal/winreg-kb (레지스트리), https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-shllink/ (LNK), https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-hives , https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4624 , https://github.com/log2timeline/plaso (브라우저 기록의 표). NTFS의 `$` 파일은 이번에 문서를 열어 확인하지 않았다(미확인, 널리 알려진 이름).

### J-9. 분석 기법

- **타임라인 분석**: 파일의 시각(MAC: 고침, 접근, 상태 바뀜), 로그, 레지스트리를 한 줄로 세워 일의 순서를 본다. 시간대를 먼저 맞춘다(IIS 로그는 UTC).
- **파일 카빙**: 파일 시스템의 목록이 없어도 파일의 머리와 꼬리 표시(시그니처)로 빈 공간에서 되살린다(SP 800-86은 이 이름을 쓰지 않고 빈 공간과 슬랙에서 파일을 뽑아내는 일로 다룬다).
- **시그니처 분석**: 확장자와 파일 머리의 표시가 맞는지 견줘 이름을 바꾼 파일을 찾는다.
- **해시 분석**: 알려진 정상 파일을 빼고 알려진 악성 파일을 찾는다.
- 메모리 분석: 디스크에 없는 악성코드, 열린 연결, 암호 키를 찾는다. 네트워크 포렌식: 패킷과 장비의 로그로 오간 것을 되짚는다.
- 출처: NIST SP 800-86 4~6장.

### J-10. 안티 포렌식의 갈래

| 갈래 | 예 | 알아보기와 대응 |
|---|---|---|
| **파괴**(없애기) | 덮어쓰기(와이핑), 자기 소거, 로그 지우기 | 지운 프로그램의 실행 흔적(프리페치), 이벤트 1102, 다른 서버에 모아 둔 로그 |
| **은닉**(숨기기) | 암호화, 스테가노그래피, 숨은 파티션, 슬랙 공간, NTFS의 대체 데이터 스트림(ADS), 루트킷 | 켜져 있을 때 메모리에서 키 찾기, 파일 크기와 구조의 이상 찾기 |
| **원천 차단**(남기지 않기) | 메모리에서만 도는 악성코드, 휴대용 프로그램, 시크릿 모드, 로그 끄기 | 메모리 수집, 네트워크 로그 |
| **위조**(속이기) | 시각 바꾸기(타임스톰프), 확장자 바꾸기, 가짜 로그 | 여러 흔적의 시각을 서로 견주기, 시그니처 분석 |

- 해리스(2006, DFRWS)의 네 갈래(증거를 파괴, 은닉, 원천 제거, 위조)를 따랐다. 다른 분류는 스테가노그래피, 암호화, 자료 숨기기, 포렌식 도구 공격, 흔적 흐리기, 흔적 지우기의 여섯으로 나눈다(콘란 등 2016이 로저스의 분류를 넓힌 것). 두 분류를 정리한 2026년의 조사 논문 https://arxiv.org/html/2604.05770v2 에서 확인했다(해리스의 원문은 사이트가 접속을 거절해 열지 못했다).
- 디가우징(자기장으로 지우기), 와이핑(덮어쓰기), 물리적 파쇄는 정당한 매체 파기에도 쓰인다(77장).

### J-11. 디지털 증거에 관한 대법원 판례

| 판례 | 요지 |
|---|---|
| **2007도7257**(2007-12-13) | 출력한 문건을 증거로 쓰려면 원본 매체에 저장된 내용과 **동일**해야 하고, 압수할 때부터 출력할 때까지 **바뀌지 않았음(무결성)**이 보증돼야 한다. 이미지로 뜬 매체는 원본과 자료가 같다는 것도 필요하다. 쓴 컴퓨터의 기계적 정확성, 프로그램의 신뢰성, 조작한 사람의 전문성도 담보돼야 한다 |
| **2013도2511**(2013-07-26) | 원본과 사본의 **해시값이 같다는 확인서**로 증명하는 것이 원칙이다. 그것이 어려우면 과정에 참여한 수사관이나 전문가의 증언, 법원이 직접 견주는 방법으로도 증명할 수 있다. 영상녹화가 꼭 있어야 하는 것은 아니다 |
| 2017도13263(2018-02-08) | 사본이나 출력물이 사람의 손을 타지 않고 원본 그대로라는 것은 **검사가 증명**해야 한다. 증명하는 방법으로 관여한 사람의 증언, 파일이 만들어진 직후의 해시값 비교, 검증과 감정을 든다. 압수한 전자정보의 목록에는 파일의 명세가 특정돼야 한다 |
| 2015도3467(2015-08-27) | **로그 파일 사본의 일부를 간추려 새로 만든 문서**를 원본 로그의 내용을 증명하는 데 쓰려면, 바탕이 된 로그 사본과 원본 로그가 같다는 것까지 인정돼야 한다. 보고서만 남기고 로그 원본을 지우면 안 되는 까닭이다 |

출처: https://www.law.go.kr/LSW/precInfoR.do?precSeq=85459 , 170900 , 194167 , 180431 (번호만 바꾼다).

- 형사소송법(법률 제22009호, 2026-10-02 시행): 제106조 3항은 저장 매체를 압수할 때 **범위를 정해 출력하거나 복제해 받는 것이 원칙**이고, 그것이 안 될 때만 매체를 통째로 압수한다. 제313조 2항(2016 신설)은 작성자가 부인해도 디지털포렌식 자료로 진정함을 증명할 수 있게 했다.
- **새로 생긴 제215조의2**: 검사가 정보통신서비스 제공자에게 사건과 관계있는 전자정보를 지우지 말고 **60일 안에서 보전**하라고 요청할 수 있다(30일 한 번 연장). 법률 제21241호(2025-12-30 공포)로 들어왔고 부칙은 공포 후 6개월이 지난 날부터라고 정했다(2026년 7월 초). 2026-08-04에 한 번 고쳐졌다.

### J-12. 헷갈리는 짝 (이 절만)

- 이미징과 복사: 복사(copy)는 살아 있는 파일만, 이미징은 지워진 자리까지.
- 무결성과 연계보관성: 무결성은 자료가 **안 바뀌었다**는 것(해시), 연계보관성은 자료가 **누구 손에 있었나**의 기록(서명한 인수인계 서류).
- 휘발성 순서에서 메모리는 디스크보다, 디스크는 원격 로그보다 앞이다.

---

## K. 이름난 취약점 (75장)

번호, 무엇의 결함인지, 막는 법만 적는다. 자바와 역직렬화만 모은 표는 Q-8에 있다. 본문에 공격 요청이나 재현 명령을 싣지 않는다.

### K-1. 한눈에 보는 표

| 이름 | 번호 | 알려진 때 | 대상 | 무엇이 잘못됐나 | 고친 판과 막기 | KEV |
|---|---|---|---|---|---|---|
| **Heartbleed** | CVE-2014-0160 | 2014-04 | OpenSSL 1.0.1~1.0.1f | Heartbeat 요청의 길이를 확인하지 않아 메모리를 넘겨 읽는다. 개인키와 비밀번호가 샌다 | 1.0.1g. **키와 인증서를 새로 만들고** 비밀번호 변경 | 등재 |
| **Shellshock** | CVE-2014-6271, 불완전한 수정의 CVE-2014-7169 | 2014-09 | GNU Bash 4.3까지 | 환경 변수에 담긴 함수 정의의 **뒤에 붙은 글까지 실행**한다. 웹 서버의 CGI처럼 바깥 입력이 환경 변수가 되는 곳에서 원격 코드 실행 | Bash 갱신(두 번째 수정까지). CGI에서 셸을 쓰지 않는다 | 등재 |
| **EternalBlue** | CVE-2017-0144(공지 **MS17-010**, CVE-2017-0143~0148) | 2017-03 | 윈도우의 **SMBv1** 서버 | 특별히 만든 패킷을 잘못 처리해 원격 코드 실행. 워너크라이 랜섬웨어가 스스로 퍼지는 데 쓰였다 | MS17-010 패치, **SMBv1 끄기**, 445번 포트 차단 | 등재 |
| **Struts2**(S2-045) | CVE-2017-5638 | 2017-03 | Struts 2.3.5~2.3.31, 2.5~2.5.10 | 파일 올리기를 처리하는 Jakarta 파서가 오류 메시지를 만들 때 머리글의 값을 **표현식(OGNL)으로 해석**한다 | 2.3.32, 2.5.10.1 | 등재 |
| **BlueKeep** | CVE-2019-0708 | 2019-05 | 윈도우 7, 서버 2008의 원격 데스크톱 | 로그인 전에 원격 코드 실행 | 패치, RDP를 바깥에 열지 않기, NLA | 등재 |
| **Zerologon** | CVE-2020-1472 | 2020-08 | 윈도우 도메인 컨트롤러의 Netlogon | 인증 과정의 결함으로 도메인 관리자가 된다 | 패치와 보안 채널 강제 | 등재 |
| **Log4Shell** | CVE-2021-44228(이어서 45046, 45105, 44832) | 2021-12 | Apache Log4j 2 (2.0-beta9~2.14.1) | 로그에 남기는 글 속의 JNDI 표시를 해석해 바깥에서 코드를 가져온다 | 처음 2.15.0, 모두 고친 것은 **2.17.1 이상**. 바깥으로 나가는 연결 차단, SBOM으로 찾기 | 등재 |
| **Follina** | CVE-2022-30190 | 2022-06 | 윈도우의 지원 진단 도구(MSDT) | 문서가 워드에게 URL로 이 도구를 부르게 해 코드를 실행한다. 매크로가 아니라 URL로 부른다 | 패치, 문서를 제한된 보기로 | 등재 |
| **Spring4Shell** | CVE-2022-22965 | 2022-03 | Spring Framework 5.3.0~5.3.17, 5.2.19까지 | 요청의 값을 객체에 채우는 **데이터 바인딩**으로 클래스 로더에 닿는다. **JDK 9 이상, 톰캣에 WAR로 배포**했을 때 | 5.3.18, 5.2.20 | 등재 |
| **PHP CGI** | CVE-2024-4577 | 2024-06 | 윈도우의 PHP-CGI | 글자 변환 때문에 요청의 글이 실행 옵션으로 읽힌다 | 8.1.29, 8.2.20, 8.3.8, CGI를 쓰지 않기 | 등재 |
| **xz 백도어** | CVE-2024-3094 | 2024-03 | xz(liblzma) 5.6.0, 5.6.1 | 관리자로 신뢰를 쌓은 사람이 **배포 파일에 백도어를 심었다**. sshd에 영향 | 5.6.2 이상, 또는 5.6.0보다 앞 판. 공급망 공격의 대표 사례 | |
| **regreSSHion** | CVE-2024-6387 | 2024-07 | OpenSSH 8.5p1~9.7p1 | 신호 처리기의 경쟁 조건. 2006년에 고친 결함이 되살아났다 | 9.8p1 | |
| **SharePoint ToolShell** | CVE-2025-53770, 53771 | 2025-07 | 설치형 SharePoint | 역직렬화와 인증 우회. 서버의 서명 키를 훔쳐 패치 뒤에도 다시 들어온다 | 패치 + **키 교체** | 등재 |
| **React2Shell** | CVE-2025-55182 | 2025-12 | React Server Components 19.0~19.2.0(Next.js 등) | 브라우저가 보낸 직렬화 자료를 검증 없이 되살린다. 로그인 없이 코드 실행 | 19.0.1, 19.1.2, 19.2.1부터. 이어진 결함까지 고친 판은 앞선 조사 참고 | 등재 |
| **PHP2Shell** | CVE-2026-109618, 109619 | 2026-10 | PHP 8.2~8.5 | 메모리 한도를 넘겼을 때의 처리에서 메모리 손상. 로그인 없이 코드 실행 | 8.5.12, 8.4.27, 8.3.36, 8.2.35 | 등재 |
| **Java4Shell** | CVE-2026-114938 | 2026-11 | JDK 17, 21, 25, 27(x86의 AVX-512 VBMI) | Base64를 푸는 기계어 코드가 배열 밖에 쓴다 | 17.0.21.1, 21.0.13.1, 25.0.5.1, 27.0.1.1. 임시로 `-XX:-UseBASE64Intrinsics` | 2026-12-18판에 없음 |

- 출처: https://cveawg.mitre.org/api/cve/ 뒤에 번호, https://learn.microsoft.com/en-us/security-updates/securitybulletins/2017/ms17-010 , https://cwiki.apache.org/confluence/display/WW/S2-045 , https://spring.io/security/cve-2022-22965 , https://logging.apache.org/security.html , https://access.redhat.com/articles/1200223 . Log4Shell, React2Shell, SharePoint, PHP2Shell, Java4Shell, xz는 앞선 조사 security/facts-code-cloud.md 10~13장(142행 근처부터)에 자세하다.
- regreSSHion은 https://www.openssh.com/txt/release-9.8 , xz의 고친 판은 https://tukaani.org/xz-backdoor/ , 워너크라이와 MS17-010의 관계는 https://www.cisa.gov/news-events/alerts/2017/05/12/indicators-associated-wannacry-ransomware 에서 확인했다.

### K-2. 문서와 응용 프로그램의 취약점

| 번호 | 대상 | 결함 | 막기 |
|---|---|---|---|
| CVE-2017-0199 | 오피스, 워드패드 | 문서 안의 연결된 개체를 열 때 바깥의 코드를 실행 | 패치, 제한된 보기 |
| CVE-2017-11882 | 오피스의 수식 편집기 | 메모리 손상으로 코드 실행 | 패치 |
| CVE-2022-30190 | 윈도우 MSDT(Follina) | K-1 | |

두 오피스 취약점 모두 KEV에 올라 있다. 옛 취약점이 지금도 메일 첨부로 쓰인다는 예로 좋다. 문서 악성코드의 갈래(매크로, 스크립트, 개체 연결)는 26장이 갖는다. 한글(HWP) 문서의 취약점 번호는 이번에 조사하지 않았다(미확인).

### K-3. 이 표에서 배울 것

- **입력을 해석하지 말아야 할 곳에서 해석했다**: Shellshock(환경 변수), Struts2(오류 메시지), Log4Shell(로그), Spring4Shell(바인딩), React2Shell과 역직렬화. 66장의 인젝션과 뿌리가 같다.
- **메모리 경계를 확인하지 않았다**: Heartbleed(읽기), EternalBlue, BlueKeep, Java4Shell(쓰기).
- **패치만으로 끝나지 않는다**: Heartbleed와 SharePoint는 키를 바꿔야 하고, Log4Shell과 Shellshock은 첫 수정이 모자라 다시 고쳤다.
- 이름표 읽기: CVE는 취약점의 번호, MS17-010은 마이크로소프트의 **공지** 번호(지금은 이 번호를 쓰지 않는다), S2-045는 아파치 스트럿츠의 공지 번호다.

---

## L. 자바 보안 (75장)

### L-1. 자바의 보안 구조

| 층 | 하는 일 |
|---|---|
| 언어 | 형 안전성, 배열 경계 검사, 자동 메모리 관리, 접근 제한자 |
| **바이트코드 검증기** | 클래스 파일을 실행하기 전에 규칙을 지키는지 본다. 형 변환이 맞는지, 피연산자 스택이 넘치거나 비지 않는지, 접근 제한을 어기지 않는지. 컴파일러가 만든 것이라는 보장이 없기 때문이다(JVM 명세 4.10절) |
| **클래스 로더** | 클래스를 찾아 읽어 들인다. 요청을 받으면 **먼저 부모에게 맡긴다**(부모 위임). 그래서 바깥에서 온 `java.lang.String` 같은 가짜가 진짜를 대신하지 못한다. 로더가 다르면 이름이 같아도 다른 클래스다 |
| (옛) 샌드박스 = **Security Manager** | 정책 파일에 따라 파일, 네트워크 접근을 막았다. **지금은 동작하지 않는다**(L-2) |
| 모듈(9부터) | 내보내지 않은 내부 패키지를 밖에서 못 쓰게 한다 |

- 내장 클래스 로더(9부터): 부트스트랩 → 플랫폼 → 애플리케이션(시스템). 8까지는 부트스트랩 → **확장(Extension)** → 애플리케이션이었다. 교재에는 확장 로더가 나온다.
- 출처: https://docs.oracle.com/en/java/javase/25/security/java-security-overview1.html , https://docs.oracle.com/javase/specs/jvms/se25/html/jvms-4.html , https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/ClassLoader.html

### L-2. Security Manager가 없어진 과정

| JDK | 일 |
|---|---|
| 1.0 | 브라우저에서 돌던 애플릿을 가두려고 생겼다 |
| 11(2018) | 오라클 JDK에서 브라우저 플러그인과 Java Web Start가 빠졌다 |
| **17**(2021, JEP 411) | 없앨 예정으로 표시. 켜면 경고가 두 줄 나온다(직접 확인) |
| 18 | 실행 중에 설치하는 것을 기본으로 막음 |
| **24**(2025, JEP 486) | **영구히 꺼졌다.** 켜는 옵션을 주면 JVM이 오류를 내고 끝나며, `System.setSecurityManager`는 예외를 던진다 |
| 26(2026-03, JEP 504) | 애플릿 API 삭제 |
| 27(2026-09) | `SecurityManager` 클래스는 껍데기로 남아 있고 "이 기능은 더는 없다"고 적혀 있다 |

- 교재의 "자바 샌드박스는 Security Manager가 신뢰하지 않는 코드의 자원 접근을 막는다"는 **옛 구조의 설명**이다. 개념을 물으면 그대로 답하되, 지금은 컨테이너나 운영체제의 격리로 한다.
- 대신 권하는 것: 컨테이너, 하이퍼바이저, seccomp 같은 JDK 바깥의 격리(JEP 486). Tomcat 11도 Security Manager 지원을 없앴다.
- 출처: https://openjdk.org/jeps/411 , https://openjdk.org/jeps/486 , https://openjdk.org/projects/jdk/26/ , https://docs.oracle.com/en/java/javase/27/docs/api/java.base/java/lang/SecurityManager.html

### L-3. 역직렬화와 필터

- **직렬화**는 객체를 바이트로 바꾸는 것, **역직렬화**는 되살리는 것이다. 되살리는 동안 객체의 코드(`readObject` 등)가 저절로 불리므로, 공격자가 만든 바이트를 되살리면 클래스 경로에 있는 기존 클래스들을 엮어 코드가 실행될 수 있다. 우리 코드에 잘못이 없어도 라이브러리(대표가 Commons Collections)만 있으면 된다.
- 알아보기: 자바 직렬화 자료는 `AC ED 00 05`(16진수)로 시작하고, Base64로 바꾸면 `rO0AB`로 시작한다. 쿠키, 숨은 폼 값, 통신에 이런 값이 보이면 확인한다.

| 막는 법 | 뜻 |
|---|---|
| **되살리지 않는다** | 첫째. JSON처럼 자료만 담는 형식으로 바꾸고 형을 정해 둔다 |
| 서명으로 확인 | 우리가 만든 것만 되살린다 |
| **역직렬화 필터** | 되살려도 되는 클래스의 **허용 목록**과 깊이, 크기, 개수의 한도를 둔다. JEP 290(JDK 9, 나중에 8, 7, 6에도 들어감), JEP 415(JDK 17, 상황마다 다른 필터) |
| 라이브러리 갱신 | Commons Collections 3.2.2, 4.1부터 위험한 클래스의 직렬화를 막았다 |

```text
# 앱 전체에 거는 필터(JVM 옵션). 허용할 꾸러미만 적고 끝에 !* 로 나머지를 막는다. 셸에서는 작은따옴표로 감싼다
-Djdk.serialFilter=com.saessak.order.dto.*;java.base/*;maxdepth=10;maxbytes=1048576;!*
```

JDK 17에서 돌려 보니 `dto` 꾸러미의 객체와 `ArrayList`는 되살아나고, 목록에 없는 클래스는 `filter status: REJECTED` 예외가 났다. 옵션을 빼면 모두 되살아난다(직접 확인).

- **필터는 기본으로 켜져 있지 않다.** 설정하지 않으면 아무것도 막지 않는다(https://docs.oracle.com/en/java/javase/25/core/java-serialization-filters.html). 필터가 있다고 역직렬화가 안전해지는 것은 아니다. 허용한 클래스 안에도 위험한 코드가 있을 수 있다.
- 출처: https://openjdk.org/jeps/290 , https://openjdk.org/jeps/415 , https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html

### L-4. 지금의 LTS

| 판 | 나온 때 | 오라클의 일반 지원 | 연장 지원 |
|---|---|---|---|
| 8 | 2014-03 | 2022-03 | 2030-12 |
| 11 | 2018-09 | 2023-09 | 2032-01 |
| 17 | 2021-09 | **2026-09에 끝났다** | 2029-09 |
| 21 | 2023-09 | 2028-09 | 2031-09 |
| **25** | 2025-09 | 2030-09 | 2033-09 |
| 27(LTS 아님) | 2026-09-15 | 2027-03 | 없음 |
| **29**(다음 LTS) | **2027-09 예정** | 2032-09 | 2035-09 |

- 2년마다 9월에 LTS가 나온다. 오라클 JDK 21은 2026-10-20 갱신부터 무료 라이선스가 아니다. 다른 배포판(Temurin, Corretto 등)의 지원 기간은 저마다 다르다.
- 27부터 TLS 1.3에 양자내성 혼합 키 교환이 들어갔다(JEP 527).
- 출처: https://www.oracle.com/java/technologies/java-se-support-roadmap.html , https://openjdk.org/projects/jdk/27/

---

## M. 교재와 달라진 것

### M-1. 점검 항목의 번호 (2025-12-24부터)

교재와 2025년까지의 기출은 2021년 고시(제2021-103호)의 번호를 쓴다. 2021년 고시의 붙임은 상 등급만 실었다. 시험 문제에 번호만 나오는 일은 드물므로 **항목의 이름과 설정**을 외운다.

| 항목 | 2021년 고시 | 2025년 고시 |
|---|---|---|
| Anonymous FTP | U-20 | **U-35** |
| tftp, talk | U-29 | **U-44** |
| 메일 서비스 버전 | U-30 | **U-45** |
| 스팸 메일 릴레이 제한 | U-31 | **U-47** |
| 일반 사용자의 메일 서비스 실행 방지 | U-32 | **U-46** |
| DNS 보안 버전 패치 | U-33 | **U-49** |
| DNS Zone Transfer | U-34 | **U-50** |
| 웹 디렉터리 리스팅 | U-35 | **WEB-04** |
| 웹 프로세스 권한 제한 | U-36 | **WEB-09** |
| 웹 상위 디렉터리 접근 | U-37 | **WEB-06** |
| 웹 불필요한 파일 | U-38 | **WEB-07** |
| 웹 링크 사용 금지 | U-39 | **WEB-12** |
| 웹 업로드와 다운로드 제한 | U-40 | **WEB-08** |
| 웹 서비스 영역의 분리 | U-41 | WEB-11(웹 서비스 경로 설정. 짝지은 것은 추론) |
| DB 원격 접속 제한 | D-5 | **D-10** |
| DB 시스템 테이블 접근 | D-6 | **D-11** |
| 오라클 리스너 비밀번호 | D-7 | **D-12** |
| Role이 Public으로 설정되지 않게 | D-8 | **D-18** |
| OS_ROLES, REMOTE_OS_... | D-9 | **D-19** |
| DB 보안 패치 | D-10 | **D-25** |
| DB 감사 기록 | D-11 | **D-26** |
| 웹 취약점 | 28개 | **21개**(E-1) |
| 웹의 코드 SF | 세션 고정 | **SSRF** |

### M-2. 프로토콜과 표준

| 무엇 | 교재의 값 | 지금 | 바뀐 때와 출처 |
|---|---|---|---|
| DMARC의 근거 | RFC 7489 | **RFC 9989**(보고는 9990, 9991) | 2026-05 |
| DMARC의 `pct` | 적용할 비율(%) | **없어졌다.** `t=y`가 일부를 대신한다. np, psd, t가 새로 | RFC 9989 |
| DKIM의 알고리즘 | rsa-sha1, rsa-sha256 | rsa-sha1 금지, 1024비트 이상(2048 권고), Ed25519 추가 | RFC 8301, 8463 (2018) |
| PGP의 알고리즘 | IDEA, RSA, MD5 | AES, X25519와 Ed25519, SHA-256. 옛것은 만들지 않는다 | RFC 9580 (2024-07) |
| S/MIME의 알고리즘 | 3DES, RC2, SHA-1 | AES-GCM, SHA-256 | RFC 8551 (2019-04) |
| 메일 제출 포트 | 587(STARTTLS). 465는 폐지됐다 | **465(처음부터 TLS)를 권한다.** 587도 당분간 함께 | RFC 8314 (2018-01) |
| 화이트도메인 | 스팸 대책으로 등록 | **제도가 끝났다** | 2024-06-28, KISA |
| TLS 1.3의 근거 | RFC 8446 | **RFC 9846** | 2026-07 |
| TLS 1.2의 키 교환 | RSA, DHE, ECDHE | **ECDHE만.** RSA와 DHE는 금지 | RFC 10015 (2026-07) |
| TLS 1.0, 1.1 | 취약하지만 쓰이기도 함 | 금지 | RFC 8996 (2021-03) |
| HTTP 메서드 | GET~PATCH | **QUERY**가 더해졌다 | RFC 10008 (2026-06) |
| 웹 인증서 유효기간 | 1년(398일) | **200일, 2027-03-15부터 100일** | CA/B 포럼 |
| DHCPv6 | RFC 3315, 8415 | RFC 9915 | |
| SOA의 MINIMUM | 기본 TTL | **부정 응답의 캐시 시간** | RFC 2308 (1998) |
| DNSSEC의 루트 키 | KSK-2017 | **KSK-2024가 서명 중** | 2026-10-11, ICANN |
| BIND의 존 전송 기본값 | 모두 허용(any) | **모두 거부(none)** | 9.20 (2024) |

### M-3. 소프트웨어 개발과 웹

| 무엇 | 교재의 값 | 지금 | 바뀐 때와 출처 |
|---|---|---|---|
| OWASP Top 10 | 2017이나 2021 | **2025** | 2025-12. A03 공급망, A10 예외 처리가 새로, SSRF는 A01로 |
| 구현 단계 보안약점 | 47개로 적은 책이 있다 | **49개** | 고시 제2025-1호 |
| CVSS | 3.1(기본, 시간, 환경) | **4.0**(기본, 위협, 환경, 보충) | FIRST, 2023-11 |
| CWE Top 25의 상위 | XSS, SQL 삽입, CSRF 등 | 2026판: XSS, 운영체제 명령 삽입, SQL 삽입. CSRF는 44위 | 2026-12-16 |
| Apache의 접근 제어 | Order, Allow, Deny | **Require** | 2.4 (2012) |
| LimitRequestBody의 기본값 | 0(제한 없음) | 1GB | 2.4.54 |
| PHP의 register_globals, safe_mode | 끄라고 권고 | **없어졌다** | PHP 5.4 (2012) |
| 자바의 Security Manager | 샌드박스의 핵심 | **영구히 꺼졌다** | JDK 24 (2025) |
| 자바의 클래스 로더 | 부트스트랩, 확장, 애플리케이션 | 부트스트랩, **플랫폼**, 애플리케이션 | JDK 9 (2017) |
| ModSecurity를 관리하는 곳 | Trustwave | **OWASP** | 2024 |

### M-4. 데이터베이스, 결제, 대응

| 무엇 | 교재의 값 | 지금 | 바뀐 때와 출처 |
|---|---|---|---|
| 오라클의 감사 | `AUDIT_TRAIL` 매개변수 | **통합 감사(Unified Auditing).** 옛 방식은 26ai부터 지원이 끝났고 새로 설정할 수 없다 | Oracle AI Database 26ai |
| 오라클 리스너 비밀번호 | 설정하라 | 기능이 없어졌다(로컬 운영체제 인증) | 12c R2 |
| 신용카드 보안 표준 | PCI DSS 3.2.1 | **4.0.1** | 2024~2025 |
| 침해사고의 법적 정의 | 해킹, 바이러스, 서비스 거부 등 | **인증을 우회하는 프로그램이나 장치의 설치**(백도어)까지 | 정보통신망법 제2조 |
| NIST의 사고 대응 | 준비, 탐지와 분석, 억제와 제거와 복구, 사후 활동 | CSF 2.0의 여섯 기능 | SP 800-61r3 (2025-04) |
| 서버의 보전 | | 검사가 60일 안에서 전자정보의 **보전을 요청**할 수 있다 | 형사소송법 제215조의2 (2026) |

### M-5. 2027년에 바뀌는 것 (시험 기간 안에 옛 값이 된다)

| 날짜 | 일 | 장 |
|---|---|---|
| 2026-12-31 | PHP 8.2의 보안 지원 끝. 8.4의 일반 지원 끝 | 65, Q-4 |
| 2027-01-11 | 루트의 옛 키(KSK-2017)에 폐기 표시 | 70 |
| 2027-03-09 | JDK 28 | 75 |
| **2027-03-15** | 새 웹 인증서의 유효기간이 최장 **100일** | 64 |
| 2027-03-22 | 루트의 옛 키 제거 | 70 |
| **2027-03-31** | **Tomcat 9.0 지원 끝** | 65 |
| 2027년 3분기 | OWASP CRS 4.25 LTS의 보안 지원 끝 | 새 장 |
| 2027-09 | 다음 자바 LTS인 JDK 29 | 75 |
| 때가 정해지지 않음 | SMTP(5321)와 메일 형식(5322)과 쿠키(6265)의 새 RFC, BIND 9.22, PCI DSS의 다음 판, 3-D Secure 2.4 | 62, 64, 70, 72 |

---

## N. 흔히 잘못 알려진 것과 헷갈리는 짝

### N-1. 흔히 잘못 알려진 것

| 잘못 알려진 말 | 바른 말 |
|---|---|
| SFTP는 FTP를 암호화한 것이다 | SSH의 파일 전송이다. FTP에 TLS를 입힌 것은 FTPS다 |
| 능동 모드는 클라이언트가 데이터 연결을 건다 | **서버**가 건다. "능동"은 서버를 두고 하는 말이다 |
| xferlog의 o는 올리기다 | outgoing, 곧 서버에서 나가는 **내려받기**다 |
| DNS는 UDP만 쓴다 | TCP도 필수다. 존 전송(AXFR)은 TCP만 쓴다 |
| DNSSEC이 DNS 질의를 암호화한다 | 서명만 한다. 숨기는 것은 DoT, DoH |
| Heartbleed는 TLS 프로토콜의 결함이다 | OpenSSL의 구현 실수다 |
| CRIME과 BREACH는 같다 | CRIME은 TLS의 압축, BREACH는 HTTP 본문의 압축이다 |
| HTTPS면 안전한 사이트다 | 통신이 암호화될 뿐이다. 피싱 사이트도 인증서를 받는다 |
| ServerTokens를 Prod로 하면 서버 이름이 사라진다 | "Apache"는 남는다 |
| `<Limit>`로 TRACE를 막는다 | 문법 오류다. `TraceEnable off` |
| `<LimitExcept GET POST>`에 `Require all denied`만 넣으면 나머지 메서드가 막힌다 | 바깥에 `Require all granted`가 있으면 막히지 않는다(D-1에서 직접 확인) |
| Prepared Statement를 쓰면 언제나 안전하다 | 값만 그렇다. 표 이름이나 정렬 순서를 문자열로 이어 붙이면 뚫린다 |
| CSRF 토큰이 있으면 XSS가 있어도 괜찮다 | XSS가 있으면 토큰을 읽어 낸다 |
| 웹 방화벽을 놓으면 코드를 안 고쳐도 된다 | 시간을 벌어 줄 뿐이다(가상 패치) |
| TDE를 켜면 DB 관리자도 못 본다 | 권한이 있으면 풀려 보인다. 디스크를 훔친 사람에게만 막힌다 |
| SET은 지금 온라인 결제의 표준이다 | 퍼지지 못했다. 지금은 TLS와 3-D Secure 2와 토큰화 |
| 포렌식에서는 먼저 전원을 끈다 | 메모리부터 모은다. 끄면 사라진다 |
| 자바 앱은 샌드박스 안에서 돈다 | 서버 앱에는 켜져 있지 않았고, 24부터는 켤 수도 없다 |
| CVSS가 높은 것부터 고친다 | 악용되고 있는지(KEV), 악용될 확률(EPSS), 우리 환경을 함께 본다 |

### N-2. 헷갈리는 짝

| 짝 | 무엇이 다른가 |
|---|---|
| ftpusers / user_list | 언제나 거부(PAM) / 설정에 따라 거부나 허용(vsftpd) |
| FTPS 명시적 / 암시적 | 21번에서 AUTH TLS로 전환 / 990번에서 처음부터 TLS |
| POP3 / IMAP | 내려받아 지운다 / 서버에 두고 맞춘다 |
| PGP / S/MIME | 서로 보증(신뢰망) / 인증기관이 보증 |
| SPF / DKIM / DMARC | 보낸 서버의 IP / 서명 / 둘과 From을 맞춰 보고 처리 방침을 정한다 |
| quarantine / reject | 받되 의심 / 받지 않는다 |
| sendmail의 OK / RELAY | 받기만 허락 / 중계까지 허락 |
| REJECT / DISCARD | 거절을 알린다 / 말없이 버린다 |
| 401 / 403 | 누구인지 모른다 / 알지만 권한이 없다 |
| 인덱싱 / 경로 조작 | 목록이 보인다(DI) / 다른 폴더의 파일을 꺼낸다(FD) |
| 저장형 XSS / 반사형 XSS | 서버에 남는다 / 링크의 값이 되돌아온다 |
| XSS / CSRF | 사용자의 브라우저에서 스크립트가 돈다 / 사용자의 이름으로 요청이 나간다 |
| CSRF / SSRF | 요청을 보내는 것이 사용자의 브라우저 / **서버** |
| 세션 하이재킹 / 세션 고정 | 이미 있는 세션을 훔친다 / 내가 정한 세션을 쓰게 한다 |
| SAST / DAST | 코드를 안에서 / 돌아가는 앱을 밖에서 |
| CWE / CVE | 약점의 종류 / 제품의 취약점 하나 |
| 재귀 질의 / 반복 질의 | 끝까지 찾아 달라 / 아는 만큼만 |
| AXFR / IXFR | 통째 / 바뀐 만큼 |
| DS / DNSKEY | 상위 구역에 두는 지문 / 자기 구역의 공개키 |
| NSEC / NSEC3 | 다음 이름을 그대로 보인다 / 해시로 보인다 |
| 집성 / 추론 | 모아서 비밀이 된다 / 짐작해서 비밀을 안다 |
| API / 플러그인 / TDE | 앱에서 / DB에 얹은 모듈에서 / DB 엔진에서 |
| GRANT OPTION / ADMIN OPTION | 객체 권한을 남에게 줄 권한(거두면 줄줄이 사라진다) / 시스템 권한과 역할을 줄 권한(줄줄이 사라지지 않는다) |
| SAML / XACML | 누구인지 전한다 / 해도 되는지 정한다 |
| CPP / CPA | 한 회사가 할 수 있는 것 / 두 회사의 약속 |
| 초기 대응 / 사고 조사 | 상황 파악과 소집 / 자료 수집과 분석 |
| 무결성 / 연계보관성 | 안 바뀌었다(해시) / 누구 손에 있었나(인수인계 기록) |
| 논리 백업 / 비트 스트림 이미징 | 파일만 / 지워진 자리와 슬랙까지 |
| 직렬화 필터 / Security Manager | 되살릴 클래스를 고른다(지금도 쓴다) / 자원 접근을 막았다(없어졌다) |

---

## O. 미확인과 불일치

### O-1. 자료를 얻은 길에 대해 밝혀 둘 것

1. **꾸민 요청으로 받은 자료를 다시 확인했다(2026-12-22).** 조사 초반에 curl 명령 161개 가운데 57개를 브라우저인 것처럼 꾸며 약 50곳에 보냈다. 기본 요청을 거절한(HTTP 400) 뒤에 꾸며 받은 곳은 www.kisa.or.kr이고, 이것은 공통 지시의 "거절하는 사이트는 우회하지 않는다"에 어긋난 일이다. 나머지는 처음부터 꾸며 보낸 것이다. 이제는 꾸며 보내지 않는다.
   - KISA와 보호나라: 게시물의 제목과 게시일, 화이트도메인 종료 공지(B-6)는 WebFetch로 열어 확인했다. J-1은 근거를 위의 세 출처로 바꿨다. 꾸며 받은 안내서 두 건(2010년 침해사고 분석 절차, 2021년 소프트웨어 개발보안)의 본문에만 기댄 사실은 없다. www.kisa.or.kr의 robots.txt는 403이 돌아와 읽지 못했다.
   - 나머지: 꾸민 요청이 갔던 곳 가운데 이 파일이 인용하는 주소 65개를 기본 요청으로 다시 열어 64개가 열렸다. 거절한 하나(techcommunity.microsoft.com, 403)와 기본 요청에 응답이 없던 koreascience의 논문 세 편은 WebFetch로 열었다. 새로 받은 PDF 아홉 건(논문 셋, 개인정보위 안내서 둘, 고시 별표 3, SP 800-86, SET, WPKI)은 먼저 받은 것과 해시가 같고, 고시 제2025-1호와 법률 세 건과 판례 네 건은 글이 같다.
2. **KISA 2026 상세가이드의 첫머리에는 교육기관 등에서 교육 자료로 쓰는 것을 권하지 않는다고 적혀 있다.** 그래서 이 파일은 고시에 있는 항목의 번호와 이름, 설정의 값만 옮겼다. 글에서도 가이드의 문장과 그림과 점검 스크립트를 옮기지 않는다. 근거로는 고시(law.go.kr)를 앞세운다.
3. 접속을 거절해 열지 않은 곳: cisco.com, dev.mysql.com, iso.org, projects.webappsec.org, arubanetworking.hpe.com(403), 해리스 논문의 dfrws.org(403). 다른 출처로 대신했다. koreascience는 조사 뒤쪽에서 응답하지 않아 한국어 안티 포렌식 논문과 전자화폐 논문을 읽지 못했다.

### O-2. 미확인

| 무엇 | 까닭 |
|---|---|
| Inflex의 지금 상태 | 공식 페이지가 없다. 교재의 이름만 |
| KISA RBL이 끝났는지 | 공지를 찾지 못했다 |
| 「정보통신분야 침해사고 대응 안내서(개정본)」의 본문 | 보호나라의 게시글에서 목차까지만 보았다(J-1) |
| 2010년판 「침해사고 분석절차 안내서」의 본문 | 꾸민 요청으로 받은 사본밖에 없어 근거로 쓰지 않았다. 일곱 단계는 2007년판으로 확인했다(J-1) |
| 포렌식 다섯 원칙의 공식 근거 | 논문에서만 확인. 법령이나 표준은 찾지 못했다 |
| TTA 포렌식 지침의 원문, 경찰청과 대검의 디지털 증거 규정 | 원문을 찾지 못했다(대검 예규 제1449호가 2024-10-01 시행이라는 것은 2차 자료) |
| 구현 단계 약점의 옛 개수(47) | 옛 고시를 열지 못했다 |
| 전자화폐 조건의 한국어 이름 | 뜻은 원 논문에서, 한국어 이름은 널리 쓰이는 말을 썼다 |
| NTFS의 `$MFT`, `$LogFile`, `$UsnJrnl` | 이번에 문서를 열지 않았다 |
| 한글(HWP) 문서의 취약점 번호 | 조사하지 않았다 |
| 3-D Secure라는 이름의 뜻 | 규격 원문에서 확인하지 못했다 |
| MySQL의 공식 문서 | 사이트가 거절해 MariaDB의 문서로 대신했다. 두 제품의 감사 기능은 다르다(Q-7) |

### O-3. 불일치

| 무엇 | 한쪽 | 다른 쪽 | 글에서는 |
|---|---|---|---|
| ftpusers와 user_list | 가이드: 둘 중 하나만 쓴다 | 패키지: 둘 다 본다 | 실제 동작대로 쓰고 가이드의 말도 밝힌다 |
| sendmail goaway | 가이드: nobodyreturn 포함 | 공식 설명서: 제외 | 공식 설명서 |
| ServerTokens의 기본값과 자리 | 가이드: OS, Directory 안 | 공식: Full, 서버 설정만 | 공식 |
| nginx 설정 예 | 가이드: `<Directory />` | nginx에 없는 문법 | `location` |
| WEB-12 Tomcat | 가이드: allowLiking | 공식: allowLinking | 공식 |
| D-23 xp_cmdshell 끄는 값 | 가이드의 예: 1 | 마이크로소프트: 0 | 0 |
| 안전한 알고리즘에 3DES | 가이드의 쿠키 변조 항목: 넣음 | 개인정보위 안내서(2026.11): 쓰지 말 것 | 쓰지 않는다 |
| vsftpd의 ssl_tlsv1 기본값 | 누리집 설명서: YES | 3.0.4 뒤의 소스: NO | NO |
| 스니핑 방식의 차단 | 논문 하나: 못 한다 | 다른 논문: 세션을 끊어 막는다 | 감사 중심이라고 쓴다 |
| 마이크로소프트의 대량 발송 처리 | 거절(550 5.7.515) | 같은 글의 옛 문장: 먼저 스팸함 | 거절 |
| CRS의 편집증 수준 변수 | 설명 쪽: tx.paranoia_level | 4.x의 설정 파일: tx.blocking_paranoia_level | 설정 파일 |

---

## P. 글을 올리기 직전에 다시 볼 것

1. TLS 공격과 이름난 취약점의 KEV 등재 여부: https://www.cisa.gov/known-exploited-vulnerabilities-catalog . 특히 Java4Shell.
2. 소프트웨어의 판: Apache(2.4.72), nginx(1.30.9), Tomcat(11.0.30), BIND(9.20.32), vsftpd(3.0.5), ProFTPD(1.3.9g), sendmail(8.18.2), Postfix(3.11.8), PHP(8.6), ModSecurity(2.9.17, 3.0.19), CRS(4.31.0). 본문에는 판 번호를 되도록 적지 않고, 적으면 날짜를 붙인다.
3. RFC 번호가 새로 붙었는지: rfc5321bis, rfc5322bis, rfc6265bis(https://www.rfc-editor.org/current_queue.php).
4. 루트 키: 2027-01-11과 03-22가 예정대로 지나갔는지(https://www.icann.org/resources/pages/ksk-rollover).
5. OWASP API Security Top 10의 다음 판, PCI DSS의 다음 판, 3-D Secure 2.4.
6. KISA: 침해사고 대응 안내서의 개정본, 소프트웨어 개발보안 가이드의 새 판, 상세가이드의 정정 게시.
7. 고시 제2025-62호와 제2025-1호가 바뀌었는지(law.go.kr).
8. 구글, 야후, 마이크로소프트의 발송자 요건.

---

## Q. 더 필요한 사실 (목차 리뷰 뒤에 더한 것)

실기에서 읽고 쓰는 것을 염두에 두고 설정 줄과 로그 줄을 실제 모양으로 적었다. 값은 모두 새로 지은 것이다. 직접 돌려 보거나 문법을 검사한 것은 그렇게 적었고, 적지 않은 것은 공식 문서와 소스의 형식을 따랐을 뿐 돌려 보지 않았다.

### Q-1. API 보안 (새 장)

**자원과 메서드와 상태 번호**

REST는 자원을 주소로, 할 일을 메서드로 나타낸다. 주소에는 이름(명사)을 쓰고 동사를 넣지 않는다.

| 하려는 일 | 요청 | 잘됐을 때 | 같은 요청을 두 번 하면 |
|---|---|---|---|
| 목록 보기 | `GET /v1/orders` | 200 | 같다 |
| 하나 보기 | `GET /v1/orders/1042` | 200 | 같다 |
| 만들기 | `POST /v1/orders` | **201**과 `Location` | **둘이 생긴다** |
| 통째로 바꾸기 | `PUT /v1/orders/1042` | 200이나 204(없어서 만들었으면 201) | 같다 |
| 일부 바꾸기 | `PATCH /v1/orders/1042` | 200이나 204 | 다를 수 있다 |
| 지우기 | `DELETE /v1/orders/1042` | 204(200, 202도 된다) | 같다(두 번째는 404여도 결과는 같다) |

| 잘못됐을 때 | 쓰는 때 | 함께 보내는 것 |
|---|---|---|
| 400 | 요청의 모양이 틀렸다 | |
| **401** | 토큰이 없거나 만료됐거나 틀렸다 | `WWW-Authenticate`(꼭) |
| **403** | 누구인지는 알지만 권한이 없다 | |
| 404 | 없다. 남의 자료라는 사실을 숨기려고 403 대신 쓰기도 한다 | |
| 405 | 그 주소에 못 쓰는 메서드 | `Allow`(꼭) |
| 413 / 415 | 본문이 너무 크다 / 받지 않는 형식 | |
| **429** | 너무 잦다 | `Retry-After`(있으면 좋다) |
| 500 | 서버의 잘못. 본문에 스택을 싣지 않는다 | |

**토큰을 싣는 머리글**

```text
GET /v1/orders/1042 HTTP/1.1
Host: api.saessak.example
Authorization: Bearer (액세스 토큰)

HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer realm="saessak", error="invalid_token", error_description="The access token expired"
```

- `Bearer`는 "가진 사람이 임자"라는 뜻이다. 훔친 사람도 쓸 수 있으므로 TLS와 짧은 만료가 필요하다. 오류의 이름은 `invalid_request`(400), `invalid_token`(401), `insufficient_scope`(403)다(RFC 6750).
- **토큰을 주소에 싣지 않는다**(`?access_token=...`). 접근 로그와 브라우저 기록과 Referer에 남는다. OAuth 보안 권고(RFC 9700, 2025-01)가 금지했다.
- API 키는 **어느 프로그램인지**를, 토큰은 **어느 사용자인지**를 말한다. API 키만으로 중요한 자료를 지키지 않는다. 키를 싣는 머리글의 이름은 표준이 없고 `X-API-Key`를 많이 쓴다.
- JWT를 받는 쪽이 볼 것: 서명(쓸 알고리즘은 **서버의 설정에서** 정하고 토큰의 머리글을 믿지 않는다. `alg: none` 거절), 발급자(iss), 받는 곳(aud), 만료(exp).

**OWASP API Security Top 10 (2023년 판. 2026-12-22에도 최신)**

| 번호 | 이름 | 한 줄 뜻 | 막기 |
|---|---|---|---|
| **API1** | Broken Object Level Authorization(객체 수준 인가 실패, BOLA) | 주소의 번호만 바꾸면 **남의 자료**가 열린다 | 요청마다 "이 객체의 주인인가"를 서버에서 확인. 짐작하기 어려운 번호는 보조 |
| API2 | Broken Authentication(인증 실패) | 대입 시도를 막지 않거나 토큰 검사가 허술하다 | 시도 제한, 다중 인증, 토큰 검증, 비밀번호 찾기도 로그인처럼 지키기 |
| API3 | Broken Object Property Level Authorization(객체 속성 수준 인가 실패) | 응답에 **보이면 안 되는 칸**이 섞이거나, **바꾸면 안 되는 칸**을 받아 저장한다 | 내보낼 칸과 받을 칸을 하나씩 정한다. 2019년 판의 과도한 데이터 노출과 대량 할당(Mass Assignment)을 합친 것이다 |
| API4 | Unrestricted Resource Consumption(자원 소비 제한 없음) | 횟수, 크기, 개수의 제한이 없어 서버가 멈추거나 요금이 치솟는다 | 속도 제한, 본문 크기, 한 쪽의 개수, 시간 제한 |
| API5 | Broken Function Level Authorization(기능 수준 인가 실패) | 일반 사용자가 **관리자 기능**을 부른다. GET을 DELETE로 바꾸기도 한다 | 기본은 거절, 역할마다 부를 수 있는 기능을 정한다 |
| API6 | Unrestricted Access to Sensitive Business Flows(민감한 업무 흐름의 무제한 접근) | 표 사재기, 예약 독점, 광고 도배처럼 **정상 기능을 자동으로** 되풀이한다 | 사람인지 확인, 업무 규칙으로 제한 |
| API7 | Server Side Request Forgery(SSRF) | 사용자가 준 주소로 서버가 대신 요청한다 | 갈 수 있는 곳의 허용 목록, 리다이렉트 끄기 |
| API8 | Security Misconfiguration(보안 설정 오류) | 패치 누락, 필요 없는 메서드, CORS, 자세한 오류 메시지 | 설정의 표준화와 자동 점검 |
| API9 | Improper Inventory Management(부실한 목록 관리) | **옛 판(v1)이나 시험용 서버**가 잊힌 채 열려 있다 | API와 판과 환경의 목록, 옛 판을 끄는 날 정하기 |
| API10 | Unsafe Consumption of APIs(안전하지 않은 API 사용) | **남의 API가 준 값**을 믿고 검사하지 않는다 | 사용자의 입력처럼 검증, 암호화, 시간 제한 |

- 외우는 요령: 열 가지 가운데 **셋(API1, API3, API5)이 인가**다. 객체(누구의 것), 속성(어느 칸), 기능(어떤 일)로 깊이가 다르다.
- 출처: https://owasp.org/API-Security/editions/2023/en/0x11-t10/

**게이트웨이에서 볼 설정** (NIST SP 800-228, 2025-06, 2026-03 갱신판의 권고 번호)

| 설정 | 볼 것 |
|---|---|
| 순서 | **인증 → 인가 → 값 검증** 순으로 한다. 거꾸로 하면 로그인하지 않은 사람에게 오류로 구조를 알려 준다(REC-API-14) |
| 인증 | 모든 API에 인증이 걸려 있나. 프로그램과 사용자를 따로 확인하나(REC-API-11) |
| 속도 제한 | **사용자나 IP마다**, 짧은 구간(1분, 5분)으로 센다. 전체 합계의 제한은 한 사람이 모두를 막을 수 있다. 한 달 사용량(quota)과는 다른 것이다(REC-API-15, 16) |
| 동시 요청 | 동시에 처리하는 수의 한도(REC-API-16-6) |
| 크기와 시간 | 요청과 응답의 최대 크기, 모든 요청의 시간 제한, 한 쪽에 담는 개수의 상한(REC-API-15) |
| 암호화 | 바깥뿐 아니라 안쪽 통신도 TLS(REC-API-9) |
| 로그 | 누가, 무엇을, 어디서. 정책마다 허용과 거절의 수. 토큰과 비밀번호는 남기지 않는다(REC-API-18) |

출처: https://csrc.nist.gov/pubs/sp/800/228/upd1/final

```nginx
# http 블록: 무엇을 기준으로, 얼마나 셀지 정한다
limit_req_zone  $binary_remote_addr zone=api_req:10m  rate=10r/s;
limit_conn_zone $binary_remote_addr zone=api_conn:10m;

server {
    listen 443 ssl;                      # 인증서 줄(ssl_certificate)은 줄였다
    server_name api.saessak.example;

    location /v1/ {
        limit_req  zone=api_req burst=20 nodelay;
        limit_conn api_conn 10;
        limit_req_status  429;
        limit_conn_status 429;
        client_max_body_size 1m;
        proxy_pass http://192.168.10.10:8080;
    }
}
```

| 줄 | 뜻 |
|---|---|
| `limit_req_zone $binary_remote_addr zone=api_req:10m rate=10r/s` | 클라이언트 IP마다 1초에 10번. 세는 자리(공유 메모리) 10MB, 이름 api_req |
| `burst=20` | 넘친 요청을 20개까지 봐준다. 이것까지 넘으면 거절. 기본은 0 |
| `nodelay` | 봐주는 요청을 늦추지 않고 바로 처리한다. 없으면 줄을 세워 1초에 10번 속도로 처리한다 |
| `limit_conn api_conn 10` | IP마다 동시에 10개. HTTP/2와 HTTP/3에서는 동시 요청 하나하나를 연결 하나로 센다 |
| `limit_req_status 429` | 거절할 때의 번호. **적지 않으면 503**이라 서버 고장으로 보인다 |

- `limit_req`는 **빠르기**(새는 양동이 방식), `limit_conn`은 **동시에 몇 개**를 막는다. 앞에 프록시가 있으면 모두 같은 IP로 보이므로 기준 값을 바꿔야 한다.
- 출처: https://nginx.org/en/docs/http/ngx_http_limit_req_module.html , https://nginx.org/en/docs/http/ngx_http_limit_conn_module.html . 이 설정은 nginx로 돌려 보지 않았다.

거절되면 오류 로그에 이렇게 남는다(형식은 nginx 소스로 확인).

```text
2026/12/22 10:15:07 [error] 2211#2211: *381 limiting requests, excess: 20.480 by zone "api_req", client: 198.51.100.23, server: api.saessak.example, request: "GET /v1/orders/1042 HTTP/1.1", host: "api.saessak.example"
2026/12/22 10:15:09 [error] 2211#2211: *402 limiting connections by zone "api_conn", client: 198.51.100.23, server: api.saessak.example, request: "POST /v1/login HTTP/1.1", host: "api.saessak.example"
```

**API 접근 로그에서 볼 것**

```text
198.51.100.23 - minji [22/Dec/2026:10:15:02 +0900] "GET /v1/orders/1041 HTTP/1.1" 200 512 "-" "app/2.1"
198.51.100.23 - minji [22/Dec/2026:10:15:02 +0900] "GET /v1/orders/1042 HTTP/1.1" 200 498 "-" "app/2.1"
198.51.100.23 - minji [22/Dec/2026:10:15:03 +0900] "GET /v1/orders/1043 HTTP/1.1" 200 505 "-" "app/2.1"
```

| 보이는 것 | 의심 | 확인할 것 |
|---|---|---|
| 한 사용자가 번호를 하나씩 올리며 계속 200(위의 예) | API1 객체 수준 인가 실패 | 그 주문들이 모두 이 사용자의 것인가 |
| `POST /v1/login`의 401이 몰리다가 200 하나 | 비밀번호 대입 성공 | 그 뒤의 활동 |
| 일반 사용자의 `DELETE`나 `/admin`이 200 | API5 기능 수준 인가 실패 | 역할 확인이 있나 |
| 문서에 없는 `/v0/`, `/internal/`이 200 | API9 잊힌 API | 목록에 있나, 끌 수 있나 |
| 여러 주소의 404가 잇따름 | 숨은 API 찾기 | 뒤이은 200 |
| 429가 급증 | 속도 제한이 일하고 있다 | 정상 사용자가 막히지 않나 |
| 평소보다 큰 응답 바이트 | 대량 조회 | 한 쪽의 개수 제한 |

사용자 이름이 로그에 남으려면 게이트웨이나 앱이 토큰에서 꺼내 기록해야 한다. 결합 로그의 셋째 칸은 HTTP 기본 인증의 사용자라서 토큰 방식에서는 보통 `-`다.

### Q-2. 웹 방화벽 (새 장)

네트워크 방화벽은 주소와 포트를 보고, 웹 방화벽(WAF)은 **HTTP의 내용**(주소, 머리글, 쿠키, 본문)을 본다. TLS를 풀 수 있는 자리에 놓아야 내용을 본다.

**놓는 자리**

| 방식 | 놓는 법 | 막을 수 있나 | 좋은 점과 나쁜 점 |
|---|---|---|---|
| **리버스 프록시** | 사용자는 웹 방화벽에 붙고, 웹 방화벽이 서버에 새로 붙는다 | 확실히 막는다. 응답도 고칠 수 있다 | 기능이 가장 많다. 서버에는 방화벽의 IP가 보이므로 `X-Forwarded-For`가 필요하고 DNS나 주소를 바꿔야 한다. 서면 서비스도 선다 |
| **인라인**(투명, 브리지) | 선 중간에 끼우고 주소는 그대로 | 막는다 | 주소를 안 바꿔도 되고 서버가 진짜 IP를 본다. 할 수 있는 기능이 프록시보다 적다 |
| **미러**(오프라인, SPAN) | 스위치가 복사해 준 통신을 본다 | **보장하지 못한다.** 연결을 끊는 패킷(RST)을 보내 볼 뿐이다 | 서비스에 영향이 없다. 처음 들일 때 배우고 살피는 데 쓴다 |
| 서버 내장형 | 웹 서버의 모듈(ModSecurity) | 막는다 | 장비가 필요 없고 TLS가 풀린 뒤를 본다. 서버마다 설치하고 서버의 자원을 쓴다 |
| **클라우드형** | DNS나 CDN, 로드 밸런서에서 거른다(AWS WAF는 CloudFront, ALB, API Gateway에 붙는다) | 막는다 | 장비가 없고 DDoS 방어와 함께 쓴다. 원래 서버의 주소가 새면 우회되므로 서버가 WAF에서 온 것만 받게 한다 |

출처: https://docs.fortinet.com/document/fortiweb/7.4.13/administration-guide/1017353/planning-the-network-topology (제조사 하나의 구분이지만 네 가지 방식의 차이가 분명하다), https://modsecurity.org/docs/1-introduction/index.html , https://docs.aws.amazon.com/waf/latest/developerguide/what-is-aws-waf.html

**두 가지 모델과 두 가지 모드**

| | 부정 모델(negative, 차단 목록) | 긍정 모델(positive, 허용 목록) |
|---|---|---|
| 규칙 | 나쁜 모양을 적어 두고 막는다 | **옳은 모양만** 적어 두고 나머지를 모두 막는다 |
| 좋은 점 | 바로 쓸 수 있다 | 처음 보는 공격도 막는다 |
| 나쁜 점 | 모르는 공격과 변형을 놓친다 | 앱을 잘 알아야 하고 앱이 바뀔 때마다 고친다 |
| 알맞은 곳 | 일반 사이트 | 자주 바뀌지 않는 중요한 화면, API |

- **탐지 모드**(DetectionOnly)는 기록만 하고, **차단 모드**(On)는 막는다. 들이는 순서: 탐지로 켠다 → 로그로 오탐을 찾는다 → 예외를 만든다 → 차단으로 바꾼다 → 앱을 고칠 때마다 되풀이한다.
- 웹 방화벽은 **가상 패치**에 좋다. 코드를 고칠 시간을 벌어 준다. 코드를 고치는 일을 대신하지는 못한다.

**ModSecurity 규칙 한 줄 읽기**

```apache
SecRuleEngine DetectionOnly
SecRequestBodyAccess On

SecRule ARGS:order_id "!@rx ^[0-9]{1,10}$" \
    "id:10001,phase:2,t:none,deny,status:403,log,msg:'order_id is not a number'"
```

`SecRule 변수 "연산자" "동작"`의 세 토막이다. 위의 규칙은 "order_id가 1~10자리 숫자가 **아니면** 403으로 막고 기록하라"는 긍정 모델이다.

| 토막 | 예 | 뜻과 다른 값 |
|---|---|---|
| **변수**(어디를 볼까) | `ARGS:order_id` | 이름이 order_id인 값. `ARGS` 모든 값, `REQUEST_URI`, `REQUEST_HEADERS:User-Agent`, `REQUEST_COOKIES`, `REQUEST_BODY`, `FILES_NAMES`, `REMOTE_ADDR`. 앞에 `&`를 붙이면 개수, `!`를 붙이면 뺀다 |
| **연산자**(어떤 모양인가) | `!@rx ^[0-9]{1,10}$` | `@rx` 정규식(생략하면 이것), `@contains` 포함, `@beginsWith` 시작, `@streq` 같음, `@pm` 여러 낱말, `@ipMatch` 주소, `@gt` 크다, `@detectSQLi`와 `@detectXSS` 전용 검사기. 맨 앞의 `!`는 뒤집기 |
| **동작**(어떻게 할까) | `id:10001` | 규칙 번호. 1~99999가 우리가 쓰는 구간 |
| | `phase:2` | 보는 때. **1 요청 머리글, 2 요청 본문, 3 응답 머리글, 4 응답 본문, 5 기록** |
| | `t:none` | 견주기 전의 변환. `t:lowercase`, `t:urlDecodeUni`, `t:htmlEntityDecode` |
| | `deny`, `status:403` | 막고 403을 준다. 다른 값: `pass`(지나가되 기록), `block`(기본 동작을 따름), `drop`(연결 끊기), `redirect`, `allow` |
| | `log`, `msg:'...'` | 오류 로그에 남기고 설명을 붙인다. `nolog`, `auditlog`, `severity`, `tag`, `chain`(다음 규칙과 그리고로 잇기) |

| `SecRuleEngine`의 값 | 뜻 |
|---|---|
| **On** | 규칙을 돌리고 막는다 |
| **Off** | 규칙을 돌리지 않는다 |
| **DetectionOnly** | 돌리고 기록하지만 **막는 동작은 하지 않는다** |

- 적지 않았을 때: 2.x는 Off, 3.x는 막지 않고 기록만 한다. 배포되는 추천 설정은 DetectionOnly다. **깔기만 하고 이 값을 바꾸지 않으면 막지 않는다.**
- `phase`를 적지 않으면 2.x는 2, 3.x는 1에서 돈다. 언제나 적는다.
- `SecRequestBodyAccess On`이 없으면 POST 본문을 보지 못한다.

차단 모드(On)로 바꾼 뒤 이 규칙에 걸리면 웹 서버의 오류 로그에 이렇게 남는다(메시지의 모양은 공식 문서를 따랐다). 탐지 모드라면 `Access denied` 자리에 `Warning.`이 온다.

(아래 로그의 앞부분은 짐작한 모양이다. 74장이 httpd 2.4.62와 ModSecurity 2.9.6에서 돌려 보니 `[security2:error]`가 아니라 `[:error] [pid N:tid N] [client IP:포트] [client IP] ModSecurity: …`였다. 74장 4절의 모양을 쓴다)

```text
[Tue Dec 22 10:15:02.123456 2026] [security2:error] [pid 2211:tid 2230] [client 198.51.100.23:51514] ModSecurity: Access denied with code 403 (phase 2). Match of "rx ^[0-9]{1,10}$" against "ARGS:order_id" required. [file "/etc/httpd/modsecurity.d/saessak.conf"] [line "4"] [id "10001"] [msg "order_id is not a number"] [hostname "www.saessak.example"] [uri "/orders"] [unique_id "(요청마다 다른 값)"]
```

| 읽을 것 | 뜻 |
|---|---|
| `Access denied with code 403` | **막았다.** `Warning.`으로 시작하면 기록만 했다(탐지 모드나 pass) |
| `(phase 2)` | 요청 본문까지 본 단계 |
| `Match of "rx ..." against "ARGS:order_id" required` | 이 모양이어야 하는데 아니었다(뒤집은 규칙). 부정 모델이면 `Pattern match "..." at ARGS:...` |
| `[id "10001"]`, `[msg]` | 어느 규칙인가. 오탐이면 이 번호로 예외를 만든다 |
| `[uri]`, `[unique_id]` | 어느 화면인가, 감사 로그(`modsec_audit.log`)에서 같은 요청을 찾는 열쇠 |

**오탐을 줄이는 예외**: 규칙 파일을 고치지 않고, **좁은 것부터** 쓴다.

```apache
# 1) 가장 좁게: 이 주소의 이 입력만, 이 규칙에서 뺀다. CRS를 넣기 "전"에 둔다(요청마다 판단)
SecRule REQUEST_URI "@beginsWith /admin/notice" \
    "id:10010,phase:1,t:none,pass,nolog,ctl:ruleRemoveTargetById=941320;ARGS:body"

Include crs/rules/*.conf

# 2) 이 입력을 어디서나 이 규칙에서 뺀다. CRS를 넣은 "뒤"에 둔다(시작할 때 한 번)
SecRuleUpdateTargetById 942100 "!ARGS:memo"

# 3) 규칙을 통째로 끈다. 마지막 수단
SecRuleRemoveById 933151
```

**OWASP CRS(공용 규칙 묶음)의 지금**

- 지금 판 **4.31.0**(2026-11-23). 오래 지원하는 판은 4.25.x(2027년 3분기까지, 지금 4.25.2). **3.3.x는 2026년 3분기에 끝났다.** 교재에 나오는 3.x는 옛 판이다(https://github.com/coreruleset/coreruleset/blob/main/SECURITY.md).
- 점수로 막는다(anomaly scoring): 규칙마다 바로 막지 않고 점수를 더해 문턱을 넘으면 막는다. critical 5, error 4, warning 3, notice 2이고 문턱의 기본은 **들어오는 요청 5, 나가는 응답 4**다. critical 하나면 막힌다.

| 편집증 수준(paranoia level) | 알맞은 곳 | 오탐 |
|---|---|---|
| **1**(기본) | 모든 웹 서버 | 거의 없다 |
| 2 | 실제 사용자 정보를 다루는 곳(온라인 상점) | 조금. 조정이 필요하다 |
| 3 | 온라인 은행 수준 | 많다 |
| 4 | 가장 중요한 자산 | 아주 많다 |

- 수준은 규칙의 **개수**, 문턱은 **민감도**라 서로 다른 것이다. 오탐이 싫다고 문턱을 올리지 말라고 한다. 설정은 `crs-setup.conf`의 `tx.blocking_paranoia_level`(막는 데 쓰는 수준)과 `tx.detection_paranoia_level`(기록만 하는 수준)이다. 둘을 다르게 두면 막지 않고 한 단계 높은 규칙을 미리 살필 수 있다.
- 출처: https://coreruleset.org/docs/2-how-crs-works/2-2-paranoia_levels/ , https://coreruleset.org/docs/2-how-crs-works/2-1-anomaly_scoring/ , https://coreruleset.org/docs/2-how-crs-works/2-3-false-positives-and-tuning/

**ModSecurity의 지금**

- 2002년에 시작해 Trustwave가 관리하다가 **2024년에 OWASP로 넘어갔다.** "Trustwave가 지원을 끝내서 죽은 프로젝트"라는 말은 이제 맞지 않는다.
- 두 갈래: **2.x**는 Apache와 IIS용, **3.x**(libModSecurity)는 따로 떼어 낸 라이브러리로 nginx에 붙여 쓴다. Apache는 2.x에 머물라고 한다.
- **2026-12-21에 2.9.17과 3.0.19가 나왔다.** 보안 권고를 각각 57건과 53건 고쳤고, 일주일 전(12-14)의 2.9.16과 3.0.18에 이은 것이다. 모든 사용자가 올리라고 한다.
- 설명서가 GitHub 위키에서 https://modsecurity.org/docs/ 로 옮겨 갔다(2026-10). 출처: https://modsecurity.org , https://github.com/owasp-modsecurity/ModSecurity/releases

### Q-3. 시큐어 코딩: 고치는 원칙 여섯

일곱 유형의 이름과 개수(49)는 F-3에 있다. 아래는 고시의 약점 이름과, 고치기 전과 후를 코드로 보일 때 지킬 원칙이다. 고치기 전의 코드에는 취약한 모양만 보이고, 그것을 뚫는 입력은 싣지 않는다.

| 약점(고시의 이름) | 유형 | 고치기 전의 모양 | 고치는 원칙 | 고친 뒤의 모양 |
|---|---|---|---|---|
| **SQL 삽입** | 입력데이터 검증 및 표현 | 질의문에 입력을 `+`로 이어 붙인다 | SQL의 모양을 먼저 정하고 값은 **따로 묶는다**. 값으로 묶을 수 없는 자리(정렬 칸, 표 이름)는 허용 목록 | 자바 `PreparedStatement`의 `?`와 `setString`, PHP의 PDO `prepare`와 `execute` |
| **경로 조작 및 자원 삽입** | 입력데이터 검증 및 표현 | 받은 파일 이름을 폴더 뒤에 이어 연다 | 이름 대신 **번호**를 받아 서버의 목록에서 찾는다. 이름을 꼭 받으면 구분자와 `..`를 거절하고, **정규화한 뒤**(자바 `getCanonicalPath`, PHP `realpath`) 정해 둔 폴더로 시작하는지 본다. 위험한 글자를 지우기만 하면 겹쳐 쓴 것이 살아남는다 | 정규화한 경로가 허용 폴더 안일 때만 연다 |
| **크로스사이트 스크립트** | 입력데이터 검증 및 표현 | 받은 값을 HTML에 그대로 쓴다 | **나가는 자리에 맞춰 인코딩**한다(본문, 속성, 스크립트, URL). 템플릿 엔진의 자동 인코딩을 끄지 않는다. 입력 검증은 보조 | JSP의 `<c:out>`, PHP의 `htmlspecialchars($v, ENT_QUOTES, 'UTF-8')` |
| **하드코드된 중요정보** | 보안기능 | 소스에 비밀번호나 키를 적는다 | 코드 밖으로 뺀다: 비밀 저장소, 권한을 좁힌 설정 파일, 실행할 때 넣어 주는 값. 이미 저장소에 올라갔으면 **지우는 것으로 끝나지 않고 바꿔야 한다** | 실행 환경에서 읽고, 없으면 시작하지 않는다 |
| **취약한 암호화 알고리즘 사용** | 보안기능 | DES, RC4, MD5, SHA-1, ECB 모드 | 표준의 안전한 것과 충분한 키 길이. **양방향 암호와 비밀번호 저장을 가른다**: 되돌려야 하면 AES-GCM(또는 ARIA, LEA의 인증 모드), 비밀번호는 솔트를 넣은 느린 해시(Argon2id, scrypt, bcrypt, PBKDF2). 초기화 벡터와 솔트는 안전한 난수 | 자바 `Cipher.getInstance("AES/GCM/NoPadding")`과 `SecureRandom` |
| **오류 메시지 정보노출** | 에러처리 | 예외의 스택이나 SQL을 화면에 보인다 | 사용자에게는 **일반적인 말과 추적 번호**만, 자세한 것은 서버 로그에. 로그에도 비밀번호는 남기지 않는다. 로그인 실패에서 "없는 아이디"와 "틀린 비밀번호"를 가르지 않는다 | 공통 오류 처리기, 사용자 정의 오류 페이지 |

- 서술형에서 원칙을 적을 때는 "**무엇을 확인하지 않아서**(원인), **무엇이 되고**(영향), **어떻게 고친다**(대책)"의 세 토막으로 쓴다.
- 출처: 고시 별표 3, https://cwe.mitre.org/data/definitions/22.html , 798, 209, 327, https://cheatsheetseries.owasp.org 의 SQL_Injection_Prevention, Error_Handling, Secrets_Management, Cryptographic_Storage, Password_Storage. 국산 알고리즘과 키 길이의 기준은 4장의 사실 파일(facts-crypto.md)을 따른다.

### Q-4. PHP 설정 (65장)

| php.ini의 값 | 뜻 | 프로그램 기본 | 배포되는 운영용 파일(php.ini-production) | 권하는 값 |
|---|---|---|---|---|
| **allow_url_fopen** | `fopen` 같은 함수가 http와 ftp 주소를 파일처럼 연다 | On | On | 쓰지 않으면 Off |
| **allow_url_include** | `include`와 `require`가 바깥 주소의 코드를 가져와 **실행**한다 | Off(7.4부터 쓰지 말라고 표시) | Off | **Off.** 원격 파일 포함(RFI)의 길이다 |
| **display_errors** | 오류를 화면에 보인다 | On | Off(개발용은 On) | **Off** |
| log_errors | 오류를 로그에 남긴다 | Off | On | On |
| **expose_php** | 응답에 `X-Powered-By: PHP/판`을 붙인다 | On | **On** | **Off** |
| **disable_functions** | 적은 함수를 못 쓰게 한다(쉼표로 잇는다) | 비어 있음 | 비어 있음 | 쓰지 않는 `exec, system, passthru, shell_exec, popen, proc_open` 등 |
| **open_basedir** | PHP가 열 수 있는 폴더를 좁힌다 | 없음 | 없음(주석) | 웹 폴더와 업로드 폴더. 공식 설명서는 **보조 그물일 뿐 이것만 믿지 말라**고 한다 |
| file_uploads, upload_max_filesize, post_max_size | 올리기와 크기 | On, 2M, 8M | 같다 | 쓰지 않으면 끄고, 쓰면 필요한 만큼 |
| session.cookie_httponly | 세션 쿠키를 스크립트가 못 읽는다 | **8.6부터 On**(그 전 Off) | 같다 | On |
| session.use_strict_mode | 서버가 만들지 않은 세션 ID를 거절한다(세션 고정 대책) | **8.6부터 On**(그 전 Off) | 같다 | On |
| session.cookie_samesite | 다른 사이트에서 온 요청에 쿠키를 안 붙인다 | **8.6부터 Lax**(그 전 없음) | 같다 | Lax나 Strict |
| session.cookie_secure | HTTPS에서만 쿠키를 보낸다 | Off | 주석 | On |

- **register_globals**(요청의 값이 저절로 전역 변수가 되던 기능), **safe_mode**, **magic_quotes_gpc**는 5.3에서 쓰지 말라고 하고 **5.4에서 없어졌다**. 교재와 점검표에 "register_globals = Off"가 나오면 옛 설정이다.
- 함정: **운영용으로 배포되는 php.ini에서도 expose_php는 On이다.** 직접 꺼야 한다.
- 로컬 파일 포함(LFI)과 원격 파일 포함(RFI)의 차이: LFI는 서버 안의 파일, RFI는 바깥의 파일을 `include`하게 만드는 것이다. RFI는 allow_url_include를 끄면 막히지만 LFI는 막히지 않는다. 파일 이름을 허용 목록에서 고르는 것이 근본 대책이다.
- 업로드 폴더에서는 스크립트가 실행되지 않게 한다. Apache라면 그 폴더의 `<Directory>`에 `php_admin_flag engine off`(mod_php로 돌릴 때만)나 `.php`를 거절하는 `Require all denied`를 건다. nginx라면 그 경로를 PHP로 넘기지 않는다.
- 지원 중인 판: 8.6(2026-11-19 나옴), 8.5, 8.4, 8.3. **8.2는 2026-12-31에 보안 지원이 끝난다.**
- 출처: https://www.php.net/manual/en/ini.core.php , https://www.php.net/manual/en/filesystem.configuration.php , https://www.php.net/manual/en/errorfunc.configuration.php , https://github.com/php/php-src/blob/PHP-8.6/php.ini-production , https://github.com/php/php-src/blob/PHP-8.6/UPGRADING , https://github.com/php/php-src/blob/PHP-5.4/UPGRADING , https://www.php.net/supported-versions.php

### Q-5. 메일의 암호화 포트와 로그 (62, 63장)

| 이름 | 포트 | 방식 | 지금의 권고(RFC 8314, 2018-01) |
|---|---:|---|---|
| POP3S | 995 | 붙자마자 TLS | 권함. 110번의 평문과 STARTTLS보다 앞세운다 |
| IMAPS | 993 | 붙자마자 TLS | 권함. 143번보다 앞세운다 |
| **submissions** | **465** | 붙자마자 TLS | **권함.** 사용자가 자기 서버에 메일을 맡길 때 |
| submission | 587 | 평문으로 붙어 STARTTLS로 바꿈 | 옮겨 가는 동안 465와 함께 지원 |
| SMTP | 25 | 평문, 되면 STARTTLS | **서버와 서버 사이**에만. 사용자가 제출하는 데 쓰지 않는다 |

- **암시적 TLS**(465, 993, 995)는 처음부터 암호화하고, **STARTTLS**(587, 143, 110, 25)는 평문으로 시작해 바꾼다. STARTTLS는 중간자가 "지원한다"는 안내를 지워 평문에 머물게 할 수 있어, 받는 쪽과 보내는 쪽 모두 TLS가 안 되면 끊도록 설정해야 465와 같은 안전을 얻는다.
- 465의 사연: 한때 smtps로 등록됐다가 거둬들여져 "폐지된 포트"라고 적은 자료가 많다. RFC 8314가 submissions라는 이름으로 다시 살렸다(7.3절). IANA에는 이 번호에 다른 서비스(urd)도 함께 등록돼 있다.
- 25번의 STARTTLS는 상대가 못 하면 평문으로 보낸다(기회주의적). 도메인이 TLS를 강제한다고 알리는 방법이 MTA-STS(RFC 8461)와 DANE(RFC 7672)다.

**sendmail의 로그 두 줄** (`/var/log/maillog`)

```text
Dec 22 10:15:02 mail sendmail[2211]: 5BM1F2ab002211: from=<sora@saessak.example>, size=1432, class=0, nrcpts=1, msgid=<20261222.1015@saessak.example>, proto=ESMTP, daemon=MTA, relay=pc11.saessak.example [192.168.30.11]
Dec 22 10:15:04 mail sendmail[2213]: 5BM1F2ab002211: to=<minji@customer.example>, delay=00:00:02, xdelay=00:00:01, mailer=esmtp, pri=121432, relay=mx.customer.example. [198.51.100.40], dsn=2.0.0, stat=Sent (Ok: queued as 7C1F2)
```

| 칸 | 뜻 |
|---|---|
| 5BM1F2ab002211 | **대기열 ID.** 같은 메일의 줄을 잇는 열쇠다 |
| from= / to= | 봉투의 보낸 사람 / 받는 사람 |
| size, nrcpts, class | 크기, 받는 사람의 수, 우선 등급 |
| **relay=** | **from 줄에서는 누가 우리에게 보냈나, to 줄에서는 우리가 어디로 넘겼나** |
| delay / xdelay | 받은 때부터 걸린 시간 / 이번 전송에 걸린 시간 |
| mailer | esmtp(밖으로), local(우리 편지함), relay |
| dsn / **stat** | 상태 번호 / 결과. `Sent`, `Deferred: ...`(잠깐 실패, 다시 보냄), `User unknown` |

거절은 `stat`이 아니라 다른 모양의 줄로 남는다. `ruleset=`이 어느 검사에서 걸렸는지를 말한다.

```text
Dec 22 10:16:11 mail sendmail[2240]: 5BM1G9ab002240: ruleset=check_rcpt, arg1=<someone@other.example>, relay=[198.51.100.23], reject=550 5.7.1 <someone@other.example>... Relaying denied
```

이 줄은 우리와 관계없는 주소로 중계해 달라는 요청을 막았다는 뜻이다(릴레이 제한이 일하고 있다).

**Postfix의 로그** (한 메일이 다섯 줄쯤 된다)

```text
Dec 22 10:15:02 mail postfix/smtpd[2301]: 4X9dQk2ZbTz1: client=pc11.saessak.example[192.168.30.11]
Dec 22 10:15:02 mail postfix/cleanup[2304]: 4X9dQk2ZbTz1: message-id=<20261222.1015@saessak.example>
Dec 22 10:15:02 mail postfix/qmgr[1190]: 4X9dQk2ZbTz1: from=<sora@saessak.example>, size=1432, nrcpt=1 (queue active)
Dec 22 10:15:04 mail postfix/smtp[2306]: 4X9dQk2ZbTz1: to=<minji@customer.example>, relay=mx.customer.example[198.51.100.40]:25, delay=2.1, delays=0.1/0.02/1.3/0.7, dsn=2.0.0, status=sent (250 2.0.0 Ok: queued as 7C1F2)
Dec 22 10:15:04 mail postfix/qmgr[1190]: 4X9dQk2ZbTz1: removed
```

| 칸 | 뜻 |
|---|---|
| 프로그램 이름 | smtpd(받음), cleanup(정리), qmgr(대기열), smtp(보냄), local(우리 편지함) |
| **status=** | **sent**(보냄), **deferred**(잠깐 실패, 다시 보냄), **bounced**(영구 실패, 돌려보냄) |
| delays=a/b/c/d | 대기열에 들기까지 / 대기열에서 기다린 / 연결하는(DNS와 TLS 포함) / 보내는 시간 |
| 괄호 안 | 상대 서버의 실제 대답 |

**중계를 거절한 줄**

```text
Dec 22 10:16:11 mail postfix/smtpd[2310]: NOQUEUE: reject: RCPT from unknown[198.51.100.23]: 454 4.7.1 <someone@other.example>: Relay access denied; from=<notice@bank.example> to=<someone@other.example> proto=ESMTP helo=<bank.example>
```

- `NOQUEUE`는 대기열에 들어가기도 전에 거절했다는 뜻이다. 기본 설정(defer_unauth_destination)은 454, `reject_unauth_destination`이면 554다. 이런 줄이 쏟아지면 누군가 열린 릴레이를 찾고 있는 것이고, 반대로 우리와 관계없는 두 주소 사이의 메일이 `status=sent`면 **열린 릴레이**다.
- 출처: sendmail의 설명서 op.me와 소스 deliver.c, headers.c, Postfix 소스의 log_adhoc.c, opened.c, smtpd_check.c, https://www.postfix.org/postconf.5.html (delays의 뜻). 형식은 소스로 확인했고 직접 돌려 보지는 않았다. 거절 줄의 모양은 sendmail의 parseaddr.c.

### Q-6. BIND의 질의 로그와 응답 속도 제한 (70장)

```text
options {
    directory "/var/named";
    recursion yes;
    allow-query      { 192.168.0.0/16; localhost; };
    allow-recursion  { 192.168.0.0/16; localhost; };
    allow-transfer   { none; };
    version "none";
    rate-limit {
        responses-per-second 5;
        window 15;
        slip 2;
        exempt-clients { 192.168.0.0/16; };
    };
};

logging {
    channel query_log {
        file "data/query.log" versions 5 size 20m;
        severity info;
        print-time yes;
        print-category yes;
        print-severity yes;
    };
    category queries      { query_log; };
    category query-errors { query_log; };
    category rate-limit   { query_log; };
};
```

위 설정은 `named-checkconf`를 통과했다 [실습 확인, BIND 9.16.50].

- 켜는 법 셋: ① 위처럼 `category queries`에 채널을 정한다(정하면 저절로 켜진다) ② `options`에 `querylog yes;` ③ 돌고 있는 서버에 `rndc querylog on`.

```text
22-Dec-2026 10:15:02.481 queries: info: client @0x7f91b8005490 198.51.100.23#53144 (saessak.example): query: saessak.example IN ANY +E(0) (203.0.113.30)
```

| 자리 | 뜻 |
|---|---|
| `client @0x7f91b8005490` | 서버 안의 번호. 볼 필요 없다 |
| `198.51.100.23#53144` | 물어본 쪽의 주소와 포트. 증폭 공격에서는 **피해자의 주소**다(출발지를 속였기 때문) |
| `(saessak.example)` | 물은 이름 |
| `IN ANY` | 클래스와 **종류** |
| `+E(0)` | 표시. **`+`는 재귀를 바람, `-`는 바라지 않음**, `E(0)` EDNS, `T` TCP, `D` DNSSEC 자료 요청, `S` 서명한 질의, `C` 확인 끔, `K`와 `V` 쿠키 |
| `(203.0.113.30)` | 질의를 받은 우리 주소 |

- 로그로 알아보기: 같은 주소에서 `ANY`나 큰 답이 나오는 이름을 끊임없이 물으면 **증폭 공격**에 쓰이는 중이다. 있지도 않은 하위 이름이 쏟아지면 캐시 포이즈닝이나 하위 도메인 찾기, 아주 길고 무작위한 이름과 TXT가 잇따르면 **DNS 터널링**을 의심한다. `IN AXFR ... T`는 존 전송 시도다.

**응답 속도 제한(RRL)**: 같은 상대(기본은 IPv4 /24, IPv6 /56 묶음)에게 **같은 답**을 1초에 몇 번까지 줄지 정한다. 증폭 공격에 쓰이는 권한 서버를 위한 것이다.

| 설정 | 뜻 | 기본 |
|---|---|---|
| responses-per-second | 같은 답을 1초에 몇 번 | **0(제한 없음)**. 켜야 한다 |
| window | 세는 구간(초) | 15 |
| **slip** | 막을 답 가운데 몇 번째마다 **잘린 답(TC=1)**을 줄까. 진짜 사용자는 TCP로 다시 물어 답을 받는다. 0이면 모두 버린다 | 2 |
| nxdomains-per-second, errors-per-second | 없는 이름, 오류의 제한 | responses-per-second와 같다 |
| exempt-clients | 제한하지 않을 상대 | 없음 |
| log-only | 막지 않고 기록만(시험용) | no |

- 재귀 서버에는 RRL보다 **allow-recursion으로 내부만 받는 것**이 먼저다.
- 출처: https://bind9.readthedocs.io/en/stable/reference.html

### Q-7. 데이터베이스의 권한과 감사 (71장)

**권한 주고 거두기**

```sql
-- 주기: app 계정에 조회와 추가만
GRANT SELECT, INSERT ON shop.orders TO app;

-- 받은 권한을 남에게 줄 수 있게(꼭 필요할 때만)
GRANT SELECT ON shop.orders TO sora WITH GRANT OPTION;

-- 거두기
REVOKE INSERT ON shop.orders FROM app;
```

| | WITH GRANT OPTION | WITH ADMIN OPTION(Oracle) |
|---|---|---|
| 무엇에 | **객체 권한**(SELECT, INSERT 등) | **시스템 권한과 역할**(CREATE TABLE, DBA 등) |
| 거두면 | 그 사람이 남에게 준 것까지 **줄줄이 사라진다** | 남에게 준 것은 **그대로 남는다** |

- 예: 관리자가 소라에게 GRANT OPTION으로 주고, 소라가 준호에게 주었다. 관리자가 소라의 권한을 거두면 준호의 권한도 사라진다(Oracle은 저절로). PostgreSQL은 `CASCADE`를 붙여야 함께 거두고, 안 붙이면 명령이 실패한다. MariaDB의 GRANT OPTION은 객체마다 따로 주는 권한의 하나이고, 자기가 가진 권한만 남에게 줄 수 있다.
- **PUBLIC**에 준 권한은 앞으로 만들 계정까지 **모두**가 갖는다. 점검에서 가장 먼저 볼 곳이다.
- MySQL과 MariaDB의 계정은 `'이름'@'호스트'`다. `'app'@'%'`는 어디서나 접속된다는 뜻이라 `'app'@'192.168.10.10'`처럼 좁힌다.

**뷰로 가리기**

```sql
-- 칸을 가린다: 전화번호와 주소를 뺀다. 줄을 가린다: 서울 고객만
CREATE VIEW customer_seoul AS
  SELECT id, name, region FROM customer WHERE region = '서울';

GRANT SELECT ON customer_seoul TO callcenter;   -- 원래 테이블의 권한은 주지 않는다
```

- 뷰를 쓰는 사람에게는 **뷰의 권한만** 있으면 되고 원래 테이블의 권한은 필요 없다. 뷰는 만든 사람의 권한으로 읽기 때문이다. 그래서 칸 단위와 줄 단위의 접근통제가 된다.
- 한계: 줄을 가리는 뷰는 질의를 꾸며 가려진 줄을 짐작할 수 있는 경우가 있다. PostgreSQL은 `security_barrier`를 붙이라고 한다. 만든 사람이 권한을 잃으면 뷰도 못 쓴다.

**감사 로그 한 건 (MariaDB의 server_audit)**

```ini
[mariadb]
plugin_load_add     = server_audit
server_audit_logging = ON
server_audit_events  = CONNECT,QUERY_DDL,QUERY_DML
```

```text
20261222 10:15:02,db,app,192.168.10.10,381,9921,QUERY,shop,'SELECT * FROM customer',0
20261222 10:16:40,db,root,198.51.100.23,402,0,FAILED_CONNECT,,,1045
```

| 칸 | 첫 줄 | 뜻 |
|---|---|---|
| 1 | 20261222 10:15:02 | 시각 |
| 2 | db | DB 서버의 이름 |
| 3, 4 | app, 192.168.10.10 | **계정과 접속한 곳**. 12.0부터는 `주소:포트`로 적힌다 |
| 5, 6 | 381, 9921 | 접속 번호, 질의 번호. 같은 접속의 일을 잇는다 |
| 7 | QUERY | 한 일. CONNECT, DISCONNECT, **FAILED_CONNECT**, QUERY, READ, WRITE, CREATE, ALTER, DROP |
| 8, 9 | shop, 'SELECT * ...' | 데이터베이스, 테이블이나 질의문 |
| 10 | 0 | 결과. **0이면 성공**, 다른 값은 오류 번호 |

- 읽기: 첫 줄은 앱 계정이 고객 테이블을 통째로 읽은 것이다. 앱이 평소 하는 질의인지, 1초 사이에 결과가 얼마나 나갔는지를 이어서 본다. 둘째 줄은 바깥 주소에서 root로 들어오려다 실패한 것이다. **바깥에서 DB 포트가 보인다는 것 자체가 문제다**(D-10).
- 기본은 꺼져 있다. 감사 로그는 DB 관리자가 고칠 수 없는 다른 서버로 보낸다.
- MySQL 커뮤니티 판에는 이 기능이 없고 유료 판에 감사 플러그인이 있다(MySQL의 문서를 열지 못해 제조사 원문으로는 확인하지 못했다: 미확인).
- 출처: https://mariadb.com/kb/en/mariadb-audit-plugin-log-format/ , https://mariadb.com/kb/en/mariadb-audit-plugin-log-settings/ . 둘째 줄의 1045는 접근 거절이다(https://mariadb.com/kb/en/e1045/). 줄의 모양은 문서의 예를 따랐고 돌려 보지는 않았다.

**오라클의 감사**

| | 옛 방식(standard auditing) | **통합 감사(unified auditing)** |
|---|---|---|
| 켜기 | `ALTER SYSTEM SET AUDIT_TRAIL=DB, EXTENDED SCOPE=SPFILE;` 뒤에 다시 시작 | 정책을 만들고 켠다. 다시 시작하지 않는다 |
| 무엇을 | `AUDIT SELECT ON shop.customer BY ACCESS;` | `CREATE AUDIT POLICY customer_read ACTIONS SELECT ON shop.customer;` 다음 `AUDIT POLICY customer_read;` |
| 어디에 | `SYS.AUD$`(`AUDIT_TRAIL=DB`) 또는 파일(`OS`, `XML`) | `UNIFIED_AUDIT_TRAIL` 뷰 하나 |
| 보기 | `DBA_AUDIT_TRAIL` | `SELECT event_timestamp, dbusername, userhost, action_name, object_name, return_code FROM unified_audit_trail;` |
| 지금 | **26ai부터 지원이 끝났다.** 있던 설정은 돌지만 새로 만들 수 없다 | 권하는 방식(12c부터) |

- `AUDIT_TRAIL`의 값: none, os, db, db extended(SQL 문장까지), xml, xml extended. 교재와 점검 항목(D-26)은 이 매개변수를 묻는다. 출처: https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/AUDIT_TRAIL.html , https://docs.oracle.com/en/database/oracle/oracle-database/26/refrn/AUDIT_TRAIL.html , https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/UNIFIED_AUDIT_TRAIL.html

**점검할 것 셋**

| 볼 것 | 확인 | 고치기 |
|---|---|---|
| **기본 계정** | Oracle의 scott, system, sys, dbsnmp / SQL Server의 sa / MySQL의 root가 초기 비밀번호인가 | 비밀번호를 바꾸거나 잠근다: `ALTER USER scott ACCOUNT LOCK;` |
| **공개 권한** | PUBLIC에 준 객체 권한과 역할(D-18), GRANT OPTION(D-21) | `REVOKE ... FROM PUBLIC;` |
| **원격 접속** | 정한 주소에서만 되는가(D-10) | Oracle `tcp.validnode_checking=yes`와 `tcp.invited_nodes=(192.168.10.10)`, MySQL 계정의 호스트, PostgreSQL `pg_hba.conf`, 그리고 방화벽 |

권한의 출처: https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/GRANT.html , https://docs.oracle.com/en/database/oracle/oracle-database/19/dbseg/revokes-privileges-and-roles-user.html , https://docs.oracle.com/en/database/oracle/oracle-database/19/dbseg/view-privileges.html , https://www.postgresql.org/docs/current/sql-revoke.html , https://www.postgresql.org/docs/current/rules-privileges.html , https://mariadb.com/kb/en/grant/

### Q-8. 자바와 역직렬화의 이름난 취약점 (75장)

공격 요청은 적지 않는다. 고친 판은 그 취약점 하나를 고친 판이고, 지금 써야 할 판은 언제나 최신이다.

| 이름이나 별명 | 번호 | 대상 | 무엇이 문제였나 | 고친 판 | KEV |
|---|---|---|---|---|---|
| **Commons Collections** 계열 | CVE-2015-7501(레드햇 제품), CVE-2015-4852(WebLogic), CVE-2015-8103(Jenkins) | 이 라이브러리를 품고 역직렬화를 하는 모든 제품 | 라이브러리의 클래스를 엮으면 되살리는 동안 코드가 돈다 | 라이브러리 **3.2.2, 4.1**, Jenkins 1.638(LTS 1.625.2) | 4852만 등재 |
| Shiro 기억하기 | CVE-2016-4437 | Apache Shiro 1.2.4까지 | "로그인 유지" 쿠키를 **모두가 아는 기본 키**로 암호화해 되살렸다 | 1.2.5. 키를 새로 만든다 | 등재 |
| JBoss HTTP Invoker | CVE-2017-12149 | JBoss EAP 5.2 | 바깥에서 온 자료를 클래스를 가리지 않고 되살린다 | HTTP Invoker를 막거나 지우고, 지원되는 판으로(고친 판의 번호는 미확인) | 등재 |
| **Struts2 S2-045** | CVE-2017-5638 | Struts 2.3.5~2.3.31, 2.5~2.5.10 | 머리글의 값을 표현식(OGNL)으로 해석 | 2.3.32, 2.5.10.1 | 등재 |
| Struts2 S2-052 | CVE-2017-9805 | Struts의 REST 플러그인 | XML을 형을 가리지 않고 되살린다(XStream) | 2.3.34, 2.5.13 | 등재 |
| Struts2 S2-057 | CVE-2018-11776 | Struts 2.3~2.3.34, 2.5~2.5.16 | 네임스페이스 값을 표현식으로 해석 | 2.3.35, 2.5.17 | 등재 |
| Struts2 S2-066, S2-067 | CVE-2023-50164, CVE-2024-53677 | Struts의 파일 올리기 | 올리는 파일의 경로를 바꿀 수 있다 | 2.5.33과 6.3.0.2, 그 뒤 6.4.0과 새 올리기 방식 | |
| Jackson | CVE-2017-7525 | jackson-databind | 형 정보를 함께 받는 설정에서 위험한 클래스를 되살린다 | 2.6.7.1, 2.7.9.1, 2.8.9 | |
| Fastjson | CVE-2022-25845 | fastjson 1.2.83 전 | 형을 저절로 정하는 기능(autoType)의 제한을 넘는다 | 1.2.83, safeMode | |
| **WebLogic** | CVE-2019-2725 | Oracle WebLogic 10.3.6, 12.1.3 | 웹 서비스가 로그인 없이 자료를 되살린다 | 오라클의 긴급 패치 | 등재 |
| WebLogic 콘솔 | CVE-2020-14882 | WebLogic 10.3.6~14.1.1 | 로그인 없이 관리 콘솔을 거쳐 서버를 장악한다 | 2020-10 정기 패치 | 등재 |
| **Ghostcat** | CVE-2020-1938 | Tomcat 9.0.30, 8.5.50, 7.0.99까지 | AJP(8009)가 기본으로 열려 있어 웹 앱 안의 파일을 읽거나 실행 | 9.0.31, 8.5.51, 7.0.100. AJP를 끈다 | 등재 |
| **Log4Shell** | CVE-2021-44228 | Log4j 2.0-beta9~2.14.1 | 로그의 글 속 JNDI를 해석 | 2.15.0 → 이어진 결함까지 **2.17.1** | 등재 |
| **Spring4Shell** | CVE-2022-22965 | Spring Framework 5.3.17, 5.2.19까지 | 데이터 바인딩으로 클래스 로더에 닿는다(JDK 9 이상, 톰캣의 WAR) | 5.3.18, 5.2.20 | 등재 |
| Spring Cloud Function | CVE-2022-22963 | 3.1.6, 3.2.2까지 | 요청의 값을 표현식(SpEL)으로 해석. **Spring4Shell과 다른 취약점**이다 | 3.1.7, 3.2.3 | 등재 |
| **ActiveMQ** | CVE-2023-46604 | ActiveMQ 5.18.2까지 | OpenWire 통신으로 온 클래스 이름을 그대로 만들어 낸다 | 5.15.16, 5.16.7, 5.17.6, 5.18.3 | 등재 |
| Tomcat 부분 PUT | CVE-2025-24813 | Tomcat 11.0.2, 10.1.34, 9.0.98까지 | 쓰기를 켜 둔 서버에서 부분 올리기의 임시 파일을 세션으로 되살린다. **기본 설정은 해당하지 않는다** | 11.0.3, 10.1.35, 9.0.99 | 등재 |
| React2Shell(자바스크립트) | CVE-2025-55182 | React Server Components | 브라우저가 보낸 직렬화 자료를 되살린다. 역직렬화가 자바만의 문제가 아니라는 예 | K-1 | 등재 |
| **Java4Shell** | CVE-2026-114938 | JDK 17, 21, 25, 27 | 역직렬화가 아니라 **JDK의 메모리 오류**다. 앱의 라이브러리를 올려도 고쳐지지 않는다 | 17.0.21.1, 21.0.13.1, 25.0.5.1, 27.0.1.1 | 2026-12-18판에 없음 |

- 네 갈래로 묶으면 외우기 쉽다: ① **되살리기**(Commons Collections, Shiro, JBoss, S2-052, Jackson, Fastjson, WebLogic, ActiveMQ) ② **표현식으로 해석하기**(S2-045, S2-057, Spring Cloud Function, Log4Shell의 JNDI) ③ **안쪽 객체에 닿기**(Spring4Shell) ④ **설정과 경로**(Ghostcat, 부분 PUT, S2-066).
- 공통 대책: 라이브러리의 목록(SBOM)과 갱신, 역직렬화 필터(L-3), 관리 포트(7001, 8009, 61616)를 바깥에 열지 않기, 서버가 밖으로 거는 연결을 막기.
- 출처: https://cveawg.mitre.org/api/cve/ 뒤에 번호, https://commons.apache.org/proper/commons-collections/release_4_1.html , https://commons.apache.org/proper/commons-collections/release_3_2_2.html , https://tomcat.apache.org/security-9.html , https://activemq.apache.org/security-advisories.data/CVE-2023-46604-announcement.txt , https://spring.io/security/cve-2022-22965 , https://spring.io/security/cve-2022-22963 , https://cwiki.apache.org/confluence/display/WW/S2-057 . Tomcat의 다른 판은 같은 자리의 security-7, 8, 10, 11.html에서 확인했다.
