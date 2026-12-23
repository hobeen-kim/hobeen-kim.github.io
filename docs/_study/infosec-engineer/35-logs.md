---
title: "로그 읽기"
description: "유닉스의 로그 파일과 보는 명령, syslog 설정, 로그 순환과 시간 맞추기, 윈도우 이벤트 ID를 읽는다. 로그 넷을 시각으로 이어 서버 한 대에 침입한 순서까지 세워 본다."
date: 2026-12-22
tags: [정보보안기사, 시스템 보안, 로그, syslog, logrotate, 이벤트 로그]
prev: /study/infosec-engineer/34-unix-services
next: /study/infosec-engineer/36-scanners-integrity
---

# 로그 읽기

::: info 학습 목표
- 알고 싶은 것에 맞는 유닉스 로그 파일과 명령을 고를 수 있다.
- rsyslog 설정 한 줄을 분류, 등급, 적을 곳으로 나눠 읽고, 로그를 다른 서버로 보내는 줄을 쓸 수 있다.
- logrotate 설정을 보고 로그가 얼마 동안 남는지 계산할 수 있다.
- 윈도우의 이벤트 ID와 로그온 유형을 보고 무슨 일이 있었는지 설명할 수 있다.
- 서버 한 대의 로그 여러 개를 시각으로 이어 침입의 순서를 세울 수 있다.
:::

::: tip 시작하기 전에
[33장](/study/infosec-engineer/33-unix-accounts)의 계정과 PAM의 잠금을 이어서 쓴다. [32장](/study/infosec-engineer/32-unix-permissions)에서 찾은 SetUID 파일도 마지막 절에 다시 나온다.
:::

33장에서 소라는 `web`의 계정을 훑다가 UID가 0인 `sysmon`을 찾았다. 이름만 다를 뿐 root와 같은 계정이다. 지우는 일은 명령 한 줄이면 되지만, 그 전에 알아야 할 것이 있다. 누가 언제 만들었을까? 그 사람은 어디로 들어왔고, 그 길은 지금도 열려 있을까? 이것을 모른 채 계정만 지우면 같은 사람이 같은 길로 다시 들어온다.

계정 파일인 `/etc/passwd`는 지금 어떤 계정이 있는지만 말해 준다. 지나간 일은 로그에서 찾아야 한다. **로그**(log)는 시스템에서 일어난 일을 시각과 함께 적어 둔 기록이다. 그런데 이 기록은 한 권짜리 일기장이 아니다. 누가 로그인한 일, 계정이 생긴 일, 서버가 꺼졌다 켜진 일이 저마다 다른 파일에 다른 모양으로 쌓인다. 그래서 어느 파일에 무엇이 있는지부터 보고, 그 파일들이 어떻게 채워지고 언제 버려지는지를 이어서 본다. 윈도우의 로그까지 읽고 나면, 마지막 절에서 `sysmon`이 생긴 밤을 시각 순서대로 되살린다.

이 장에서 시험에 가장 많이 나온 것은 로그 파일과 보는 명령의 짝이다. 살펴본 필기 스물한 회차 가운데 열네 회차에 나왔고, 실기에서도 여덟 번 물었다. 출력은 록키 리눅스 9.9에서 돌린 것이고, 돌리지 못한 것은 예시라고 적었다.

## 1. 유닉스 로그 파일과 보는 명령

소라는 지금 서버에 누가 들어와 있는지부터 보았다.

```text
$ who
sora     pts/0        2026-12-22 09:05 (192.168.30.11)
```

자기 하나뿐이다. `pts/0`은 들어올 때마다 하나씩 열리는 터미널의 번호이고, 괄호 안은 접속해 온 주소다. 여기에 저마다 지금 무엇을 실행하고 있는지까지 붙여 보여 주는 명령이 `w`다. 두 명령은 모두 utmp라는 파일을 읽는다. 로그인하면 한 줄이 생기고 나가면 빠지는, 지금 이 순간의 출석부다.

이미 나간 사람은 출석부에 없으므로 `last`로 찾는다.

```text
$ last -4
sora     pts/0        192.168.30.11    Tue Dec 22 09:05   still logged in
sora     pts/0        192.168.30.11    Mon Dec 21 07:48 - 18:20  (10:32)
junho    pts/1        198.51.100.23    Sat Dec 19 02:31 - 02:47  (00:16)
junho    pts/1        192.168.40.15    Fri Dec 18 17:32 - 17:41  (00:09)

wtmp begins Mon Nov  2 04:12:09 2026
```

한 줄은 계정, 터미널, 접속해 온 주소, 들어온 때와 나간 때, 머문 시간의 차례다. `last`가 읽는 파일은 맨 아래에 적힌 wtmp다. utmp와 달리 지우지 않고 쌓기만 해서 11월 2일부터의 일이 다 남아 있다. 그런데 셋째 줄이 이상하다. 준호는 금요일 저녁에 농장 현장의 주소(192.168.40.15)에서 들어왔는데, 몇 시간 뒤인 토요일 새벽에는 바깥 주소에서 들어와 16분을 머물렀다. 이 줄은 5절에서 따라간다.

wtmp에는 사람이 드나든 일만 적히지 않는다. 서버가 켜진 때도 남아서, `last` 뒤에 `reboot`를 붙이면 그 줄만 나온다.

```text
$ last reboot
reboot   system boot  5.14.0-741.37.1. Mon Dec 14 04:10   still running
reboot   system boot  5.14.0-741.37.1. Mon Nov  2 04:12 - 04:08 (41+23:56)
```

최근 것이 위에 온다. 14일 새벽 4시 10분에 켜져 지금까지 돌고 있고, 그 앞에는 41일 23시간 56분 동안 돌았다. 아무도 끄지 않은 날에 이런 줄이 있으면 까닭을 찾아야 한다.

실패한 로그인은 btmp에 따로 적히고 `lastb`로 본다.

```text
# lastb -3 root
root     ssh:notty    198.51.100.23    Tue Dec 22 03:11 - 03:11  (00:00)
root     ssh:notty    198.51.100.23    Tue Dec 22 03:11 - 03:11  (00:00)
root     ssh:notty    198.51.100.23    Tue Dec 22 03:11 - 03:11  (00:00)
```

root로 틀린 것 가운데 최근 세 줄만 뽑았다. 오늘 새벽 3시 11분에 누군가 바깥에서 root로 들어오려다 거듭 실패했다. [시험 안내](/study/infosec-engineer/exam-guide)에서 판정해 본 바로 그 접속이다. `notty`는 터미널을 받지 못했다는 뜻이니 문 앞에서 돌아간 것이다.

계정마다 가장 최근에 들어온 때 하나만 적어 두는 파일도 있다. 이름은 lastlog이고, 오래 쓰지 않은 계정을 찾을 때 좋다. 33장에서 모양이 멀쩡해 어느 점검에도 걸리지 않던 `picker`가 여기서 드러난다. `-b 90`은 90일이 넘은 것만, `-u 1000-60000`은 사람이 쓰는 번호만 보라는 뜻이다.

```text
# lastlog -b 90 -u 1000-60000
Username         Port     From                                       Latest
picker           pts/2    192.168.40.41                             Fri Aug 28 17:12:06 +0900 2026
```

utmp, wtmp, btmp, lastlog를 `cat`으로 열면 깨진 글자만 나온다. 칸의 크기를 정해 놓고 값을 채워 넣는 이진 파일이라서, 짝이 되는 명령이 있어야 읽을 수 있다. 한 사람이 들어왔다 나가는 동안, 그리고 서버가 다시 켜질 때 네 파일에는 서로 다른 것이 적힌다.

![들어왔을 때, 비밀번호를 틀렸을 때, 나갔을 때, 서버가 다시 켜졌을 때 utmp, wtmp, btmp, lastlog에 적히는 것](/images/study-infosec-engineer/35-login-files-light.png)
![들어왔을 때, 비밀번호를 틀렸을 때, 나갔을 때, 서버가 다시 켜졌을 때 utmp, wtmp, btmp, lastlog에 적히는 것](/images/study-infosec-engineer/35-login-files-dark.png)

로그인에 성공하면 세 곳에 적히고, 실패하면 btmp 한 곳에만 적힌다. 나가면 utmp에서는 빠지지만 wtmp에는 나간 때가 더해진다. 그러니 지금을 보려면 utmp, 지난 일을 보려면 wtmp다.

### 들어와서 무엇을 했나

로그인 기록은 누가 언제 들어왔는지까지만 말해 준다. 들어온 뒤에 무엇을 했는지 알고 싶을 때 먼저 떠오르는 것은 셸이 남기는 명령 기록이다. 배시는 친 명령을 홈 디렉터리의 `.bash_history`에 적어 두고 `history`로 보여 준다. 다만 그 계정의 주인이 마음대로 지울 수 있는 파일이라, 비어 있다고 해서 아무 일이 없었던 것은 아니다.

보통 사용자가 손댈 수 없는 기록은 커널이 남긴다. 프로세스가 끝날 때마다 누가 무슨 명령을 실행했는지 pacct라는 파일에 한 줄씩 적게 할 수 있는데, 이 기능을 프로세스 회계(process accounting)라고 한다. 리눅스에서는 처음에 꺼져 있어 `accton`으로 켜 두어야 남고, 볼 때는 [`lastcomm`](https://manpages.debian.org/unstable/acct/lastcomm.1.en.html)을 쓴다.

`su`로 다른 사용자가 된 일은 솔라리스와 AIX라면 sulog에 모인다. 토요일의 일이 거기에 남았다면 이런 석 줄이 된다. 모양만 보이는 예시다.

```text
SU 12/19 02:33 - pts/1 junho-root
SU 12/19 02:33 - pts/1 junho-root
SU 12/19 02:33 + pts/1 junho-root
```

`-`는 [실패, `+`는 성공](https://docs.oracle.com/cd/E88353_01/html/E37852/sulog-5.html)이고 맨 끝은 누가 누구로 바꾸려 했는지다. 준호의 계정이 두 번 틀린 다음 root가 되는 데 성공했다. 리눅스에는 sulog가 없고, 같은 일이 2절에서 볼 syslog를 거쳐 글로 된 로그에 섞여 들어간다.

지금까지의 짝을 표로 모은다. 맨 아래에는 FTP 서버가 남기는 xferlog를 더했다. 그 한 줄을 읽는 법은 [66장](/study/infosec-engineer/66-ftp)에 있다.

| 알고 싶은 것 | 파일 | 보는 명령 |
|---|---|---|
| 지금 들어와 있는 사람 | utmp | `who`, `w` |
| 드나든 기록, 다시 켜진 때 | wtmp | `last`, `last reboot` |
| 실패한 로그인 | btmp | `lastb` |
| 계정마다 마지막 로그인 | lastlog | `lastlog` |
| 실행한 명령 | pacct | `lastcomm` |
| 셸에서 친 명령 | `.bash_history` | `history` |
| `su`를 쓴 일 | sulog | 글이라 `cat` |
| FTP로 오간 파일 | xferlog | 글이라 `cat` |

이 표를 그대로 묻는 문제가 되풀이해서 나왔다. 다만 파일의 이름과 자리는 운영체제마다 다르다. 특히 실패한 로그인은 셋 다 이름이 다르다.

| 기록 | 리눅스 | 솔라리스 | AIX |
|---|---|---|---|
| 지금 로그인 | `/var/run/utmp` | `/var/adm/utmpx` | `/etc/utmp` |
| 드나든 기록 | `/var/log/wtmp` | `/var/adm/wtmpx` | `/var/adm/wtmp` |
| 로그인 실패 | `/var/log/btmp` | `/var/adm/loginlog` | `/etc/security/failedlogin` |
| `su` | 글로 된 로그에 섞임 | `/var/adm/sulog` | `/var/adm/sulog` |

솔라리스의 loginlog에는 함정이 있다. [처음에는 이 파일이 없어서](https://docs.oracle.com/cd/E88353_01/html/E37852/loginlog-5.html) 직접 만들어 두어야 적히고, 그것도 한 번에 다섯 번을 잇달아 틀렸을 때만 남는다.

::: warning 교재와 지금이 다른 것
시험이 묻는 명령은 `last`, `lastb`, `lastlog`다. 그런데 이 명령들이 읽는 파일은 시각을 담는 자리가 작아 2038년부터 쓸 수 없다. 그래서 데비안은 2025년에 나온 13판에서 [세 명령을 뺐고](https://www.debian.org/releases/trixie/release-notes/issues.en.html), 대신 `wtmpdb`, `lslogins --failed`, `lastlog2`를 쓰게 한다. 록키 리눅스 9에는 그대로 있다. 시험에서 물으면 옛 이름으로 답한다.
:::

## 2. syslog: 분류와 등급

1절의 파일은 저마다 정해진 것만 받는다. 하지만 서버에서는 SSH 서버, 메일 서버, 예약 작업을 돌리는 cron, 커널이 쉬지 않고 할 말을 쏟아 낸다. 프로그램마다 제 파일에 제멋대로 적는다면, 간밤에 무슨 일이 있었는지 알려고 수십 곳을 뒤져야 한다. 그래서 유닉스는 창구를 하나 두었다. 프로그램은 할 말을 창구에 넘기기만 하고, 어디에 적을지는 창구가 설정 파일을 보고 정한다. 이 방식을 **syslog**라고 한다. 창구를 맡은 데몬의 이름은 예전에 `syslogd`였고 지금은 `rsyslogd`다.

![sshd, su, crond, 메일 서버가 rsyslogd에 넘긴 말이 규칙에 따라 네 파일로 갈라지고 사본이 로그 서버로 가는 그림](/images/study-infosec-engineer/35-syslog-flow-light.png)
![sshd, su, crond, 메일 서버가 rsyslogd에 넘긴 말이 규칙에 따라 네 파일로 갈라지고 사본이 로그 서버로 가는 그림](/images/study-infosec-engineer/35-syslog-flow-dark.png)

화살표에 붙은 `authpriv.info` 같은 말이 창구가 보는 이름표다. 앞은 무엇에 관한 일인지를 알리는 **분류**(facility), 뒤는 얼마나 급한지를 알리는 **등급**(severity, priority)이다.

웹 서버의 접근 로그나 DB의 로그처럼 창구를 거치지 않고 프로그램이 제 파일에 따로 적는 것도 있다. 시험에서는 이런 것을 응용 로그, syslog가 모으는 것을 시스템 로그라고 갈라 부른다.

### 로그 한 줄의 칸

창구를 지나온 줄은 모두 같은 모양이다. 시험 안내에서 본 줄을 칸으로 나눠 보자.

```text
Dec 22 03:11:02 web sshd[4121]: Failed password for root from 198.51.100.23 port 50122 ssh2
```

- `Dec 22 03:11:02`: 일이 일어난 시각이다. 연도는 적히지 않는다.
- `web`: 일이 일어난 서버의 이름이다.
- `sshd[4121]`: 이 말을 한 프로그램과 그 프로세스의 번호(PID)다. 커널이 적은 줄은 `kernel: [12.345678]`처럼 생겼는데, 이때 대괄호 안은 번호가 아니라 부팅한 뒤 흐른 시간(초)이다.
- 쌍점 뒤: 메시지다. root의 비밀번호가 틀렸고, 접속은 198.51.100.23의 50122번 포트에서 왔다.

`sshd`는 SSH 접속을 받아 주는 서버 프로그램이다. 이 줄은 레드햇 계열이라면 `/var/log/secure`에, 데비안 계열이라면 `/var/log/auth.log`에 남는다. 메시지는 낱말 몇 개만 가려 읽으면 된다. `Failed`는 실패, `Accepted`는 성공이다. 그 뒤의 `password`나 `publickey`는 무엇으로 본인을 확인했는지를 말한다. 이름 앞에 `invalid user`가 붙으면 서버에 없는 계정이고, 붙지 않으면 계정은 있는데 비밀번호가 틀린 것이다.

::: warning 교재와 지금이 다른 것
예전의 OpenSSH는 이 자리에 `sshd`라고 적었다. 2024년 7월에 나온 [OpenSSH 9.8](https://www.openssh.org/txt/release-9.8)부터는 접속마다 따로 뜨는 `sshd-session`이 이 줄을 적고, 록키 리눅스 9.9도 그렇다. 그래서 요즘 서버에서 `grep 'sshd\['`로 찾으면 실패한 로그인이 한 줄도 걸리지 않는다. 뜻은 똑같으니 시험에서는 `sshd`로 읽는다.
:::

### 등급 여덟, 분류 스물넷

등급은 여덟이고 [숫자가 작을수록 급하다](https://www.rfc-editor.org/rfc/rfc5424.html). 순서를 묻는 문제가 나오므로 위에서 아래로 외운다.

| 번호 | 등급 | 뜻 |
|---:|---|---|
| 0 | emerg | 시스템을 쓸 수 없다 |
| 1 | alert | 바로 손써야 한다 |
| 2 | crit | 심각하다 |
| 3 | err | 오류 |
| 4 | warning | 경고 |
| 5 | notice | 정상이지만 알릴 만하다 |
| 6 | info | 정보 |
| 7 | debug | 디버깅 |

분류는 0부터 23까지 있는데, 서버를 보면서 자주 만나는 것은 이 정도다.

| 번호 | 분류 | 무엇에 관한 것 |
|---:|---|---|
| 0 | kern | 커널 |
| 2 | mail | 메일 |
| 3 | daemon | 그 밖의 데몬 |
| 4 | auth | 인증. `su`의 결과 |
| 9 | cron | 예약 작업 |
| 10 | authpriv | 인증 가운데 아무나 보면 안 되는 것 |
| 16~23 | local0~local7 | 장비와 프로그램이 골라 쓰는 빈자리 |

로그를 네트워크로 보낼 때는 이름 대신 두 번호를 하나로 합쳐 메시지 맨 앞에 붙인다. 분류 번호에 8을 곱하고 등급 번호를 더한 값으로, PRI라고 한다. 실습 서버에서 local4의 notice로 한 줄을 보내 받아 보니 `<165>Dec 22 16:38:09 web test: hello`였다. 거꾸로 풀 때는 8로 나눈다. 165를 8로 나누면 몫이 20이고 나머지가 5이므로, 20번 분류 local4와 5번 등급 notice가 나온다.

### 설정 한 줄 읽기

창구의 규칙은 [`/etc/rsyslog.conf`](https://man7.org/linux/man-pages/man5/rsyslog.conf.5.html)에 있다. 한 줄은 `분류.등급`과 적을 곳의 두 칸이다. 록키 리눅스 9에 처음부터 들어 있는 규칙 가운데 다섯 줄을 옮겼다.

```text
*.info;mail.none;authpriv.none;cron.none   /var/log/messages
authpriv.*                                 /var/log/secure
mail.*                                     -/var/log/maillog
cron.*                                     /var/log/cron
*.emerg                                    :omusrmsg:*
```

첫 줄은 모든 분류의 info 이상을 messages에 적되, 메일과 authpriv와 cron은 빼라는 말이다. `none`이 빼라는 표시다. 둘째 줄은 authpriv를 등급에 상관없이 secure로 보낸다. sshd가 남긴 실패가 secure에 있는 까닭이 이 줄이다. 셋째 줄에서 파일 앞의 `-`는 한 줄마다 디스크에 쓰지 말고 모아서 쓰라는 뜻이다. 마지막 줄은 시스템을 쓸 수 없을 만큼 급한 일을 로그인해 있는 모두의 화면에 띄운다. 옛 문법으로는 적을 곳에 `*`만 적는데 뜻은 같다.

등급을 하나만 적어도 그보다 급한 것까지 함께 걸린다. 메일 분류로 crit, err, warning, info를 하나씩 보내고 무엇이 적히는지 보았다.

| 적은 규칙 | 파일에 적힌 등급 |
|---|---|
| `mail.err` | crit, err |
| `mail.=err` | err |
| `mail.*;mail.!err` | warning, info |

`err`는 err 이상이라는 뜻이고, 그 등급만 고르려면 앞에 `=`를, 그 이상을 빼려면 `!`를 붙인다. 규칙을 고친 뒤에는 `systemctl restart rsyslog`로 다시 띄우고, `logger -p mail.err "test"`처럼 시험 삼아 한 줄을 보내 원하는 파일에 적히는지 확인한다.

### 다른 서버에 사본 두기

root를 얻은 사람은 `/var/log/secure`도 고칠 수 있다. 자기가 남긴 줄을 지우고 나가면 그 서버에는 증거가 없다. 그래서 적는 즉시 다른 서버로 한 부를 더 보낸다. 새싹농장에서는 `log`(192.168.20.30)가 이 일을 맡고, `web`의 규칙에는 한 줄만 더하면 된다.

```text
*.*   @@192.168.20.30:514
```

적을 곳에 `@`를 붙인 주소를 쓰면 그 서버로 보낸다. `@` 하나는 UDP, 둘은 TCP다. UDP는 가다가 사라져도 모르고, TCP는 받았는지 확인하며 보낸다([46장](/study/infosec-engineer/46-tcp-udp)). 둘 다 514번 포트를 쓰고 내용을 감추지 않으므로, 믿을 수 없는 네트워크를 지난다면 [6514번 포트의 TLS](https://www.rfc-editor.org/rfc/rfc5425.html)로 감싼다.

받는 `log`에는 문을 열어 주는 두 줄을 적는다. `module(load="imtcp")`가 TCP로 받는 모듈을 부르고, `input(type="imtcp" port="514")`가 514번 포트를 연다. 이렇게 이어 놓은 실습 서버에서 한 줄을 남긴 다음, 보낸 쪽의 secure를 통째로 비워 보았다. 보낸 쪽은 0바이트가 됐지만 받은 쪽에는 그 줄이 그대로 있었다.

요즘 리눅스에서는 systemd의 journald가 서비스들의 말을 먼저 받는다. 받은 말을 이진 파일로 모아 두고 rsyslogd에도 넘겨준다. 이 파일은 [`journalctl`](https://man7.org/linux/man-pages/man1/journalctl.1.html)로 본다. `-u sshd`는 서비스를, `-p err`은 등급을, `--since`는 시각을 고르는 옵션이다.

## 3. 로그 순환과 시간 맞추기

로그는 쌓이기만 한다. 그냥 두면 언젠가 디스크를 가득 채우고, 그때부터는 서비스도 멈추고 새 로그도 적히지 않는다. 그렇다고 비워 버리면 지난달의 일을 찾을 수 없다. 그래서 때가 되면 쓰던 파일을 옆으로 치우고 새 파일에 적기 시작하며, 치운 것은 오래된 것부터 버린다. 이것이 로그 순환(log rotation)이고 리눅스에서는 [`logrotate`](https://man7.org/linux/man-pages/man8/logrotate.8.html)가 맡는다. 주문 사이트의 접근 로그에 다음과 같이 적었다고 하자.

```text
/var/log/farm-access.log {
    weekly
    rotate 3
    compress
    delaycompress
    create 0600 root root
    missingok
    notifempty
}
```

`weekly`는 한 주에 한 번 돌리라는 말이고, `rotate 3`은 옛 파일을 세 벌까지 남기라는 말이다. 다섯 주 치를 돌려 보니 남은 파일은 이 네 개였다.

![이번 주 로그가 한 주마다 1, 2, 3번으로 밀려나고 네 번째 주에 버려지는 그림](/images/study-infosec-engineer/35-logrotate-light.png)
![이번 주 로그가 한 주마다 1, 2, 3번으로 밀려나고 네 번째 주에 버려지는 그림](/images/study-infosec-engineer/35-logrotate-dark.png)

돌릴 때마다 한 칸씩 오른쪽으로 밀리고, 세 벌을 넘긴 것은 버려진다. 그러니 남는 기간은 주기에 `rotate`의 수를 곱한 것이다. 여기서는 지난 세 주다. `monthly`에 `rotate 6`이면 여섯 달, 1년을 남기려면 `monthly`에 `rotate 12`가 필요하다. `weekly`에 `rotate 52`로 적으면 364일이라 하루가 모자란다. 개인정보를 다루는 시스템의 접속기록처럼 법이 보관 기간을 정한 로그([93장](/study/infosec-engineer/93-privacy-law-safeguards))는 이 셈부터 해 본다.

나머지 낱말은 돌리는 방법을 정하고, 실기에서 빈칸으로 나온 적이 있다. `compress`는 옛 파일을 압축하는데, `delaycompress`가 함께 있으면 바로 앞 파일의 압축은 한 번 미룬다. 프로그램이 그 파일에 아직 쓰고 있을 수 있기 때문이다. `create 0600 root root`는 새로 만들 파일의 권한과 소유자다. `missingok`와 `notifempty`는 파일이 없거나 비었으면 그냥 넘어가라는 말이다. 주기 대신 크기로 돌리려면 `size 100M`을 적고, 돌린 뒤에 실행할 명령이 있으면 `postrotate`와 `endscript` 사이에 적는다.

전체 설정은 `/etc/logrotate.conf`에, 서비스마다의 설정은 `/etc/logrotate.d/`에 있다. 록키 리눅스 9는 `dateext`가 켜져 있어서 번호 대신 돌린 날짜가 붙는다. 일요일인 12월 20일에 돌린 secure는 `secure-20261220`이 된다. 5절에서 이 이름이 필요하다.

### 지우지 못하게 지키기

옛 로그는 순환이 버리지만, 버릴 때가 되기 전에 누가 손대는 것은 막아야 한다. 로그 파일은 root만 쓰게 하고, 32장에서 본 `chattr +a`를 걸어 끝에 덧붙이기만 되게 한다. 여기까지는 root를 빼앗기면 풀린다. 그래서 2절의 로그 서버에 사본을 두고, 더 확실히 하려면 WORM(Write Once Read Many) 매체에 옮긴다. 한 번 쓰면 고치거나 지울 수 없고 읽기만 되는 저장 매체다. 미국의 보안 통제 목록인 [NIST SP 800-53](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final)에도 감사 기록을 이런 매체에 적는 항목(AU-9(1))이 있다.

### 시계 맞추기

사본을 모았다고 바로 견줄 수 있는 것은 아니다. `web`의 시계가 7분 빠르면, `web`에서 먼저 일어난 일이 기록에서는 `db`의 일보다 뒤에 오기도 한다. 그래서 서버들은 123번 포트(UDP)를 쓰는 NTP(Network Time Protocol)로 같은 곳에 시계를 맞춘다. 리눅스에서는 chrony가 이 일을 하고, 시각을 물어볼 서버를 `/etc/chrony.conf`에 적는다. 새싹농장에서는 `log`가 바깥의 표준시에 맞추고, 다른 서버는 모두 `log`에 맞춘다.

```text
# grep ^server /etc/chrony.conf
server 192.168.20.30 iburst
# chronyc sources
MS Name/IP address         Stratum Poll Reach LastRx Last sample
===============================================================================
^* 192.168.20.30                 3   6    17     6   -706ns[-1070ns] +/- 9606ns
```

별표(`*`)가 붙은 줄이 지금 맞추고 있는 서버다. 예전에 쓰던 `ntpd`와 `/etc/ntp.conf`는 레드햇 계열 8판부터 없어졌다. 윈도우에서는 `w32tm /query /status`로 확인한다. 시계뿐 아니라 시간대도 맞춘다. syslog의 줄에는 시간대가 적히지 않아서, 한 대는 한국 시각이고 한 대는 세계 표준시(UTC)이면 같은 일이 아홉 시간 떨어져 보인다.

상세가이드(2026년판)에서는 시각 맞추기가 U-65, 무엇을 로그로 남길지가 U-66, 로그 디렉터리에 든 로그 파일의 소유자와 권한(root, 644 이하)이 U-67이다.

## 4. 윈도우 이벤트 로그

새싹농장의 서버 가운데 `dc`와 `file`은 윈도우다. 여기에는 `grep`으로 훑을 글 파일이 없다. 윈도우는 일어난 일을 사건 하나하나로 적고, 종류마다 번호를 붙인다. 이 번호가 **이벤트 ID**다. 로그온에 실패하면 한국어 윈도우든 영어 윈도우든 4625다. 그러니 번호를 알면 긴 설명을 읽지 않고도 찾던 일을 골라낼 수 있다.

사건은 성격에 따라 [세 로그](https://learn.microsoft.com/en-us/windows/win32/eventlog/eventlog-key)에 나뉘어 담긴다. 이벤트 뷰어의 왼쪽 목록에 보이는 이름들이다.

- 시스템(System): 드라이버나 서비스 같은 윈도우의 구성 요소가 적는다. 부팅할 때 드라이버가 올라오지 못한 일이 여기에 있다.
- 응용 프로그램(Application): 그 위에서 도는 프로그램이 적는다. DB가 파일을 읽다 낸 오류가 여기에 있고, 무엇을 적을지는 만든 사람이 정한다.
- 보안(Security): 로그온, 계정을 만들고 지운 일처럼 감사하기로 한 일이 적힌다. 무엇을 남길지는 감사 정책이 정한다([30장](/study/infosec-engineer/30-windows-hardening)).

파일은 `%SystemRoot%\System32\winevt\Logs`에 `Security.evtx` 같은 이름으로 있다. 유닉스의 wtmp처럼 이진 파일이라 이벤트 뷰어나 `wevtutil`로 연다.

### 사건 하나 읽기

월요일 아침 `file` 서버의 보안 로그에 [4625](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4625)가 하나 남았다. 볼 칸만 남긴 예시다.

```text
Event ID 4625: An account failed to log on.
  Logon Type:              3
  Account Name:            junho
  Status:                  0xC000006D
  Sub Status:              0xC000006A
  Source Network Address:  192.168.30.37
```

누가(`Account Name`), 어디서(`Source Network Address`)는 바로 읽힌다. 어떻게 들어오려 했는지는 로그온 유형(`Logon Type`)이 말해 준다.

| 유형 | 이름 | 보기 |
|---:|---|---|
| 2 | 대화형 | 그 컴퓨터 앞에 앉아서 |
| 3 | 네트워크 | 공유 폴더를 열 때 |
| 4 | 일괄 | 예약 작업이 돌 때 |
| 5 | 서비스 | 서비스가 시작될 때 |
| 7 | 잠금 해제 | 잠긴 화면을 풀 때 |
| 10 | 원격 대화형 | 원격 데스크톱으로 |

왜 실패했는지는 `Status`보다 `Sub Status`가 자세하다. `0xC000006A`는 비밀번호가 틀린 것이고, `0xC0000064`는 그런 계정이 없는 것이다. 유닉스의 `invalid user`와 같은 구실을 한다. 잠긴 계정이면 `0xC0000234`가 나온다. 192.168.30.37은 사무실에 있는 준호의 PC다. 그러니 이 사건은 준호가 자기 PC에서 공유 폴더를 열다가 비밀번호를 한 번 틀린 것이다. 하나라면 흔한 일이다. 성공을 알리는 4624에도 이름, 유형, 주소의 세 칸이 있어서, 새벽에 들어온 계정이 어디서 왔는지도 똑같이 읽는다.

### 이벤트 ID를 이어 읽기

4625는 그런 번호 가운데 하나다. 침입을 조사할 때는 로그온, 계정, 프로세스, 그리고 로그 자체에 생긴 일을 알리는 번호부터 찾는다.

| ID | 뜻 |
|---|---|
| 4624, 4625 | 로그온 성공, 실패 |
| 4634 | 로그오프 |
| 4648 | 다른 계정의 이름과 비밀번호를 적어 로그온 |
| 4672 | 관리자 권한이 붙은 로그온 |
| 4740 | 계정 잠김 |
| 4720, 4726 | 계정 만들기, 지우기 |
| 4732 | 로컬 그룹에 구성원 넣기 |
| 4688 | 프로세스 시작 |
| 4698 | 예약 작업 만들기 |
| 7045 | 서비스 설치(시스템 로그) |
| 4719 | 감사 정책 바꾸기 |
| 1102 | 보안 로그 지우기 |

번호 하나로는 공격인지 알 수 없다. 소라가 관리자로 로그온해도 4672가 뜨고, 새 직원이 오면 4720이 뜬다. 침입은 번호가 이어지는 차례에서 드러난다. 뚫린 서버라면 이런 모양이 된다.

```text
02:11  4625 (31건)   같은 바깥 주소, 유형 10
02:19  4624          같은 주소, 유형 10
02:19  4672          관리자 권한
02:24  4720          새 계정을 만듦
02:24  4732          그 계정을 Administrators 그룹에 넣음
02:40  1102          보안 로그를 지움
```

원격 데스크톱으로 비밀번호를 거듭 넣어 들어왔고, 다시 들어올 관리자 계정을 만든 다음 로그를 지웠다. 그런데 로그를 지우면 지웠다는 사건이 새로 적힌다. 지운 계정의 이름까지 남으므로 1102는 하나만 떠도 [까닭을 조사한다](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-1102).

::: warning 교재와 지금이 다른 것
윈도우 XP와 서버 2003까지는 로그온 성공이 528, 실패가 529, 계정 만들기가 624, 로그 지우기가 517이었다. 윈도우 비스타와 서버 2008부터 [번호가 바뀌어](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor) 4624, 4625, 4720, 1102가 됐다. 대체로 옛 번호에 4096을 더한 값이고(528 + 4096 = 4624), 로그 지우기만 이 셈에서 벗어난다. 시험에서는 지금 번호로 답한다.
:::

### 로그의 크기와 다른 자리

이벤트 로그는 파일의 최대 크기를 정해 두고 쓴다. 얼마로 정할지는 한 건의 크기에 하루 건수와 보관할 날수를 곱하면 나온다. 하루에 12,800건이 쌓이고 한 건이 512바이트라면 하루 치는 12,800 × 512 ÷ 1,024 = 6,400KB다. 30일을 남기려면 6,400 × 30 = 192,000KB가 필요하다. 이 값은 이벤트 뷰어에서 보안 로그의 속성을 열고 최대 로그 크기에 적는다.

파일이 꽉 찼을 때 할 일도 거기서 셋 가운데 고른다. 오래된 것부터 덮어쓰거나, 꽉 찬 파일을 따로 보관하고 새로 적거나, 덮어쓰지 않고 멈춘다. 마지막을 고르면 사람이 지울 때까지 새 사건이 버려진다. 점검 기준의 값은 30장에서 본다.

이벤트 로그가 아니라 글 파일로 남는 것도 있다. 자리를 묻는 문제가 실기에 두 번 나왔다.

- 웹 서버 IIS의 접근 로그: [`%SystemDrive%\inetpub\logs\LogFiles`](https://learn.microsoft.com/en-us/iis/configuration/system.applicationhost/sites/sitedefaults/logfile/)
- IIS에 닿기 전에 커널이 처리한 HTTP 오류: [`%SystemRoot%\System32\LogFiles\HTTPERR`](https://learn.microsoft.com/en-us/windows/win32/http/configuring-http-server-api-error-logging)
- DHCP 서버가 주소를 빌려준 기록: [`%windir%\System32\Dhcp`](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/dd183591(v=ws.10))

## 5. 로그로 침입 흔적 찾기

이제 `sysmon`으로 돌아간다. 아는 것은 계정의 이름 하나다. 이름으로 시각을 얻고, 그 시각으로 다른 로그를 연다.

### 이름에서 시각으로

```text
# grep -h sysmon /var/log/secure*
Dec 19 02:36:12 web useradd[4769]: new user: name=sysmon, UID=0, GID=0, home=/root, shell=/bin/bash, from=/dev/pts/1
Dec 19 02:36:40 web passwd: pam_unix(passwd:chauthtok): password changed for sysmon
```

파일 이름 끝에 별표를 붙인 까닭은 3절의 순환 때문이다. 19일의 줄은 일요일에 `secure-20261220`으로 넘어가서, `/var/log/secure`만 뒤지면 아무것도 나오지 않는다. 계정은 토요일 새벽 2시 36분에 생겼고, 만든 사람은 `pts/1` 터미널을 쓰고 있었다.

그 시각에 `pts/1`에 있던 사람은 1절의 `last`가 이미 보여 주었다. 2시 31분부터 2시 47분까지 준호의 계정이 198.51.100.23에서 들어와 있었다. 준호에게 물어보니 그 시간에는 자고 있었다고 한다. 그렇다면 다른 사람이 준호의 계정으로 들어온 것이다. 그 주소가 남긴 줄을 끝에서부터 보자.

```text
# grep 198.51.100.23 /var/log/secure-20261220 | tail -4
Dec 19 02:31:08 web sshd-session[4704]: Failed password for junho from 198.51.100.23 port 51741 ssh2
Dec 19 02:31:12 web sshd-session[4706]: Failed password for junho from 198.51.100.23 port 51770 ssh2
Dec 19 02:31:18 web sshd-session[4708]: Accepted password for junho from 198.51.100.23 port 51799 ssh2
Dec 19 02:47:52 web sshd-session[4712]: Disconnected from user junho 198.51.100.23 port 51799
```

몇 초 간격으로 틀리다가 들어왔다. 몇 번이나 넣어 보았는지는 주소마다 실패를 세면 나온다.

```text
# grep "Failed password" /var/log/secure-20261220 | awk '{print $(NF-3)}' | sort | uniq -c | sort -rn
    403 198.51.100.23
     12 198.51.100.141
      3 192.168.40.15
      1 192.168.30.11
```

명령은 왼쪽부터 읽는다. `grep`이 실패한 줄만 고르면, `awk`가 뒤에서 넷째 칸인 주소만 뽑는다. `NF`가 한 줄의 칸 수라서 `NF-3`은 마지막에서 세 칸 앞이다. `sort`가 같은 주소끼리 모으고 `uniq -c`가 묶어서 센 다음, 끝의 `sort -rn`이 많은 것부터 늘어놓는다. 칸을 뽑는 데는 `cut`도 쓴다. 필기에 로그를 분석하는 명령으로 나온 것도 이 다섯이다.

아래의 두 주소는 준호와 소라가 손으로 틀린 것이니 넘어가고, 둘째 주소는 열두 번 두드리다 들어오지 못하고 떠났다. 남은 것은 혼자서 403번을 틀린 맨 위의 주소다. 같은 방법으로 계정을 세어 보니 root가 158번, 준호가 63번, 소라가 52번이고, 나머지 130번은 `admin`이나 `test`처럼 서버에 없는 이름이었다. 흔한 이름과 직원의 이름을 섞어 [22장](/study/infosec-engineer/22-access-control-attacks)의 사전 공격을 걸었고, 준호의 비밀번호가 걸려든 것이다.

### 들어와서 한 일

```text
# grep "su:" /var/log/messages-20261220
Dec 19 02:33:05 web su: FAILED SU (to root) junho on pts/1
Dec 19 02:33:22 web su: FAILED SU (to root) junho on pts/1
Dec 19 02:33:41 web su: (to root) junho on pts/1
```

이번에는 secure가 아니라 messages를 열었다. `su`는 결과를 authpriv가 아닌 auth로 보내므로, 2절의 첫 규칙에 걸려 messages에 적힌다. PAM이 따로 남기는 `pam_unix(su-l:session)` 같은 줄은 authpriv라서 secure에 적힌다. 두 번 틀린 뒤 세 번째에 root가 됐다. root의 비밀번호까지 쉽게 맞힐 수 있는 것이었다.

`web`에는 다행히 프로세스 회계가 켜져 있었다. `lastcomm`이 보여 준 그 시간의 줄이다. 최근 것이 위에 온다.

```text
chmod                  root     pts/1      0.00 secs Sat Dec 19 02:41
cp                     root     pts/1      0.00 secs Sat Dec 19 02:41
mkdir                  root     pts/1      0.00 secs Sat Dec 19 02:41
passwd           S     root     pts/1      0.02 secs Sat Dec 19 02:36
useradd          S     root     pts/1      0.01 secs Sat Dec 19 02:36
su               S     root     pts/1      0.00 secs Sat Dec 19 02:33
```

명령, 표시, 계정, 터미널, CPU를 쓴 시간, 시작한 때의 차례다. 표시 칸의 `S`는 root의 권한을 썼다는 뜻이다. root로 돌았어도 그 권한이 필요 없는 일이었으면 붙지 않는다. 명령의 이름만 남고 인자는 남지 않아서 무엇에 `chmod`를 걸었는지는 이 줄만으로 알 수 없다. 그런데 32장에서 찾은 `/var/tmp/.font/sh`가 생긴 시각이 바로 2시 41분이었다. SetUID가 붙은 그 셸도 이때 만들어 둔 것이다.

네 로그의 줄을 시각 순서로 한 줄에 세우면 그날 밤이 보인다.

![secure, wtmp, messages, pacct의 기록을 02시 09분부터 02시 47분까지 시각 순서로 늘어놓은 시간표](/images/study-infosec-engineer/35-intrusion-timeline-light.png)
![secure, wtmp, messages, pacct의 기록을 02시 09분부터 02시 47분까지 시각 순서로 늘어놓은 시간표](/images/study-infosec-engineer/35-intrusion-timeline-dark.png)

어느 로그도 혼자서는 이 이야기를 다 알지 못한다. 시각과 `pts/1`이라는 터미널이 네 조각을 이어 준 것이다. 33장에서 건 대책이 어디를 끊는지도 보인다. 다섯 번 틀리면 잠그는 설정이 그때 있었다면 2시 31분까지 가지 못했고, `su`를 wheel 그룹으로 좁혀 두었다면 2시 33분에 멈췄다.

소라는 로그부터 다른 곳에 복사해 두고 준호와 root의 비밀번호를 바꾼 다음, `sysmon`과 셸 파일을 지웠다. 이 주소는 1장에서 주문 관리 화면에 admin으로 들어온 주소이기도 하다. 서버 한 대의 로그로 말할 수 있는 것은 여기까지다. 방화벽과 웹 서버의 기록까지 맞춰 읽는 법은 [79장](/study/infosec-engineer/79-log-correlation)에서, 증거를 지키며 조사하고 알리는 절차는 [80장](/study/infosec-engineer/80-incident-response)에서 이어진다.

### 잠금이 켜진 서버의 로그

33장의 `pam_faillock`을 켠 서버에 틀린 비밀번호를 다섯 번 넣고, 여섯 번째에 맞는 비밀번호를 넣어 보았다. 끝의 석 줄이다.

```text
Dec 22 16:41:03 web sshd-session[23339]: pam_faillock(sshd:auth): Consecutive login failures for user junho account temporarily locked
Dec 22 16:41:05 web sshd-session[23339]: Failed password for junho from 198.51.100.23 port 44592 ssh2
Dec 22 16:41:10 web sshd-session[23408]: Failed password for junho from 198.51.100.23 port 44600 ssh2
```

다섯 번째에 계정을 잠갔다는 줄이 나온다. 마지막 줄은 맞는 비밀번호였는데도 똑같이 `Failed`로 적혔다. 잠긴 뒤에는 이 줄만 보고 비밀번호가 맞았는지 가릴 수 없으므로, `locked`를 먼저 찾아 어느 계정이 언제 잠겼는지부터 본다.

### 모양으로 공격 가르기

실패가 어떤 모양으로 모여 있는지를 보면 무엇을 노리는지 짐작할 수 있다.

| 로그의 모양 | 짐작할 수 있는 것 |
|---|---|
| 한 계정에 실패가 쏟아진다 | 무차별 대입, 사전 공격 |
| 여러 계정에 한두 번씩 실패한다 | 비밀번호 스프레이 |
| `invalid user`가 이름을 바꿔 가며 나온다 | 있는 계정 이름 찾기 |
| 실패가 이어지다 `Accepted`가 나온다 | 뚫렸다 |
| 낯선 주소나 시각에 `Accepted`만 있다 | 훔친 비밀번호 |

비밀번호 스프레이는 흔한 비밀번호 하나를 여러 계정에 한 번씩 넣는다. 계정마다 틀린 횟수를 세는 잠금에는 걸리지 않으므로, 앞에서처럼 주소로 모아 세어야 드러난다.

빈 곳도 살핀다. root를 얻은 사람은 로그도 지울 수 있기 때문이다. 한 시간대만 줄이 없거나, 어제까지 크던 파일이 0바이트이거나, secure에는 로그인이 있는데 `last`에는 없으면 누가 손을 댔는지 의심한다. 다만 마지막 경우에는 다른 까닭도 있다. `scp`나 `sftp`처럼 터미널을 열지 않는 접속은 원래 wtmp에 적히지 않는다. 실습 서버에서도 이런 접속은 secure에만 남았다.

사람이 날마다 모든 줄을 읽을 수는 없다. 그래서 로그를 지켜보다가 정해 둔 무늬가 나오면 알려 주는 도구를 쓴다. 시험에는 [Swatch](https://manpages.ubuntu.com/manpages/jammy/man1/swatchdog.1p.html)라는 이름이 나왔다. 여러 서버의 로그를 모아 한꺼번에 살피는 관제 제품은 [63장](/study/infosec-engineer/63-endpoint-soc)에서 다루고, 어떤 일에 알림을 걸지는 보안 스터디의 [27장](/study/security/27-detection)에 풀어 두었다.

::: tip 핵심 정리
- 지금 들어와 있는 사람은 utmp(`who`, `w`), 지난 로그인과 재부팅은 wtmp(`last`), 실패는 btmp(`lastb`), 계정마다 마지막 로그인은 lastlog, 실행한 명령은 pacct(`lastcomm`)다. 모두 이진 파일이다.
- syslog의 등급은 0번 emerg부터 7번 debug까지이고 작을수록 급하다. `mail.err`는 err 이상, `mail.=err`는 err만, `mail.none`은 빼라는 뜻이다. PRI는 분류 번호 × 8 + 등급 번호다.
- 로그 서버로 보낼 때 `@`는 UDP, `@@`는 TCP이고 514번 포트를 쓴다. 침입한 사람이 로그를 지워도 사본이 남는다.
- 로그가 남는 기간은 주기에 `rotate`의 수를 곱한 것이다. 견주려면 시계도 같아야 한다.
- 윈도우는 4624 성공, 4625 실패, 4672 관리자 권한, 4720 계정 만들기, 7045 서비스 설치, 1102 로그 지우기다. 로그온 유형 3은 네트워크, 10은 원격 데스크톱이다.
- 실패가 이어지다 `Accepted`가 나오면 뚫린 것이다. 그 시각과 터미널로 다른 로그를 이어 읽는다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2025년 2회 실기 단답형 3점
유닉스의 로그인 기록은 이진 파일이라서 짝이 되는 명령으로 읽는다. `who`는 (ㄱ) 파일을, `last`는 (ㄴ) 파일을, `lastb`는 (ㄷ) 파일을 읽는다. 빈칸에 들어갈 파일의 이름을 적어라.

답: ㄱ = utmp | /var/run/utmp | /run/utmp | utmpx / ㄴ = wtmp | /var/log/wtmp | wtmpx / ㄷ = btmp | /var/log/btmp

지금 들어와 있는 사람은 utmp, 드나든 기록은 wtmp, 실패한 로그인은 btmp다. btmp의 b를 나쁜(bad) 로그인으로 기억하면 쉽다.

세 이름은 가운데가 같아 바꿔 쓰기 쉽다. utmp는 나가면 빠지고 wtmp는 쌓이기만 한다는 차이로 가른다. 실패한 기록을 솔라리스로 물으면 loginlog, AIX로 물으면 failedlogin이다(1절).
:::

::: quiz 기출 2026년 4회 실기 단답형 3점
출판사의 서버에서 `last -5`를 친 결과다. 이 서버는 12월 (ㄱ)일에 다시 켜졌다. 다시 켜진 기록만 골라 보려면 (ㄴ)(이)라고 친다. 이 기록이 담긴 파일은 (ㄷ)이다. 빈칸을 채워라.

```text
edit1    pts/0        192.168.7.21     Mon Dec 21 08:58 - 18:04  (09:06)
root     tty1                          Sun Dec 20 03:15 - 03:40  (00:25)
reboot   system boot  5.14.0-741.37.1. Sun Dec 20 03:12   still running
edit2    pts/1        192.168.7.35     Fri Dec 18 17:20 - crash (1+09:51)
edit1    pts/0        192.168.7.21     Fri Dec 18 09:02 - 18:11  (09:08)
```

답: ㄱ = 20 | 20일 / ㄴ = last reboot / ㄷ = wtmp | /var/log/wtmp

`reboot`로 시작하는 줄이 서버가 켜진 기록이다. 12월 20일 3시 12분에 켜졌고, `still running`은 그 뒤로 꺼진 적이 없다는 뜻이다.

넷째 줄의 `crash`는 덤으로 알아 둔다. edit2가 나갔다는 기록이 없는 채로 서버가 다시 켜졌다는 표시라, 정상으로 끄지 않고 갑자기 멈췄다는 단서가 된다(1절).
:::

::: quiz 기출 2023년 1회 필기
어느 출판사의 리눅스 서버에 누군가 들어온 흔적이 있다. 담당자가 알고 싶은 것과 쓸 명령을 짝지어 적었다. **틀린** 것은?

1. 이번 달에 서버가 다시 켜진 적이 있는지: `last reboot`
2. 지난밤 비밀번호를 틀린 접속이 어디서 왔는지: `lastb`
3. 지금 서버에 들어와 있는 사람이 누구인지: `lastlog`
4. 편집팀의 계정이 어제 어떤 명령을 실행했는지: `lastcomm`

답: 3

지금 들어와 있는 사람은 utmp에 적히고 `who`나 `w`로 본다. `lastlog`는 계정마다 가장 최근에 들어온 때를 하나씩 보여 줄 뿐이라, 그 사람이 아직 안에 있는지는 알려 주지 않는다.

이름이 비슷한 `last`는 wtmp에 쌓인 모든 로그인을, `lastlog`는 계정마다 마지막 하나만 보여 준다. 4번의 `lastcomm`은 프로세스 회계를 미리 켜 두었을 때만 답을 준다(1절).
:::

::: quiz 기출 2020년 1회 필기
협력사 포털의 접근 로그를 달마다 새 파일로 바꾸고, 옛 로그는 열두 달 치만 남기려고 한다. 빈칸에 넣을 것은?

```text
/var/log/portal/access.log {
    monthly
    (        )
    compress
    missingok
    create 0600 root root
}
```

1. `rotate 1`
2. `rotate 12`
3. `size 12M`
4. `delaycompress`

답: 2

남는 기간은 주기에 `rotate`의 수를 곱한 것이다. `monthly`에 `rotate 12`면 옛 파일이 열두 벌, 곧 열두 달 치가 남는다. 주기가 `weekly`였다면 같은 12가 열두 주밖에 되지 않는다.

3번의 `size`는 얼마나 남길지가 아니라 언제 돌릴지를 크기로 정하는 낱말이다. 넣으면 달마다 돌린다는 조건을 밀어낸다. 4번은 바로 앞 파일의 압축을 한 번 미룰 뿐이다(3절).
:::

::: quiz 기출 2015년 2회 필기
리눅스 서버의 `/etc/rsyslog.conf`에서 뽑은 규칙이다. sshd가 분류 authpriv, 등급 info로 보낸 줄은 어디에 적히는가?

```text
*.info;mail.none;authpriv.none;cron.none   /var/log/messages
authpriv.*                                 /var/log/secure
mail.*                                     -/var/log/maillog
*.emerg                                    :omusrmsg:*
```

1. `/var/log/secure`에만
2. `/var/log/messages`에만
3. `/var/log/messages`와 `/var/log/secure` 두 곳에
4. 로그인해 있는 모든 사용자의 화면에

답: 1

첫 줄의 `*.info`만 보면 걸릴 것 같지만, 뒤에 붙은 `authpriv.none`이 이 분류를 뺐다. 둘째 줄의 `authpriv.*`는 등급을 가리지 않고 받으므로 secure에만 적힌다. 4번은 emerg 등급에만 해당한다.

한 줄은 무엇에 관한 일인지(facility), 얼마나 급한지(priority), 어디에 적을지(action)의 차례다. 이 규칙대로 적는 데몬의 이름을 물으면 예전 것은 `syslogd`, 지금 것은 `rsyslogd`로 답한다(2절).
:::

::: quiz 기출 2021년 1회 필기
윈도우 서버에서 세 가지 일이 일어났다. 저마다 적히는 이벤트 로그를 차례로 이은 것은?

- (ㄱ) 부팅할 때 저장 장치의 드라이버가 올라오지 못했다.
- (ㄴ) 회계 프로그램이 자료 파일을 열다가 오류를 냈다.
- (ㄷ) 누군가 틀린 비밀번호로 로그온하려 했다.

1. 보안, 시스템, 응용 프로그램
2. 응용 프로그램, 시스템, 보안
3. 시스템, 보안, 응용 프로그램
4. 시스템, 응용 프로그램, 보안

답: 4

드라이버와 서비스처럼 윈도우를 이루는 것의 일은 시스템 로그에, 그 위에서 도는 프로그램의 일은 응용 프로그램 로그에 적힌다. 로그온과 계정의 변화처럼 감사하기로 한 일은 보안 로그에 적힌다.

(ㄱ)과 (ㄴ)은 둘 다 오류지만 적은 쪽이 다르다. 오류인지가 아니라 누가 적었는지로 가른다. (ㄷ)은 보안 로그에 4625로 남는다(4절).
:::

::: quiz 기출 2025년 2회 실기 실무형 16점
어느 병원의 윈도우 서버에는 보안 로그가 하루 평균 40,000건 쌓이고, 한 건의 크기는 평균 512바이트다. 이 로그를 90일 동안 남기려고 한다. 1KB는 1,024바이트로 셈한다. 물음에 답하라.

1. 하루에 쌓이는 로그의 크기를 KB로 구하라.
2. 90일 치를 담으려면 최대 로그 크기를 몇 KB로 정해야 하는지 구하라.
3. 이 값을 이벤트 뷰어의 어디에서 정하는지 쓰라.
4. 로그가 최대 크기에 이르렀을 때 고를 수 있는 동작 세 가지를 쓰고, 옛 사건과 새 사건을 모두 잃지 않는 것이 어느 것인지 까닭과 함께 쓰라.

답: 서술

1. 40,000 × 512 ÷ 1,024 = 20,000KB
2. 20,000 × 90 = 1,800,000KB
3. 이벤트 뷰어의 Windows 로그에서 보안을 골라 속성을 열고, 최대 로그 크기(KB)에 1,800,000을 적는다.
4. 오래된 사건부터 덮어쓰기, 꽉 찬 로그를 보관하고 새로 적기, 덮어쓰지 않기다. 보관하고 새로 적기를 고른다. 덮어쓰면 옛 사건이 사라지고, 덮어쓰지 않으면 사람이 지울 때까지 새 사건이 버려진다. 보관하면 꽉 찬 파일을 따로 떼어 두므로 둘 다 남는다.

채점 기준(4점씩)

- 1번: 하루 크기를 20,000KB로 구했다. 식이 맞고 셈이 틀리면 2점이다.
- 2번: 90일 크기를 1,800,000KB로 구했다. 1번에서 틀린 값에 90을 바르게 곱했으면 2점이다.
- 3번: 보안 로그의 속성과 최대 로그 크기를 썼다. 하나를 빠뜨리면 2점이다.
- 4번: 세 동작을 쓰고, 보관을 고른 까닭을 썼다. 동작만 쓰면 2점이다.

KB와 바이트를 섞어 1,024로 나누는 것을 빠뜨리기 쉽다. 단위를 줄마다 적으며 셈한다.
:::

### 예상 문제

::: quiz 예상 필기
온라인 상점의 서버에 남은 기록이다. 바르게 읽은 것은?

```text
Dec 21 22:40:03 shop sshd[5120]: Failed password for sales1 from 198.51.100.90 port 50110 ssh2
Dec 21 22:40:41 shop sshd[5124]: Failed password for sales2 from 198.51.100.90 port 50118 ssh2
Dec 21 22:41:20 shop sshd[5129]: Failed password for design1 from 198.51.100.90 port 50131 ssh2
Dec 21 22:41:58 shop sshd[5133]: Failed password for design2 from 198.51.100.90 port 50140 ssh2
Dec 21 22:42:36 shop sshd[5138]: Accepted password for ship1 from 198.51.100.90 port 50162 ssh2
```

1. 서버에 없는 이름을 바꿔 가며 넣어 있는 계정을 찾고 있다
2. 계정마다 한 번씩 넣어 보다가 `ship1`로 들어오는 데 성공했다
3. 한 계정에 비밀번호를 계속 넣었지만 아직 들어오지 못했다
4. 세 번 틀리면 잠그게 해 두었다면 들어오기 전에 막혔다

답: 2

주소는 모두 같고 계정은 모두 다르다. 흔한 비밀번호 하나를 여러 계정에 한 번씩 넣는 비밀번호 스프레이의 모양이고, 마지막 줄의 `Accepted`가 성공을 알린다. `invalid user`가 없으니 다섯 이름은 모두 서버에 있는 계정이다.

4번의 잠금은 계정마다 틀린 횟수를 센다. 저마다 한 번씩만 틀렸으므로 잠기는 계정이 없다. 이런 공격은 계정이 아니라 주소로 실패를 모아 세어야 드러난다(5절).
:::

::: quiz 예상 필기
로그 서버가 받은 메시지의 맨 앞에 `<83>`이 붙어 있다. syslog의 분류 번호는 auth가 4, cron이 9, authpriv가 10이다. 이 메시지의 분류와 등급은?

1. auth, notice
2. cron, info
3. authpriv, info
4. authpriv, err

답: 4

맨 앞의 수는 분류 번호에 8을 곱하고 등급 번호를 더한 값이다. 83을 8로 나누면 몫이 10, 나머지가 3이므로 10번 분류 authpriv와 3번 등급 err다.

같은 방법으로 셈하면 auth의 notice는 37, cron의 info는 78, authpriv의 info는 86이 된다. 3번은 분류만 맞혔다. 나머지가 등급이고, 등급은 숫자가 작을수록 급하다(2절).
:::

::: quiz 예상 필기
화물 회사의 윈도우 파일 서버에서 보안 로그의 볼 칸만 뽑았다. 맞게 읽은 것은?

```text
02:11:20  4625  Logon Type 10  backup  198.51.100.140  Sub Status 0xC000006A
          (같은 사건이 02:19까지 31건)
02:19:47  4624  Logon Type 10  backup  198.51.100.140
02:19:47  4672  backup
02:24:10  4720  backup이 svc_update를 만듦
02:24:31  4732  backup이 svc_update를 Administrators에 넣음
02:40:02  1102  backup
```

1. 원격 데스크톱으로 들어와 관리자 계정을 만들고 보안 로그를 지웠다
2. 서버 앞에 앉은 사람이 `backup`으로 로그온해 서비스를 설치했다
3. `backup`은 서버에 없는 계정이라 서른한 번 모두 실패했다
4. 공유 폴더를 여는 접속이 거듭 실패해 `svc_update` 계정이 잠겼다

답: 1

로그온 유형 10은 원격 데스크톱이고 주소는 바깥 것이다. 4625가 이어지다 4624가 나왔으니 비밀번호를 맞혔고, 4672는 그 로그온에 관리자 권한이 붙었다는 뜻이다. 4720으로 계정을 만들고 4732로 관리자 그룹에 넣은 다음 1102로 보안 로그를 지웠다.

2번처럼 서버 앞에 앉았다면 유형이 2이고, 서비스를 설치했다면 시스템 로그에 7045가 남는다. 3번은 하위 상태가 `0xC0000064`일 때의 이야기다. `0xC000006A`는 계정은 있는데 비밀번호가 틀린 것이다(4절).
:::

::: quiz 예상 실기 단답형 3점
리눅스 서버의 `/etc/rsyslog.conf`에 규칙 둘을 더하고 시험해 보려고 한다. 빈칸을 채워라.

- 메일 분류에서 err 등급만 골라 파일에 적는다: `(ㄱ)   /var/log/mail-err.log`
- 모든 로그를 TCP로 192.168.20.30에도 보낸다: `*.*   (ㄴ)`
- 규칙이 적용되는지 보려고 한 줄을 보내 본다: `(ㄷ) -p mail.err "test"`

답: ㄱ = mail.=err / ㄴ = @@192.168.20.30 | @@192.168.20.30:514 / ㄷ = logger

`mail.err`라고만 적으면 err보다 급한 crit, alert, emerg까지 함께 적힌다. 그 등급만 고르려면 앞에 `=`를 붙인다. 로그 서버로 보낼 때 `@`가 하나면 UDP, 둘이면 TCP다.

규칙을 고친 뒤에는 rsyslog를 다시 띄워야 적용된다. `logger`는 분류와 등급을 골라 창구에 한 줄을 넘기는 명령이다(2절).
:::

::: quiz 예상 실기 서술형 12점
어느 연구소의 서버 세 대는 로그를 저마다 자기 디스크에만 남긴다. 한 대가 침입당했는데 그 서버의 `/var/log/secure`는 비어 있었고, 나머지 두 대의 기록은 시각이 서로 7분 어긋나 있었다. 물음에 답하라.

1. 로그를 그 서버 안에만 남길 때 생기는 문제를 이 사건에 비추어 쓰라.
2. 로그가 지워지거나 바뀌지 않게 지키는 방법을 두 가지 쓰고, 저마다 까닭을 쓰라.
3. 시각이 어긋나면 무엇이 곤란한지 쓰고, 맞추는 방법을 쓰라.

답: 서술

1. 침입한 사람이 관리자 권한을 얻으면 그 서버의 로그를 고치거나 지울 수 있다. 사본이 없으므로 누가 언제 어디로 들어와 무엇을 했는지 밝힐 증거가 사라진다.
2. 첫째, 원격 로그 서버를 둔다. 적는 즉시 다른 서버로 보내므로 침입당한 서버의 것을 지워도 사본이 남는다. 둘째, WORM 매체에 옮긴다. 한 번 쓰면 고치거나 지울 수 없어 관리자 권한을 빼앗겨도 바뀌지 않는다.
3. 여러 서버의 기록을 시각으로 이을 때 일의 앞뒤가 뒤바뀌어, 어느 서버가 먼저 뚫렸는지 잘못 판단하게 된다. NTP로 모든 서버의 시계를 같은 서버에 맞춘다. 리눅스에서는 chrony를 쓴다.

채점 기준(4점씩)

- 1번: 관리자 권한을 얻은 사람이 로그를 지울 수 있고, 사본이 없어 증거가 사라진다고 썼다. 하나만 쓰면 2점이다.
- 2번: 방법 두 가지와 까닭을 썼다. 방법 하나와 까닭이 2점이다. 파일에 `chattr +a`를 걸거나 권한을 root로 좁힌다고 써도 인정한다.
- 3번: 순서를 잘못 판단하게 된다는 것과 NTP로 맞춘다는 것을 썼다. 하나만 쓰면 2점이다.
:::

::: quiz 예상 실기 실무형 16점
어느 병원의 리눅스 서버 `emr`에서 모은 기록이다. 간호사가 쓰는 계정 `nurse1`은 평소 병동의 PC 10.20.1.41에서만 쓴다. 시계는 모두 맞다. 물음에 답하라.

```text
[/var/log/secure]
Dec 20 01:14:02 emr sshd[7102]: Failed password for invalid user admin from 198.51.100.66 port 41010 ssh2
Dec 20 01:14:09 emr sshd[7106]: Failed password for nurse1 from 198.51.100.66 port 41034 ssh2
Dec 20 01:14:12 emr sshd[7108]: Failed password for nurse1 from 198.51.100.66 port 41046 ssh2
Dec 20 01:14:16 emr sshd[7110]: Accepted password for nurse1 from 198.51.100.66 port 41058 ssh2
Dec 20 01:15:40 emr su: pam_unix(su-l:session): session opened for user root(uid=0) by nurse1(uid=1010)
Dec 20 01:17:03 emr useradd[7151]: new user: name=support, UID=0, GID=0, home=/root, shell=/bin/bash, from=/dev/pts/2
Dec 20 01:21:55 emr sshd[7113]: Disconnected from user nurse1 198.51.100.66 port 41058

[last nurse1]
nurse1   pts/1        10.20.1.41       Mon Dec 21 08:51 - 17:40  (08:48)
nurse1   pts/0        10.20.1.41       Fri Dec 18 08:55 - 17:31  (08:35)
nurse1   pts/0        10.20.1.41       Thu Dec 17 08:57 - 17:33  (08:36)
```

1. 침입에 쓰인 계정과 출발지 주소, 들어온 시각을 쓰고 침입으로 판단한 근거를 쓰라.
2. 들어온 뒤에 한 일 두 가지를 쓰고, 둘째 일이 왜 위험한지 쓰라.
3. 두 기록을 견주어 어긋난 점을 찾고, 거기서 알 수 있는 것을 쓰라.
4. 바로 할 대응 두 가지와, 3번의 일을 다음에는 알아챌 수 있게 하는 방법 하나를 쓰라.

답: 서술

1. `nurse1`, 198.51.100.66, 12월 20일 1시 14분 16초다. 같은 주소에서 몇 초 간격으로 `Failed password`가 이어지다가 `Accepted password`가 나왔고, 평소 쓰는 10.20.1.41이 아닌 바깥 주소이며, 시각도 새벽이다.
2. `su`로 root가 됐고, `support`라는 계정을 새로 만들었다. 이 계정은 UID가 0이라 이름만 다를 뿐 root와 같다. `nurse1`의 비밀번호를 바꿔도 이 계정으로 다시 들어올 수 있다.
3. secure에는 20일 새벽의 로그인이 있는데 `last`에는 없다. `useradd` 줄의 `from=/dev/pts/2`를 보면 터미널을 연 접속이었으니 wtmp에 남았어야 한다. root를 얻은 사람이 wtmp에서 자기 기록을 지운 것으로 볼 수 있다.
4. `support` 계정을 지우고 `nurse1`과 root의 비밀번호를 바꾼다. 198.51.100.66을 방화벽에서 막고 바깥에서 SSH로 들어오는 길을 좁힌다. 로그를 원격 로그 서버에도 보내 두면 서버 안의 기록이 지워져도 사본과 견주어 알아챌 수 있다.

채점 기준(4점씩)

- 1번: 계정, 주소, 시각을 모두 맞히고 근거를 자료에서 하나 이상 들었다. 근거가 없으면 2점이다.
- 2번: `su`로 root가 된 것과 `support`를 만든 것을 쓰고, UID가 0이라 root와 같다고 썼다. UID를 빠뜨리면 2점이다.
- 3번: `last`에 없다는 것과 wtmp가 지워졌거나 바뀌었다는 것을 썼다. 없다는 것만 쓰면 2점이다.
- 4번: 대응 두 가지와 원격 로그 서버를 썼다. 어느 하나를 빠뜨리면 2점이다. 대응은 로그의 사본 뜨기, 계정 지우기, 비밀번호 바꾸기, 주소 막기, 서버 떼어 놓기 가운데 둘이면 된다. 원격 로그 서버 대신 WORM 매체에 사본을 둔다고 써도 인정한다.

조사할 때는 지우고 바꾸기 전에 로그의 사본부터 떠 둔다. 계정을 먼저 지우면 남은 증거가 흐려진다.
:::

## 다음 챕터

[취약점 점검과 무결성 도구](/study/infosec-engineer/36-scanners-integrity)에서는 로그에 남지 않은 변화를 찾는다. 뚫릴 곳을 먼저 찾아내는 점검 도구와, 몰래 바뀐 파일을 알아채는 도구를 본다.
