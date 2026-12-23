---
title: "유닉스 서버 운영"
description: "오래된 서버 한 대의 열린 포트를 하나씩 닫으며 데몬과 cron, xinetd와 TCP Wrapper, 배너와 패치, r 계열, NFS와 삼바의 설정, 커널 매개변수와 마운트 옵션을 읽고 고친다."
date: 2026-12-22
tags: [정보보안기사, 시스템 보안, 유닉스, cron, xinetd, TCP Wrapper, NFS, 삼바]
prev: /study/infosec-engineer/33-unix-accounts
next: /study/infosec-engineer/35-logs
---

# 유닉스 서버 운영

::: info 학습 목표
- 프로세스 목록에서 데몬과 좀비를 가려내고, 보려는 것에 맞는 명령을 고를 수 있다.
- crontab 한 줄을 읽고 쓰며, 수상한 예약을 근거와 함께 짚을 수 있다.
- xinetd 설정과 `hosts.allow`, `hosts.deny`를 읽고 어떤 접속이 들어오는지 판단할 수 있다.
- 끌 서비스와 남길 서비스를 가르고, NFS와 삼바의 설정에서 위험한 줄을 고칠 수 있다.
- 배너, 패치, 커널 매개변수, 마운트 옵션을 점검하고 고칠 수 있다.
:::

::: tip 시작하기 전에
[31장](/study/infosec-engineer/31-unix-basics)의 `systemctl`, [32장](/study/infosec-engineer/32-unix-permissions)의 SetUID, [33장](/study/infosec-engineer/33-unix-accounts)의 UID를 이어서 쓴다.
:::

농장 현장의 창고에서 [2장](/study/infosec-engineer/02-attacks-and-controls)의 전산망 그림에도 없던 리눅스 서버가 한 대 나왔다. 모종과 비료의 재고를 사무실과 나눠 보려고 회사 초기에 들인 것이다. 재고표를 파일 서버 `file`로 옮기기로 했지만 연말까지는 이 서버를 더 써야 한다. 소라는 이 서버가 어떤 문을 열어 두고 있는지부터 보았다. `ss -tlnp`는 접속을 기다리는 TCP 포트와 그 포트를 연 프로그램을 보여 준다.

```text
# ss -tlnp
State   Local Address:Port   Process
LISTEN        0.0.0.0:22     users:(("sshd",pid=812,fd=3))
LISTEN        0.0.0.0:23     users:(("xinetd",pid=905,fd=5))
LISTEN        0.0.0.0:79     users:(("xinetd",pid=905,fd=6))
LISTEN        0.0.0.0:111    users:(("rpcbind",pid=640,fd=8))
LISTEN        0.0.0.0:139    users:(("smbd",pid=1021,fd=31))
LISTEN        0.0.0.0:445    users:(("smbd",pid=1021,fd=30))
LISTEN        0.0.0.0:513    users:(("xinetd",pid=905,fd=7))
LISTEN        0.0.0.0:2049
```

포트는 서버 안의 프로그램마다 붙은 문 번호다([46장](/study/infosec-engineer/46-tcp-udp)). 22번은 관리하러 들어가는 SSH인데, 나머지 일곱은 누가 왜 열었는지 아는 사람이 없다. 열린 문 뒤에는 저마다 프로그램이 하나씩 서 있고, 아무도 모르는 프로그램은 아무도 고치지 않는다.

당장 끌 수 없는 서버라면 문을 하나씩 확인하며 닫거나 좁히는 수밖에 없다. 이 장은 그 차례를 따라간다. 지금 무엇이 도는지 보고, 세 포트를 혼자 연 xinetd를 읽고, 묻지도 않은 사람에게 알려 주는 것을 줄인다. 이어서 쓰지 않는 옛 서비스를 끄고, 남겨야 하는 파일 공유는 권한을 좁히고, 마지막으로 커널과 디스크에 거는 설정을 본다.

실기에서 설정을 읽고 고치는 문제로 되풀이되는 장이다. 살펴본 서른두 회차에서 일곱 문항이 나왔고, xinetd와 crontab과 `hosts.equiv`를 두 번씩 물었다. 창고 서버의 포트 목록과 4절의 `hosts.equiv`는 예시다. 나머지 출력은 록키 리눅스 9에서 돌린 것이고, 거기에 없는 xinetd와 TCP Wrapper의 동작은 데비안의 패키지로 확인했다.

## 1. 프로세스와 데몬, cron

문 뒤에 선 프로그램부터 보자. `ps -ef`는 도는 프로세스를 한 줄에 하나씩 보여 준다. 먼저 웹 서버 `web`에서 고른 네 줄로 읽는 법을 익힌다.

```text
UID          PID    PPID  C STIME TTY          TIME CMD
root         508       1  0 14:17 ?        00:00:00 sshd: /usr/sbin/sshd [listener] 0 of 10-100 startups
root         512       1  0 14:17 ?        00:00:00 crond
root         515       1  0 14:17 ?        00:00:15 httpd -k start
apache       518     515  0 14:17 ?        00:00:00 httpd -k start
```

UID는 누구의 권한으로 도는지, PPID는 누가 띄웠는지, TTY는 어느 터미널에서 띄웠는지다. 네 줄 모두 TTY가 `?`인 것은 사람이 로그인해서 띄운 프로그램이 아니라는 뜻이다. 이렇게 뒤에서 혼자 돌며 할 일을 기다리는 프로그램을 **데몬**(daemon)이라고 한다. 이름 끝에 `d`가 붙은 것이 많다.

`httpd` 두 줄에는 서버를 안전하게 돌리는 방법이 보인다. 1024보다 작은 포트는 보통 root만 열 수 있어서 앞줄은 root로 돈다. 그러나 손님의 요청을 받는 일은 힘없는 계정 `apache`로 도는 뒷줄에 맡긴다. 이쪽이 뚫려도 피해가 그 계정 안에 머문다. [17장](/study/infosec-engineer/17-access-control-basics)의 최소 권한을 프로세스에 적용한 모습이다.

서버의 상태를 볼 때는 알고 싶은 것마다 맞는 명령이 다르다.

| 알고 싶은 것 | 명령 |
|---|---|
| 도는 프로세스와 그 부모 | `ps -ef` |
| CPU와 메모리를 많이 쓰는 프로세스 | `top` |
| 남은 메모리와 스왑 | `free` |
| 메모리, 디스크, CPU의 움직임 | `vmstat 1` |
| 파일이나 포트를 쥔 프로세스 | `lsof`, `lsof -i :80` |
| 열린 포트와 연결 | `ss`, `netstat` |

`ps`가 보여 주는 것은 프로세스까지다. 그 프로세스가 어느 파일과 포트를 쥐고 있는지는 `lsof`나 `ss`에 물어야 한다.

### 좀비와 신호

목록에 `<defunct>`가 붙은 줄이 보일 때가 있다. [23장](/study/infosec-engineer/23-os-basics)에서 본 좀비 프로세스다. 일은 마쳤는데 부모가 결과를 거두지 않아 이름만 남은 것이라 상태가 `Z`로 나온다. 서버에 쌓인 좀비를 부모의 번호까지 한 번에 뽑으려면 상태 칸으로 거른다.

```text
# ps -eo pid,ppid,stat,comm | awk '$3 ~ /^Z/'
  30675   30673 Z    convert <defunct>
  30676   30673 Z    convert <defunct>
```

둘 다 부모가 30673번이다. 이미 끝난 자식에게는 `kill -9`도 소용없으므로 부모를 고치거나 다시 시작한다. `kill`은 이름과 달리 [신호를 보내는 명령](https://man7.org/linux/man-pages/man7/signal.7.html)이라, 받는 쪽이 살아 있어야 통한다. 번호를 적지 않으면 하던 일을 정리하고 끝내라는 15번(TERM)이 간다. 9번(KILL)은 막을 수도 무시할 수도 없는 대신 쓰던 파일을 정리하지 못하고 끊기므로, 15번이 통하지 않을 때만 쓴다. 1번(HUP)을 받은 데몬은 대개 끝나지 않고 설정을 다시 읽는다.

### cron이 대신 치는 명령

데몬 가운데 `crond`는 정해진 때가 되면 적어 둔 명령을 대신 실행한다. 32장에서 본 새벽 백업도 `web`의 `/etc/crontab`에 한 줄로 적혀 있다.

![crontab 한 줄을 분, 시, 일, 월, 요일, 사용자, 명령의 일곱 칸으로 나누고 칸마다 쓸 수 있는 값을 적은 그림](/images/study-infosec-engineer/34-cron-fields-light.png)
![crontab 한 줄을 분, 시, 일, 월, 요일, 사용자, 명령의 일곱 칸으로 나누고 칸마다 쓸 수 있는 값을 적은 그림](/images/study-infosec-engineer/34-cron-fields-dark.png)

앞의 다섯 칸이 때다. 분이 0, 시가 3이고 나머지 셋은 언제나를 뜻하는 별표이니 날마다 새벽 3시가 된다. 여섯째 칸의 root는 누구의 권한으로 돌릴지다. 이 칸은 시스템의 `/etc/crontab`과 `/etc/cron.d/`에만 있다. 사람마다 `crontab -e`로 적는 표는 언제나 본인의 권한으로 돌기 때문에 이 칸이 없다. 때를 적는 칸에는 숫자와 별표 말고도 몇 가지 기호를 쓴다.

| 때를 적은 다섯 칸 | 도는 때 |
|---|---|
| `30 2 * * 0` | 일요일 새벽 2시 30분 |
| `*/10 * * * *` | 10분마다 |
| `0 9-18 * * 1-5` | 평일 9시부터 18시까지 정각마다 |
| `0 3 1,15 * *` | 1일과 15일 새벽 3시 |
| `0 0 13 * 5` | 매달 13일과 금요일마다 0시 |

쉼표는 여럿, 빼기는 범위, 빗금은 간격이다. 요일은 0과 7이 모두 일요일이다. 함정은 마지막 줄에 있다. 일과 요일을 둘 다 적으면 그리고가 아니라 [또는](https://man7.org/linux/man-pages/man5/crontab.5.html)이 된다. 13일의 금요일만이 아니라 모든 13일과 모든 금요일에 돈다.

`crontab -l`은 보기, `-e`는 고치기, `-r`은 지우기다. `-r`은 되묻지 않고 표를 통째로 지운다. root는 `-u 사용자`를 붙여 남의 표를 볼 수 있다. 표는 `/var/spool/cron/`에 사용자 이름의 파일로 저장되고, 무엇이 언제 돌았는지는 `/var/log/cron`에 남는다. 한 가지 더 조심할 것은 cron이 로그인할 때의 시작 파일을 읽지 않는다는 점이다. 실습 서버에서 찍어 보니 `PATH`가 `/usr/bin:/bin`뿐이었다. 그래서 예약할 명령은 절대 경로로 적는다.

### 누가, 무엇을 예약했나

예약할 수 있는 사람은 `/etc/cron.allow`와 `/etc/cron.deny`로 정한다. `cron.allow`가 있으면 거기 적힌 사람만 `crontab`을 쓸 수 있고 `cron.deny`는 보지 않는다. `cron.deny`만 있으면 거기 적힌 사람을 뺀 모두가 쓴다. 둘 다 없으면 root만 쓰는데, 데비안은 설정에 따라 다르다.

두 파일이 막는 것은 `crontab` 명령이지 [이미 예약된 작업이 아니다](https://man7.org/linux/man-pages/man1/crontab.1.html). 누군가를 막았다면 그 사람의 표에 남은 줄도 확인해 지운다. 점검 기준(U-37)은 `crontab` 명령의 권한을 750 이하로 두고 SetUID를 떼며, 관련 파일은 640 이하로 두게 한다.

침입자도 cron을 즐겨 쓴다. 한 줄만 적어 두면 서버를 껐다 켜도 때마다 되살아나기 때문이다. 예약을 점검할 때는 이런 줄을 찾는다.

- `/tmp`, `/var/tmp`, `/dev/shm`이나 점으로 시작하는 숨은 폴더의 파일을 돌리는 줄
- 바깥에서 받은 것을 곧바로 셸에 넘기거나, 계정 파일과 SSH 키를 고치는 줄
- root가 돌리는데 다른 사람이 고칠 수 있는 스크립트를 부르는 줄

셋째가 32장의 `backup.sh`다. 표의 줄은 멀쩡해 보여도 그 줄이 부르는 파일의 권한까지 봐야 드러난다. 한 번만 돌릴 일을 맡기는 `at`의 예약도 `atq`로 함께 본다.

## 2. inetd와 xinetd, TCP Wrapper

창고 서버의 목록에서 23번, 79번, 513번은 모두 `xinetd`가 열고 있었다. 23번은 텔넷, 곧 암호화하지 않는 원격 접속인데 텔넷 서버가 직접 문을 연 것이 아니다. 메모리가 귀하던 시절에는 하루에 몇 번 쓰지 않는 서비스를 모두 띄워 두기가 아까웠다. 그래서 문지기 하나가 여러 포트를 지키다가 손님이 오면 그때 맞는 프로그램을 불러내게 했다. 이런 문지기를 **슈퍼 데몬**(super daemon)이라고 한다. 먼저 나온 것이 `inetd`이고, 접속을 제한하는 설정을 더한 것이 `xinetd`다. SSH나 웹처럼 늘 바쁜 서비스는 스스로 떠서 제 포트를 지키는데, 이쪽은 단독(standalone) 방식이라고 부른다.

![sshd는 22번 포트를 직접 지키고 xinetd는 23, 79, 513번을 지키다 접속이 오면 맞는 서버를 띄우는 그림](/images/study-infosec-engineer/34-super-daemon-light.png)
![sshd는 22번 포트를 직접 지키고 xinetd는 23, 79, 513번을 지키다 접속이 오면 맞는 서버를 띄우는 그림](/images/study-infosec-engineer/34-super-daemon-dark.png)

점선으로 그린 서버는 접속이 올 때만 떴다가 끝나면 사라진다. 그래서 `ps`로는 보이지 않아도 포트는 열려 있다. `inetd`에서는 이 짝을 `/etc/inetd.conf`에 한 줄씩 적었다.

```text
telnet  stream  tcp  nowait  root  /usr/sbin/in.telnetd  in.telnetd
```

차례로 서비스 이름, 소켓 종류(TCP는 stream, UDP는 dgram), 프로토콜, 기다릴지, 실행할 계정, 서버 프로그램, 인자다. 포트 번호가 없는 까닭은 이름과 번호의 짝을 `/etc/services`에서 찾기 때문이다. 끄려면 줄 앞에 `#`을 붙이고 `inetd`에 HUP 신호를 보낸다.

### xinetd의 설정 읽기

`xinetd`는 서비스마다 `/etc/xinetd.d/` 아래에 파일을 하나씩 둔다. 직원 하나가 아직 텔넷으로 일하고 있어서, 소라는 끄기 전에 먼저 이렇게 좁혔다.

```text
service telnet
{
    disable         = no
    socket_type     = stream
    protocol        = tcp
    wait            = no
    user            = root
    server          = /usr/sbin/in.telnetd
    only_from       = 192.168.30.0/24
    no_access       = 192.168.30.66
    access_times    = 09:00-18:00
    instances       = 10
    per_source      = 2
    cps             = 10 5
}
```

`disable = no`는 끄지 않는다, 곧 켠다는 말이다. 부정이 두 번 겹쳐 거꾸로 읽기 쉽다. `wait = no`는 앞 손님이 끝나기를 기다리지 않고 손님마다 서버를 새로 띄운다는 뜻으로, TCP 서비스는 대개 no, UDP 서비스는 yes로 둔다.

주소는 `only_from`으로 사무실을 열고 `no_access`로 그 안의 한 대를 막았다. 둘에 모두 맞는 주소는 [더 좁게 적은 쪽](https://manpages.debian.org/bullseye/xinetd/xinetd.conf.5.en.html)을 따르므로 192.168.30.66은 들어오지 못한다. `access_times`는 받아 주는 시각이다. 나머지 셋은 횟수를 제한하는데 저마다 세는 것이 다르고, 넘치면 로그에 다른 까닭이 남는다.

| 설정 | 세는 것 | 로그에 남는 까닭 |
|---|---|---|
| `instances = 10` | 동시에 뜬 서버 전부 | `service_limit` |
| `per_source = 2` | 한 주소가 동시에 띄운 서버 | `per_source_limit` |
| `cps = 10 5` | 1초 동안 들어온 연결 | `connections per second` |

`cps`에는 숫자가 둘이다. 1초에 열 개를 넘으면 5초 동안 서비스를 쉬고, 그동안에는 제대로 된 손님도 들어오지 못한다. 바깥에서 텔넷으로 붙어 보니 연결은 바로 끊겼고, 로그에는 `FAIL: telnet address from=198.51.100.23`이 남았다. 주소가 어긋나 돌려보냈다는 뜻이다.

### TCP Wrapper의 두 파일

주소 제한을 서비스마다 따로 적는 대신 한곳에 모으려고 나온 것이 **TCP Wrapper**다. 서비스 앞에 서서 접속한 주소를 보고 들여보낼지 정한다. [차례](https://manpages.debian.org/bullseye/libwrap0/hosts_access.5.en.html)는 셋뿐이다. `/etc/hosts.allow`에 맞는 줄이 있으면 허용하고 끝낸다. 없으면 `/etc/hosts.deny`를 보고, 맞는 줄이 있으면 거부한다. 거기에도 없으면 허용한다.

![접속이 hosts.allow와 hosts.deny를 차례로 지나며 허용, 거부, 허용의 세 갈래로 나뉘는 그림](/images/study-infosec-engineer/34-tcp-wrapper-light.png)
![접속이 hosts.allow와 hosts.deny를 차례로 지나며 허용, 거부, 허용의 세 갈래로 나뉘는 그림](/images/study-infosec-engineer/34-tcp-wrapper-dark.png)

오른쪽 끝의 허용을 잊으면 사고가 난다. 어디에도 적지 않은 접속은 그냥 들어오고, 두 파일이 아예 없어도 마찬가지다. 그래서 `hosts.deny`에 `ALL : ALL`을 적어 다 닫아 놓고 `hosts.allow`에 필요한 것만 연다.

```text
# /etc/hosts.allow
in.telnetd : 192.168.30.
vsftpd : 192.168.30.11
# /etc/hosts.deny
ALL : ALL
```

콜론의 왼쪽에는 서비스 이름이 아니라 서버 프로그램의 이름을 적는다. 오른쪽의 `192.168.30.`처럼 점으로 끝나면 그렇게 시작하는 주소 모두를 가리킨다. 이 설정에서 192.168.30.12는 텔넷으로 들어오지만 FTP 서버인 `vsftpd`에는 들어오지 못한다. 레드햇 계열에서는 거부한 접속이 `/var/log/secure`에 남는다.

::: warning 교재와 지금이 다른 것
예전에는 이 두 파일로 SSH의 접속 주소까지 제한했다. OpenSSH는 2014년의 [6.7판](https://www.openssh.com/txt/release-6.7)에서 이 기능을 뺐고, 레드햇 계열은 8판부터 TCP Wrapper를 싣지 않는다. 록키 리눅스 9에서는 `hosts.deny`에 무엇을 적어도 SSH가 막히지 않는다. 데비안의 SSH 서버는 아직 이 파일을 본다. 시험에서 두 파일의 차례를 물으면 allow, deny, 둘 다 없으면 허용으로 답하고, 지금 서버에서 SSH의 주소를 제한하는 방법을 물으면 방화벽([61장](/study/infosec-engineer/61-iptables))이나 `sshd_config`의 `AllowUsers`([52장](/study/infosec-engineer/52-network-management))로 답한다.
:::

## 3. 버전 확인, 배너, 패치

공격자는 문을 열기 전에 그 뒤의 프로그램이 무엇이고 몇 판인지부터 알아낸다. 판을 알면 거기에 알려진 취약점을 찾아볼 수 있기 때문이다([36장](/study/infosec-engineer/36-scanners-integrity)). 관리하는 사람도 똑같이 알고 있어야 한다. 운영체제의 판은 `/etc/os-release`, 커널은 `uname -r`, 패키지는 `rpm -q`(데비안 계열은 `dpkg -l`)로 본다. 알아냈으면 다음 일은 이것이 밖으로 새지 않게 하는 것이다.

먼저 볼 곳은 로그인 화면이다. 콘솔에 앉으면 로그인 이름을 묻기 전에 `/etc/issue`의 글이 먼저 뜬다. 록키 리눅스 9의 처음 내용은 `\S`와 `Kernel \r on \m`의 두 줄이다. 역슬래시가 붙은 글자는 화면에 나올 때 [값으로 바뀐다](https://man7.org/linux/man-pages/man8/agetty.8.html). `\S`는 배포판의 이름과 판, `\r`은 커널의 판, `\m`은 CPU의 종류다. 로그인도 하지 않은 사람에게 `Rocky Linux 9.9 (Blue Onyx)`라고 알려 주는 셈이니, 지우고 경고문으로 바꾼다. 비슷한 자리가 셋 더 있는데 보이는 때가 다르다.

| 자리 | 보이는 때 | 할 일 |
|---|---|---|
| `/etc/issue` | 콘솔에서 로그인하기 전 | 판을 지우고 경고문 적기 |
| `/etc/issue.net` | 텔넷으로 로그인하기 전 | 같은 경고문 적기 |
| `sshd_config`의 `Banner` | SSH로 로그인하기 전 | `/etc/issue.net` 가리키기 |
| `/etc/motd` | 로그인한 뒤 | 경고문이나 공지 적기 |

issue는 들어가기 전, motd는 들어간 뒤로 외운다. SSH는 `Banner`를 적어야만 경고문을 보여 준다. `Banner /etc/issue.net`을 적고 바깥에서 붙어 보니, 비밀번호를 묻기 전에 허가받은 사람만 쓸 수 있다는 글이 먼저 나왔다.

경고문은 판을 지운 자리를 채우는 것만이 아니다. 허락 없이 들어온 사람이 몰랐다고 말하지 못하게 해서, 나중에 책임을 묻기 쉽게 한다(U-62). 그렇다고 다 감출 수는 없다. SSH 서버는 누가 붙기만 해도 `SSH-2.0-OpenSSH_9.9`라고 먼저 밝힌다. 두 프로그램이 [서로 맞추는 데 쓰는 말](https://www.rfc-editor.org/rfc/rfc4253.html#section-4.2)이라 없앨 수 없다. 감추기는 시간을 벌 뿐이고, 약한 곳을 없애는 것은 패치다.

### 보안 패치 고르기

레드햇 계열에서는 올릴 것 가운데 보안 공지만 골라 볼 수 있다. 실습 서버의 목록에서 세 줄을 옮겼다.

```text
# dnf updateinfo list --updates --security
RLSA-2026:113965 Low/Sec.       gnupg2-2.3.3-6.el9_9.aarch64
RLSA-2026:111400 Moderate/Sec.  rpm-4.16.1.3-45.el9_9.aarch64
RLSA-2026:104830 Important/Sec. sqlite-libs-3.34.1-12.el9_9.aarch64
```

첫 칸이 공지의 번호, 둘째 칸이 심각도, 셋째 칸이 문제를 고친 판이다. 번호는 레드햇이면 RHSA로, 록키면 RLSA로 시작한다. `dnf updateinfo info RLSA-2026:104830`처럼 번호로 열면 이 판이 고친 취약점의 번호(CVE)가 나온다. `dnf update --security`는 보안 패치만 올린다.

데비안 계열은 `apt update`로 목록을 새로 받고 `apt upgrade`로 올린다. 이름이 비슷해서, `apt update`만 치고 패치를 마쳤다고 여기기 쉽다. 같은 말이라도 `dnf update`는 그 자리에서 설치까지 한다. 어느 쪽이든 시험 서버에서 먼저 올려 보고, 되돌릴 백업을 뜬 다음 운영 서버에 올린다([87장](/study/infosec-engineer/87-operations-audit)).

창고 서버에는 이마저 할 수 없다. 지원이 끝난 운영체제라 고친 판이 나오지 않는다. 고칠 수 없으니 남은 길은 문을 닫고 좁히는 것뿐이다.

## 4. 위험한 옛 서비스

텔넷, finger, rlogin은 서로 아는 연구자끼리 쓰던 망에서 태어났다. 그래서 비슷한 버릇이 있다. 오가는 글자를 암호화하지 않고, 누구인지보다 어디서 왔는지를 믿고, 묻는 대로 알려 준다.

### 주소를 믿는 r 계열

513번의 `rlogin`은 비밀번호를 묻지 않고 들여보낼 수 있다. 대신 보는 것이 믿는 곳의 목록이다. 서버 전체에 적용되는 것이 `/etc/hosts.equiv`이고, 사용자가 제 홈에 두는 것이 `~/.rhosts`다. 멀리서 명령 하나를 실행하는 `rsh`(514번), 같은 일을 비밀번호를 받고 해 주는 `rexec`(512번)까지 묶어 **r 계열** 서비스라고 부른다. 창고 서버에도 목록이 남아 있었다.

```text
# ls -l /etc/hosts.equiv
-rw-rw-rw- 1 root root 25 Mar  4  2019 /etc/hosts.equiv
# cat /etc/hosts.equiv
office01
office02 sora
+
```

한 줄은 [호스트와 사용자](https://man7.org/linux/man-pages/man5/hosts.equiv.5.html)의 차례이고, 사용자는 적지 않아도 된다.

| 적힌 줄 | 비밀번호 없이 들어오는 사람 |
|---|---|
| `office01` | 그 PC의 사용자가 이름이 같은 계정으로 |
| `office02 sora` | 그 PC의 sora가 root를 뺀 아무 계정으로 |
| `+` | 어디서 온 누구든 |

`+`는 모든 호스트라는 뜻이라 위의 두 줄을 쓸모없게 만든다. 권한도 666이어서 서버에 계정이 있는 사람이면 누구나 한 줄을 더 적을 수 있다. 목록을 깨끗이 해도 마음을 놓을 수는 없다. 비밀번호 대신 주소를 믿는 방식이라, 주소를 속이면([55장](/study/infosec-engineer/55-sniffing-spoofing)) 그대로 들어온다.

꼭 써야 한다면 넷을 지킨다. 소유자를 root나 그 계정으로 하고, 권한을 600 이하로 좁히고, `+`를 없애고, 필요한 호스트와 계정만 적는다(U-27). 실기 서술형으로 두 번 나온 답이다. 그래도 가장 좋은 것은 쓰지 않는 것이다(U-36). SSH가 같은 일을 암호화해서 해 준다.

### RPC, NIS, finger, X 윈도우

111번의 `rpcbind`는 전화번호부다. 다른 컴퓨터의 함수를 제 것처럼 부르는 방법을 **RPC**(Remote Procedure Call, 원격 프로시저 호출)라고 하는데, RPC로 도는 서비스는 정해진 포트가 없는 것이 많다. 그래서 뜰 때 제 번호를 `rpcbind`에 알려 두고, 찾는 쪽은 [111번에 먼저 물어본다](https://man7.org/linux/man-pages/man8/rpcbind.8.html). NFS와 NIS가 이 위에서 돈다. 공격자가 물어도 똑같이 답한다는 것이 문제다. `rpcinfo -p`를 한 번 치면 무엇이 도는지 목록이 나온다.

NIS는 계정 정보를 한 서버에 두고 여러 대가 나눠 쓰게 한 서비스다. 비밀번호의 해시까지 암호화하지 않고 망으로 나르기 때문에, 엿들은 사람이 해시를 모아 자기 컴퓨터에서 맞혀 볼 수 있다([22장](/study/infosec-engineer/22-access-control-attacks)). 그래서 계정 정보를 모아 둔 서버에 TLS로 암호화해 묻는 LDAP이나 [19장](/study/infosec-engineer/19-kerberos-sso)의 커버로스로 바꾼다. 79번의 finger는 누가 들어와 있고 언제 로그인했는지를 알려 주는 서비스라, 계정 이름을 모으는 사람에게 [목록을 건네는 셈](https://www.rfc-editor.org/rfc/rfc1288.html#section-3.2)이 된다.

X 윈도우는 유닉스에서 창을 그려 주는 프로그램이다. 다른 컴퓨터의 프로그램도 네트워크로 붙어 내 화면에 창을 띄울 수 있어서, 아무나 붙게 두면 내가 치는 글자까지 읽힌다. 여기에도 주소를 믿는 방식이 남아 있다. `xhost`는 내 화면에 붙어도 되는 곳을 호스트로 정하고, `xauth`는 정해 둔 인증값을 가진 프로그램만 붙게 한다. `xhost +`는 [누구나 붙게](https://xorg.freedesktop.org/archive/current/doc/man/man1/xhost.1.xhtml) 여는 명령이라 쓰지 않는다.

시험에 나오는 옛 서비스는 포트와 함께 외워 둔다. 텔넷과 r 계열은 SSH가 대신하고, 나머지는 거의 끄면 되는 것들이다. tftp는 로그인 없이 파일을 주고받는 서비스, talk는 들어와 있는 사람끼리 글을 주고받는 서비스다.

| 서비스 | 포트 | 위험한 까닭 | 대신할 것 |
|---|---|---|---|
| telnet | 23 | 평문 | SSH |
| rexec, rlogin, rsh | 512, 513, 514 | 평문, 주소를 믿음 | SSH |
| finger | 79 | 계정이 드러남 | 끄기 |
| rpcbind | 111 | 서비스 목록이 드러남 | 끄기, 방화벽 |
| tftp | 69(UDP) | 인증이 없음 | SFTP |
| talk, ntalk | 517, 518(UDP) | 쓸 일이 없음 | 끄기 |
| echo, discard, daytime, chargen | 7, 9, 13, 19 | 서비스 거부에 쓰임 | 끄기 |

### 끄고 확인하기

`xinetd`가 띄우는 것은 `/etc/xinetd.d/`의 파일에서 `disable = yes`로 바꾸고 `xinetd`를 다시 시작한다. systemd가 띄우는 것은 31장의 `systemctl`로 끈다. 요즘 배포판에는 `xinetd`가 거의 없고 systemd의 [소켓 유닛](https://man7.org/linux/man-pages/man5/systemd.socket.5.html)이 문지기 일을 대신하므로, 이름이 `.socket`으로 끝나는 짝이 있는지 함께 본다. `rpcbind.service`만 끄면 `rpcbind.socket`이 포트를 지키고 있다가 접속이 오는 순간 되살려 놓는다. 그래서 `systemctl disable --now rpcbind.service rpcbind.socket`처럼 둘을 한꺼번에 끈다. 끈 다음에는 `ss -tlnp`를 다시 쳐서 포트가 정말 닫혔는지 확인한다.

## 5. 파일 서버의 권한

2049번과 445번은 끌 수 없었다. 사무실 직원들이 재고표를 이 서버의 공유 폴더에서 열기 때문이다. 2049번은 리눅스끼리 쓰는 NFS, 445번은 윈도우 PC와 나눠 쓰는 삼바다. 끌 수 없으면 누가 어디서 무엇까지 할 수 있는지를 좁힌다.

### NFS의 exports

**NFS**(Network File System)는 다른 서버의 디렉터리를 제 디스크처럼 붙여 쓰게 해 준다. 리눅스에서는 [커널이 이 일을 직접](https://man7.org/linux/man-pages/man8/nfsd.8.html) 맡는다. 처음의 목록에서 2049번을 연 프로그램이 비어 있던 까닭이다. 무엇을 누구에게 내줄지는 [`/etc/exports`](https://man7.org/linux/man-pages/man5/exports.5.html)에 적는다. 내줄 디렉터리를 앞에 쓰고, 그 뒤에 허락할 곳과 괄호로 묶은 옵션을 붙인다.

```text
/srv/stock  192.168.30.0/24(ro)
/srv/photo  192.168.30.11(rw) 192.168.30.12(ro)
```

둘째 줄처럼 주소마다 다른 옵션을 줄 수 있다. 적지 않은 옵션에는 기본값이 들어가므로, 표의 오른쪽 칸까지 알아야 줄을 제대로 읽는다.

| 옵션 | 뜻 | 적지 않으면 |
|---|---|---|
| `ro`, `rw` | 읽기만, 읽고 쓰기 | `ro` |
| `root_squash` | 상대의 root를 익명 계정으로 | 켜짐 |
| `no_root_squash` | 상대의 root를 root로 | 꺼짐 |
| `all_squash` | 모두를 익명 계정으로 | 꺼짐 |
| `sync`, `async` | 디스크에 쓰고 답함, 먼저 답함 | `sync` |
| `sec=krb5p` | 커버로스로 확인하고 암호화 | `sec=sys` |

가장 위험한 것은 `no_root_squash`다. NFS는 사람을 UID로 알아본다. UID 0은 root이고, 사무실 PC의 root가 보낸 요청에도 0이 적혀 온다. 이 번호를 그대로 받으면 남의 PC를 관리하는 사람이 이 서버의 root 행세를 한다. `root_squash`는 0번으로 온 요청을 `nobody` 같은 힘없는 계정으로 바꿔 놓는다.

![사무실 PC의 UID 0이 root_squash에서는 nobody로, no_root_squash에서는 root로 바뀌고 1001은 그대로 가는 그림](/images/study-infosec-engineer/34-root-squash-light.png)
![사무실 PC의 UID 0이 root_squash에서는 nobody로, no_root_squash에서는 root로 바뀌고 1001은 그대로 가는 그림](/images/study-infosec-engineer/34-root-squash-dark.png)

맨 아래 줄을 보면 바꿔 주는 것은 0번뿐이다. 1001번으로 온 요청은 그대로 1001번이 되므로, 자기 PC에 UID가 1001인 계정을 만들어 붙으면 서버에서도 1001번의 파일이 열린다. 기본값인 `sec=sys`가 번호를 확인하지 않고 믿기 때문이다. 그래서 허락할 주소를 함께 좁히고, 확실히 하려면 커버로스로 인증한다. 상세가이드도 NFS 4판을 암호화되는 판이라고 적었지만, 4판도 기본은 평문이고 `sec=krb5p`를 적어야 암호화된다.

옵션을 다 알아도 빈칸 하나에 당한다. 소라가 `/srv/photo`의 주소를 고치다가 괄호 앞에 빈칸을 넣었다.

```text
# cat /etc/exports
/srv/photo 192.168.30.0/24 (rw)
# exportfs -ra
exportfs: No options for /srv/photo 192.168.30.0/24: suggest 192.168.30.0/24(sync) to avoid warning
exportfs: No host name given with /srv/photo (rw), suggest *(rw) to avoid warning
# exportfs -v
/srv/photo      192.168.30.0/24(sync,wdelay,hide,no_subtree_check,sec=sys,ro,root_squash,no_all_squash)
/srv/photo      <world>(sync,wdelay,hide,no_subtree_check,sec=sys,rw,root_squash,no_all_squash)
```

한 줄이 둘로 갈라졌다. 사무실은 옵션이 없으니 기본값인 `ro`가 됐고, 이름을 잃은 `(rw)`는 `<world>`, 곧 모든 곳에 쓰기를 열었다. 그러니 고친 다음에는 `exportfs -ra`로 적용하고 `-v`로 꼭 확인한다. 파일의 소유자는 root, 권한은 644 이하로 둔다(U-40). 솔라리스에서는 같은 일을 `/etc/dfs/dfstab`에 적는다.

### 삼바의 smb.conf

**삼바**(Samba)는 윈도우의 파일 공유인 SMB([29장](/study/infosec-engineer/29-windows-files-sharing))를 리눅스에서 해 주는 프로그램이다. `/etc/samba/smb.conf`에서 `[global]`은 전체 설정이고, 나머지 대괄호는 하나하나가 공유 폴더다.

```ini
[global]
    map to guest = Bad User

[price]
    path = /srv/price
    guest ok = yes
    read only = no

[stock]
    path = /srv/stock
    valid users = sora, @farm
    write list = sora
    hosts allow = 192.168.30.
```

`[price]`가 문제다. `guest ok = yes`는 비밀번호 없이 손님으로 들어와도 된다는 뜻이고, `read only = no`는 쓰기까지 된다는 뜻이다. 여기에 전체 설정의 `map to guest = Bad User`가 맞물린다. 없는 계정의 이름을 댄 사람을 거절하지 않고 손님으로 들이는 설정이다. 아무 이름이나 대면 누구든 가격표를 고칠 수 있다.

`[stock]`은 제대로 좁힌 모양이다. `valid users`에 적힌 소라와 farm 그룹만 들어온다. `@`가 그룹이라는 표시다. `read only`는 적지 않으면 `yes`라서 모두 읽기만 되고, `write list`에 적힌 소라만 쓴다. `hosts allow`가 사무실의 주소로 한 번 더 좁힌다. 누가 들어와 무엇을 할 수 있는지는 네 설정이 정하고, 적지 않은 것에는 기본값이 들어간다.

| 설정 | 묻는 것 | [기본값](https://manpages.debian.org/trixie/samba-common-bin/smb.conf.5.en.html) |
|---|---|---|
| `guest ok`(`public`) | 비밀번호 없이 들어오나 | `no` |
| `map to guest` | 인증에 실패해도 손님으로 받나 | `Never` |
| `valid users` | 누가 들어오나 | 비어 있음(계정이 있으면 누구나) |
| `read only` | 읽기만 되나 | `yes` |

손님을 막는 두 설정은 닫힌 채로 시작하니, 점검할 때는 누가 일부러 연 줄을 찾는다(U-35). 다만 데비안의 배포 파일에는 `map to guest = bad user`가 [처음부터 적혀 있어](https://salsa.debian.org/samba-team/samba/-/raw/master/debian/smb.conf) `guest ok = yes` 한 줄만 더해도 공유가 열린다. `browseable = no`는 목록에서 감출 뿐 이름을 아는 사람을 막지 않는다. 고친 다음에는 `testparm`으로 문법과 적용될 값을 확인한다.

## 6. 커널 매개변수와 마운트 옵션

서비스를 끄고 공유를 좁혀도 남은 문이 뚫리는 일은 생긴다. 그때를 대비해 아래층인 커널과 디스크에도 빗장을 건다.

### sysctl

커널이 패킷과 메모리를 다루는 방식 가운데 일부는 서버를 켜 둔 채 바꿀 수 있다. 이런 값이 **커널 매개변수**(kernel parameter)이고 `/proc/sys/` 아래에 파일로 나와 있다. `net.ipv4.ip_forward`라는 이름은 `/proc/sys/net/ipv4/ip_forward`라는 경로에서 빗금을 점으로 바꾼 것이다.

`sysctl 이름`으로 보고 `sysctl -w 이름=값`으로 바꾼다. 이렇게 바꾼 값은 다시 켜면 사라지므로, 계속 두려면 `/etc/sysctl.d/90-saessak.conf` 같은 파일에 `이름 = 값`으로 적고 `sysctl --system`으로 읽힌다. 서버에서 볼 값은 다음과 같다. 앞의 여섯은 이름 앞에 `net.ipv4.`가, 마지막은 `kernel.`이 붙는다.

| 이름 | 켜면 하는 일 | 서버의 값 |
|---|---|---:|
| `ip_forward` | 받은 패킷을 다른 망으로 넘김 | 0 |
| `conf.all.accept_redirects` | 길을 바꾸라는 ICMP를 따름 | 0 |
| `conf.all.send_redirects` | 길을 바꾸라는 ICMP를 보냄 | 0 |
| `conf.all.accept_source_route` | 보낸 쪽이 정한 길을 따름 | 0 |
| `icmp_echo_ignore_broadcasts` | 여럿에게 보낸 핑에 답하지 않음 | 1 |
| `icmp_echo_ignore_all` | 모든 핑에 답하지 않음 | 필요하면 1 |
| `randomize_va_space` | 메모리의 주소를 섞음 | 2 |

표의 ICMP는 망의 상태를 알리는 짧은 메시지이고, 핑도 그 하나다([45장](/study/infosec-engineer/45-ip-icmp)). 앞의 넷은 라우터가 할 일이다. 서버가 남의 패킷을 넘기거나 길을 알려 줄 까닭은 없으니 모두 끈다. [이름](https://docs.kernel.org/networking/ip-sysctl.html)은 조심해서 읽는다. `accept`가 든 것은 1이 받아들이는 쪽이고, `ignore`가 든 것은 1이 막는 쪽이다. `icmp_echo_ignore_all = 1`이면 핑에 답하지 않는다. 리다이렉트가 어떻게 쓰이는지는 [55장](/study/infosec-engineer/55-sniffing-spoofing), SYN 플러딩을 막는 값은 [56장](/study/infosec-engineer/56-dos), 메모리의 주소를 섞는 까닭은 [37장](/study/infosec-engineer/37-memory-attacks)에서 본다.

::: warning 교재와 지금이 다른 것
예전에는 `/etc/sysctl.conf`에 적고 `sysctl -p`로 읽혔다. 레드햇 계열에서는 지금도 통하지만, 데비안은 13판부터 부팅할 때 이 파일을 [읽지 않는다](https://www.debian.org/releases/trixie/release-notes/issues.en.html). `/etc/sysctl.d/` 아래에 `.conf`로 끝나는 파일을 두면 어느 쪽에서나 읽는다. 시험에서 파일 이름을 물으면 `/etc/sysctl.conf`로 답한다. 솔라리스에서 같은 일을 하던 명령은 `ndd`다.
:::

### 마운트 옵션

32장에서는 누구나 쓰는 `/var/tmp`에 SetUID가 붙은 셸이 숨어 있었다. 하나씩 찾아 지우는 대신 그런 곳에서는 SetUID가 아예 통하지 않게 할 수 있다. `/tmp`를 따로 떼어 낸 파일 시스템에 두고, 붙일 때 옵션을 건다. `/etc/fstab`의 넷째 칸이 그 자리다.

```text
/dev/vg0/tmp  /tmp  xfs  defaults,nosuid,noexec,nodev  0 0
```

세 옵션이 무엇을 막는지 실습 서버에서 하나씩 재 보았다.

| [옵션](https://man7.org/linux/man-pages/man8/mount.8.html) | 통하지 않게 되는 것 | 준호가 써 보니 |
|---|---|---|
| `nosuid` | SetUID와 SetGID | 실행되지만 유효 UID가 1000 |
| `noexec` | 파일을 바로 실행하기 | `Permission denied` |
| `nodev` | 장치 파일 | `Permission denied` |

첫 줄은 32장처럼 사용자 ID를 찍는 작은 프로그램으로 쟀다. 소유자를 root로 하고 SetUID를 붙이니, 보통 파일 시스템에서는 유효 UID가 0으로 나왔고 `nosuid`로 붙인 곳에서는 준호의 1000 그대로였다. `ls -l`에는 여전히 `s`가 보이지만 힘을 쓰지 못한다. 셋째 줄의 `nodev`는 디스크를 가리키는 장치 파일을 심어 두고, 파일 권한을 건너뛰어 디스크를 읽는 길을 막는다.

`noexec`에는 빈틈이 있다. 스크립트를 바로 실행하면 거부됐지만 `sh`에 넘겨 실행하니 돌았다. 막는 것은 직접 실행하는 길뿐이라 셋을 함께 건다. `defaults`만 적힌 `/tmp`는 아무것도 막지 않는다. 이 낱말에 suid, dev, exec가 모두 들어 있기 때문이다. 켜 둔 채로 바꿀 때는 `mount -o remount,nosuid,noexec,nodev /tmp`라고 친다.

### 창고 서버로 돌아가서

소라는 처음에 본 여덟 포트를 하나씩 정리했다. 텔넷을 쓰던 직원을 SSH로 옮긴 다음 23번, 79번, 513번을 `disable = yes`로 껐다. 2049번의 NFS와 445번의 삼바는 사무실에만 열고, 상대의 root와 손님을 막았다. NFS 4판은 [rpcbind에 묻지 않고](https://man7.org/linux/man-pages/man5/nfs.5.html) 2049번으로 바로 붙으므로, 4판으로만 쓰게 하고 111번도 껐다. 139번은 옛 NetBIOS에 쓰던 것이라 닫고 445번만 남겼다. 22번은 방화벽에서 사무실의 주소만 받게 했다. 여덟이던 문은 이렇게 셋으로 줄었다. 연말에 재고표를 옮기고 나면 남은 셋도 서버와 함께 끈다.

이 장에서 본 것은 상세가이드(2026년판)에도 저마다 항목으로 올라 있으니, 점검할 때는 번호를 따라 하나씩 훑는다.

| 점검할 것 | 기준 | 항목 |
|---|---|---|
| `hosts.equiv`, `.rhosts` | 600 이하, `+` 없음 | U-27 |
| 접속 주소 제한 | 방화벽이나 TCP Wrapper | U-28 |
| finger, r 계열, echo 등 | 끔 | U-34, U-36, U-38 |
| RPC, NIS, tftp, talk, 텔넷 | 끔 | U-42~U-44, U-52 |
| 공유의 익명 접근 | 막음 | U-35 |
| crontab | 명령 750, 파일 640 이하 | U-37 |
| NFS | 안 쓰면 끔, 쓰면 주소 제한 | U-39, U-40 |
| 로그인 경고문 | 판 없이 경고문만 | U-62 |
| 보안 패치 | 주기적으로 적용 | U-64 |

::: tip 핵심 정리
- crontab은 분, 시, 일, 월, 요일의 차례다. 0과 7이 일요일이고, 일과 요일을 둘 다 적으면 또는이다. `/etc/crontab`에는 사용자 칸이 하나 더 있다.
- xinetd의 `disable = no`는 켠 것이다. `instances`는 전체, `per_source`는 한 주소, `cps`는 1초의 연결 수와 쉬는 초다.
- TCP Wrapper는 `hosts.allow`, `hosts.deny`의 차례로 보고 둘 다 없으면 허용한다. 지금의 SSH 서버에는 대개 통하지 않는다.
- issue는 로그인 전, motd는 로그인 뒤다. 감추기보다 패치가 먼저다.
- `hosts.equiv`와 `.rhosts`는 600 이하로 두고 `+`를 없앤다. 쓰지 않고 SSH로 바꾸는 것이 가장 낫다.
- exports에서 `no_root_squash`와 괄호 앞의 빈칸, smb.conf에서 `guest ok = yes`를 찾는다.
- `/tmp`에는 `nosuid`, `noexec`, `nodev`를 건다. 커널 매개변수는 `ignore`면 1이, `accept`면 0이 막는 쪽이다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2023년 1회 필기
도서관 서버에서 평일 새벽 4시 30분마다 root의 권한으로 `/usr/local/bin/backup.sh`를 돌리려고 한다. `/etc/crontab`에 적을 줄은?

1. `4 30 * * 1-5 root /usr/local/bin/backup.sh`
2. `30 4 1-5 * * root /usr/local/bin/backup.sh`
3. `30 4 * * 1-5 /usr/local/bin/backup.sh`
4. `30 4 * * 1-5 root /usr/local/bin/backup.sh`

답: 4

칸의 차례는 분, 시, 일, 월, 요일이다. 30분, 4시, 요일은 월요일(1)부터 금요일(5)까지이고, 시스템의 `/etc/crontab`이므로 명령 앞에 돌릴 사용자를 적는다.

3번은 `crontab -e`로 적는 개인의 표라면 맞는 모양이다. 그러나 `/etc/crontab`에서는 여섯째 칸을 사용자 이름으로 읽으므로 작업이 돌지 않는다. 1번은 분과 시를 바꿨고(30시는 없다), 2번은 요일이 아니라 매달 1일부터 5일까지다(1절).
:::

::: quiz 기출 2019년 1회 필기
어느 서버는 `xinetd`로 텔넷(`in.telnetd`)을 띄우고 TCP Wrapper로 주소를 제한한다. 두 파일에 다음 한 줄씩만 있을 때, 세 곳에서 텔넷으로 접속한 결과로 맞는 것은?

```text
[/etc/hosts.allow]
in.telnetd : 192.168.30.66

[/etc/hosts.deny]
in.telnetd : 192.168.30.
```

- (ㄱ) 192.168.30.66
- (ㄴ) 192.168.30.11
- (ㄷ) 192.168.20.10

1. (ㄱ) 거부, (ㄴ) 거부, (ㄷ) 거부
2. (ㄱ) 허용, (ㄴ) 거부, (ㄷ) 허용
3. (ㄱ) 허용, (ㄴ) 거부, (ㄷ) 거부
4. (ㄱ) 거부, (ㄴ) 거부, (ㄷ) 허용

답: 2

`hosts.allow`를 먼저 보고, 맞는 줄이 있으면 그 자리에서 허용한다. (ㄱ)은 여기서 끝나므로 `hosts.deny`의 줄에 맞더라도 상관없다. (ㄴ)은 allow에 없고 deny의 `192.168.30.`에 맞아 거부된다.

3번을 고르기 쉬운 것은 (ㄷ) 때문이다. 어느 파일에도 맞는 줄이 없는 접속은 허용된다. 적은 것만 들이려면 `hosts.deny`에 `ALL : ALL`을 적어야 한다. 같은 설정이라도 SSH라면 답이 달라진다. 요즘의 SSH 서버는 이 두 파일을 보지 않는 것이 많다(2절).
:::

::: quiz 기출 2023년 1회 필기
서버를 살피는 명령과 쓰임을 **잘못** 짝지은 것은?

1. 8080번 포트를 열어 둔 프로세스 찾기: `ps -ef`
2. 쓸 수 있는 메모리와 스왑 보기: `free`
3. 메모리와 CPU의 움직임을 1초마다 보기: `vmstat 1`
4. 지웠는데 아직 열려 있는 파일 찾기: `lsof +L1`

답: 1

`ps -ef`에는 프로세스의 번호, 부모, 계정, 명령은 나오지만 포트가 나오지 않는다. 포트를 쥔 프로세스는 `lsof -i :8080`이나 `ss -tlnp`로 찾는다.

4번의 `lsof`는 열린 파일을 보여 주는 명령이다. 유닉스에서는 네트워크 연결도 파일처럼 다루므로 `-i`를 붙이면 포트까지 볼 수 있다. 2번과 3번은 둘 다 메모리를 보여 주지만, `free`는 지금의 양을, `vmstat`은 스왑과 디스크와 CPU까지 시간에 따라 보여 준다(1절, 31장 2절).
:::

::: quiz 기출 2020년 1회 필기
서버가 프로세스를 더 띄우지 못한다는 알림이 왔다. 이미 끝났는데 부모가 거두지 않은 프로세스가 쌓였는지, 그 부모가 누구인지 한 번에 보려고 한다. 알맞은 명령은?

1. `ps -eo pid,ppid,stat,comm | awk '$3 ~ /^S/'`
2. `ps -eo pid,ppid,user,comm | awk '$3 == "root"'`
3. `ps -eo pid,ppid,stat,comm | awk '$3 ~ /^Z/'`
4. `ps -eo pid,ppid,tty,comm | awk '$3 == "?"'`

답: 3

좀비 프로세스는 상태가 `Z`이고 이름 뒤에 `<defunct>`가 붙는다. 둘째 칸의 PPID가 결과를 거두지 않은 부모다. 부모를 고치거나 다시 시작하면 사라진다.

1번의 S는 요청을 기다리며 자는 프로세스라 정상이다. 4번은 터미널 없이 도는 것을 고르므로 데몬이 모두 나온다. 찾아낸 좀비에 `kill -9`를 보내도 이미 끝난 프로세스라 아무 일도 일어나지 않는다(1절).
:::

::: quiz 기출 2023년 4회 실기 실무형 16점
병원의 검사 장비를 다루는 옛 서버가 아직 텔넷을 쓴다. 장비를 바꿀 때까지 `xinetd`로 접속을 좁히려고 한다. 지금 설정에서 요구 사항에 어긋나는 줄은 고치고 없는 줄은 더해, 설정 파일에 적을 모양으로 쓰라.

1. 서비스를 켠다.
2. 검사실 대역 10.20.30.0/24에서만 받고, 그 가운데 10.20.30.99는 막는다.
3. 오전 8시부터 오후 6시까지만 받는다.
4. 한 주소가 동시에 셋까지만 붙게 하고, 1초에 스무 개가 넘게 들어오면 30초 동안 쉰다.

```text
service telnet
{
    disable         = yes
    socket_type     = stream
    protocol        = tcp
    wait            = no
    user            = root
    server          = /usr/sbin/in.telnetd
    only_from       = 10.20.0.0/16
    access_times    = 18:00-23:00
    per_source      = 10
    cps             = 30 20
}
```

답: 서술

1. `disable = no`
2. `only_from = 10.20.30.0/24`로 고치고 `no_access = 10.20.30.99`를 더한다.
3. `access_times = 08:00-18:00`
4. `per_source = 3`, `cps = 20 30`

채점 기준(4점씩)

- 1번: `disable`을 `no`로 고쳤다. 줄을 지운다고만 쓰면 2점이다.
- 2번: `only_from`의 대역을 좁히고 `no_access`를 더했다. 하나만 맞으면 2점이다.
- 3번: `access_times`를 08:00-18:00으로 고쳤다. 이름을 `access_time`으로 적으면 2점이다.
- 4번: `per_source`를 3으로, `cps`를 `20 30`으로 고쳤다. 하나만 맞으면 2점이다.

`cps`는 앞이 1초의 연결 수, 뒤가 쉬는 초라서 `30 20`과 뜻이 다르다. 동시에 뜨는 서버 전체를 제한하는 `instances`와 한 주소를 제한하는 `per_source`도 바꿔 쓰지 않는다.
:::

::: quiz 기출 2026년 2회 실기 서술형 12점
인쇄소의 옛 서버에서 찾은 파일이다. 물음에 답하라.

```text
# ls -l /etc/hosts.equiv
-rw-rw-rw- 1 lp lp 22 Jun 11  2018 /etc/hosts.equiv
# cat /etc/hosts.equiv
press01
press02 kim
+
```

1. 세 줄이 저마다 누구를 비밀번호 없이 들어오게 하는지 쓰라.
2. 이 파일을 당분간 써야 한다면 고쳐야 할 것을 네 가지 쓰라.
3. r 계열 서비스 대신 무엇을 써야 하는지, 까닭 두 가지와 함께 쓰라.

답: 서술

1. `press01`은 그 호스트의 사용자를 이름이 같은 계정으로 들인다. `press02 kim`은 그 호스트의 kim을 root를 뺀 아무 계정으로나 들인다. `+`는 모든 호스트의 누구든 들인다.
2. 첫째, 소유자를 root로 바꾼다. 둘째, 권한을 600 이하로 좁힌다. 셋째, `+`가 적힌 줄을 지운다. 넷째, 꼭 필요한 호스트와 계정만 남긴다.
3. SSH를 쓴다. r 계열은 오가는 내용을 암호화하지 않아 엿들을 수 있고, 비밀번호 대신 주소를 믿어 주소를 속이면 뚫린다. SSH는 내용을 암호화하고 키나 비밀번호로 본인을 확인한다.

채점 기준(4점씩)

- 1번: 세 줄의 뜻을 모두 맞게 썼다. 한 줄이 틀리면 2점이고, `+`의 뜻이 틀리면 점수가 없다.
- 2번: 소유자, 600 이하의 권한, `+` 없애기, 필요한 것만 남기기의 넷을 썼다. 하나에 1점씩이다.
- 3번: SSH와 까닭 둘(암호화하지 않음, 주소를 믿음)을 썼다. 까닭이 하나면 2점이다.
:::

### 예상 문제

::: quiz 예상 필기
네 회사의 `/etc/exports`에서 한 줄씩 옮겼다. 아무 주소에서나 붙어 파일을 고칠 수 있게 여는 줄은?

1. `/srv/scan 192.168.20.0/24(rw,root_squash)`
2. `/srv/scan *(ro,root_squash)`
3. `/srv/scan 192.168.20.0/24 (rw,root_squash)`
4. `/srv/scan 192.168.20.0/24(rw,no_root_squash)`

답: 3

주소와 괄호 사이에 빈칸이 있으면 한 줄이 둘로 나뉜다. 192.168.20.0/24는 옵션 없이 남아 기본값인 `ro`가 되고, 떨어져 나온 `(rw,root_squash)`는 모든 호스트에 쓰기를 준다. `exportfs -v`로 보면 `<world>`로 나온다.

4번도 위험하지만 위험의 종류가 다르다. 대역 안의 PC에서 root인 사람이 서버의 root 권한으로 파일을 다루게 되는 것이고, 바깥의 주소에는 열리지 않는다. 2번은 모두에게 열렸지만 읽기만 된다(5절).
:::

::: quiz 예상 필기
라우터가 아닌 웹 서버에서 커널 매개변수를 뽑았다. 안전한 값으로 고쳐야 할 것만 모은 것은?

```text
net.ipv4.ip_forward = 0
net.ipv4.conf.all.accept_redirects = 1
net.ipv4.conf.all.accept_source_route = 1
net.ipv4.icmp_echo_ignore_broadcasts = 1
```

1. `accept_redirects`, `accept_source_route`
2. `ip_forward`, `icmp_echo_ignore_broadcasts`
3. `accept_redirects`, `accept_source_route`, `icmp_echo_ignore_broadcasts`
4. `ip_forward`, `accept_redirects`

답: 1

`accept`가 든 이름은 1이 받아들이는 쪽이다. 길을 바꾸라는 ICMP와 보낸 쪽이 정한 길을 서버가 따를 까닭이 없으므로 둘 다 0으로 고친다. `ip_forward`는 이미 0이라 남의 패킷을 넘기지 않는다.

3번은 1이면 모두 위험하다고 본 답이다. `ignore`가 든 이름은 1이 답하지 않는 쪽이라, 여럿에게 보낸 핑에 답하지 않는 지금 값이 안전하다(6절).
:::

::: quiz 예상 필기
어느 서버는 `/tmp`를 따로 떼어 `nosuid`만 걸어 두었다. 이 `/tmp`에서 소유자가 root이고 권한이 `-rwsr-xr-x`인 프로그램이 나왔다. UID가 1000인 사용자가 이 프로그램을 실행하면 어떻게 되는가?

1. 실행이 거부되고 `Permission denied`가 뜬다
2. 실행되지만 유효 사용자 ID는 1000 그대로다
3. 실행되고 유효 사용자 ID가 0이 된다
4. 실행되고 실제 사용자 ID가 0이 된다

답: 2

`nosuid`는 그 파일 시스템에 있는 SetUID와 SetGID를 무시하게 한다. 실행을 막지는 않으므로 프로그램은 돌지만, 실행한 사람의 권한으로 돈다. `ls -l`에는 여전히 `s`가 보인다.

1번은 `noexec`를 걸었을 때의 모습이다. 3번은 옵션이 없는 보통 파일 시스템에서 일어나는 일이다. SetUID가 바꾸는 것은 유효 사용자 ID이므로 4번은 어느 쪽에서도 일어나지 않는다. `/tmp`에는 셋을 함께 거는 것이 보통이다(6절).
:::

::: quiz 예상 실기 단답형 3점
로그인하지 않은 사람에게 운영체제의 이름과 판이 보이지 않게 하고 경고문을 띄우려고 한다. 콘솔에서 로그인 이름을 묻기 전에 보이는 글은 (ㄱ) 파일에서 고친다. 로그인한 뒤에 보이는 글은 (ㄴ) 파일에 적는다. SSH로 접속한 사람에게 인증하기 전에 경고문을 보이려면 `sshd_config`에 (ㄷ) `/etc/issue.net`이라고 적는다. 빈칸에 들어갈 말을 적어라.

답: ㄱ = /etc/issue | issue / ㄴ = /etc/motd | motd / ㄷ = Banner

issue는 들어가기 전, motd는 들어간 뒤다. 네트워크로 로그인할 때 쓰는 파일이 `/etc/issue.net`인데, SSH 서버는 `Banner`로 가리켜야만 이 파일을 보여 준다.

`/etc/issue`에서는 `\S`(배포판), `\r`(커널의 판) 같은 표시를 지운다. 배너를 지워도 SSH가 처음에 주고받는 `SSH-2.0-OpenSSH_9.9` 같은 말은 남으므로 패치를 함께 한다(3절).
:::

::: quiz 예상 실기 실무형 16점
화물 회사의 배차 서버를 점검하며 `/etc/crontab`과, 거기 적힌 파일의 권한을 뽑았다. 물음에 답하라.

```text
[/etc/crontab]
10 4 * * *   root   /usr/local/bin/backup.sh
0 9 * * 1    root   /usr/local/bin/report.sh
*/5 * * * *  root   /var/tmp/.sys/updated
0 0 1 * 1    cargo  /home/cargo/bin/clean.sh

[ls -l]
-rwx------ 1 root  root      812 Nov 13 11:20 /usr/local/bin/backup.sh
-rwxrwxrwx 1 root  root      640 Nov 13 11:24 /usr/local/bin/report.sh
-rwxr-xr-x 1 root  root  1366912 Dec 19 02:41 /var/tmp/.sys/updated
-rwx------ 1 cargo cargo     388 Dec  1 09:05 /home/cargo/bin/clean.sh
```

1. 넷째 줄은 언제 도는지 쓰라.
2. 침입자가 심은 것으로 보이는 줄을 고르고 근거를 두 가지 쓰라.
3. 나머지 가운데 권한 때문에 위험한 작업을 고르고, 까닭과 고치는 명령을 쓰라.
4. 2번의 줄을 찾은 다음 할 일과, 허락한 사람만 `crontab`을 쓰게 하는 방법을 쓰라.

답: 서술

1. 매달 1일과 모든 월요일의 0시 0분에 돈다. 일과 요일을 둘 다 적으면 또는으로 읽는다.
2. 셋째 줄이다. 누구나 쓸 수 있는 `/var/tmp` 아래, 점으로 시작하는 숨은 폴더의 파일을 돌린다. 5분마다 root의 권한으로 돌게 해 두었고, 파일이 새벽 2시 41분에 생겼다.
3. `report.sh`다. 권한이 777이라 누구나 내용을 고칠 수 있고, 적어 넣은 명령이 월요일마다 root의 권한으로 돈다. `chown root:root /usr/local/bin/report.sh`와 `chmod 700 /usr/local/bin/report.sh`로 좁힌다.
4. 파일의 복사본과 해시값을 증거로 남긴 다음, 줄을 지우고 도는 프로세스를 끝내고 파일을 지운다. 다른 사용자의 표와 `/etc/cron.d/`도 확인한다. 앞으로는 `/etc/cron.allow`에 허락할 사람만 적어 두면 나머지는 `crontab`을 쓰지 못한다.

채점 기준(4점씩)

- 1번: 매달 1일과 모든 월요일이라고 썼다. 1일이면서 월요일인 날이라고 쓰면 점수가 없다.
- 2번: 셋째 줄을 고르고 근거 둘(누구나 쓰는 곳, 숨은 폴더, 새벽에 생김, 5분마다 root로 실행 가운데)을 썼다. 근거가 하나면 2점이다.
- 3번: `report.sh`를 고르고, 남이 고친 내용이 root로 돈다는 까닭과 권한을 좁히는 명령을 썼다. 까닭이나 명령 하나가 빠지면 2점이다.
- 4번: 증거를 남기고 지운다는 것과 `cron.allow`를 썼다. 하나만 쓰면 2점이다.
:::

## 다음 챕터

[로그 읽기](/study/infosec-engineer/35-logs)에서는 서버에 들어오고 나간 기록과 syslog의 설정을 읽고, 서버 한 대에 남은 로그로 침입의 흔적을 찾는다.
