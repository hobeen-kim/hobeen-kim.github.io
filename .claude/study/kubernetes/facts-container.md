# 사실 조사: 1부 컨테이너와 도커 (새 1~10장)

- 조사일 2026-12-24. 바탕: 옛 01~05장, 옛 47장 1절.
- 실습은 두 곳에서 했다. **[29.2]** 실습용 가상 머신의 도커(엔진 29.2.1, containerd 2.2.1, runc 1.3.4, Ubuntu 24.04, 커널 6.8, cgroup v2, arm64). **[29.10]** 그 안에 컨테이너로 띄운 최신 도커(`docker:29-dind`, 엔진 29.10.2, Compose v5.8.1, runc 1.5.3). 표시가 없으면 [29.2]다.
- 명령은 `docker`로 적었다. 실습 환경에서는 `$LAB/bin/d`로 바꿔 쓴다. `ra-…` 이름은 실험용이니 글에서는 새싹농장에 맞는 이름으로 바꾼다.
- 시간 값은 여럿이 함께 쓰는 가상 머신에서 잰 것이라 비율만 믿는다.

## 1. 새 장마다 볼 곳

| 새 장 | 이 파일의 절 |
|---|---|
| 01 컨테이너는 왜 생겼나 | 3.1, 4 |
| 02 도커로 첫 컨테이너 띄우기 | 3.2, 2.3 |
| 03 네임스페이스와 cgroup | 3.3, 2.2의 바 |
| 04 이미지는 층으로 쌓인다 | 3.4, 2.2의 사 |
| 05 Dockerfile로 이미지 굽기 | 3.5, 2.2의 가와 나 |
| 06 작고 안전한 이미지 | 3.6, 2.2의 라 |
| 07 컨테이너 네트워크 | 3.7 |
| 08 데이터 남기기 | 3.8, 2.2의 다 |
| 09 도커 컴포즈 | 3.9, 2.2의 다 |
| 10 도커 아래의 부품들 | 3.10, 2.1 |

## 2. 여러 장에 걸친 문제

### 2.1 지금 판 (2026-12-24)

| 이름 | 지금 안정판 | 날짜 | 알아 둘 것 |
|---|---|---|---|
| Docker Engine | 29.10.2 | 2026-12-10 | API 1.57, 받아 주는 가장 낮은 API는 1.40. 28은 지원이 끝났다 |
| Docker Desktop | 4.103.0 | 2026-12-15 | 엔진 29.10.2가 들어 있다 |
| BuildKit, Buildx | 0.35.2, 0.39.1 | 12-10, 11-19 | Dockerfile 문법은 1.29.0(11-11) |
| Docker Compose | 5.8.1 | 2026-11-27 | v2 다음이 v5다(3.9) |
| containerd | 2.4.4, 2.3.9(LTS) | 2026-12-22 | 1.7은 2026-09-30에 지원이 끝났다 |
| runc | 1.6.1, 1.5.4, 1.4.5 | 2026-12-18 | 1.3 이하는 지원이 끝났다 |
| OCI runtime, image, distribution | 1.3.0, 1.1.1, 1.1.1 | 2025-11-04, 03-03, 01-29 | runtime 1.3에 FreeBSD가, distribution 1.1에 딸린 것(서명 따위)을 찾는 referrers API가 들어갔다 |
| gVisor | release-20261224.0 | 날마다 | 판 번호가 날짜다 |
| Kata Containers | 4.5.0 | 2026-12-18 | 4.0(2026-07-20)에서 런타임을 Rust로 다시 썼다 |
| Spring Boot | 4.2.1 | 2026-12 | Java 17~27. 3.5의 무료 지원은 2026-06-30에 끝났다 |
| JDK | 27.0.1(최신), 25.0.5(LTS) | 2026-11 | 가장 새로운 LTS는 25다 |

출처: GitHub 릴리스(moby/moby, docker/compose, moby/buildkit, containerd/containerd, opencontainers/*, kata-containers), https://docs.docker.com/engine/release-notes/29/, https://github.com/containerd/containerd/blob/main/RELEASES.md, https://api.spring.io/projects/spring-boot/generations, https://api.adoptium.net/v3/info/available_releases

### 2.2 서로 다른 답, 함께 정할 것

- **가. ARG가 이미지에 남는가**: 옛 03장 32줄과 51줄은 "이미지에 남지 않는다", 180줄은 "히스토리에 남는다"고 한다. 180줄이 맞다. 컨테이너의 환경 변수에는 없지만 `docker history`에는 값이 그대로 보인다(3.6).
- **나. 명령마다 층이 생기는가**: 옛 03장 60줄은 `FROM`, `RUN`, `COPY`만 말하는데 230줄은 "각 명령은 레이어를 만들고"라고 한다. 파일을 바꾸는 명령(`RUN`, `COPY`, `ADD`, 폴더를 새로 만드는 `WORKDIR`)만 층을 만든다. `ENV`, `CMD`, `EXPOSE`, `USER`, `LABEL`, `ARG`는 설정만 바꾼다(history에서 0B).
- **다. PostgreSQL 이미지의 데이터 경로**: 옛 04장(121, 160줄)과 47장(169줄)은 `postgres:16`에 `/var/lib/postgresql/data`다. 18부터는 볼륨을 **`/var/lib/postgresql`**에 붙여야 한다. 옛 경로를 쓰면 컨테이너가 오류를 내고 꺼진다(3.8). 새 글이 `postgres:18`을 쓴다면 08, 09, 23, 42, 62장이 모두 새 경로여야 한다.
- **라. 낡은 이미지 태그**: `node:20`(2026-04-30 지원 끝), `golang:1.22`(2025-02-11 끝), `nginx:1.27`(2025-06-24 끝), `gcr.io/distroless/static-debian12`(더는 갱신하지 않음, debian13으로). 옛 02, 03, 04, 47장에 흩어져 있다.
- **마. shim은 몇 개인가**: 옛 05장 89줄 "컨테이너마다 하나씩"은 도커에서만 맞다. 쿠버네티스 노드에서는 **파드마다 하나**다(3.10).
- **바. 실습 출력과 최신 판의 차이**: 실습용 도커는 29.2.1이다. 최신 판과 눈에 띄게 다른 것은 셋이다. time 네임스페이스(29.5부터 컨테이너마다 따로), containerd를 dockerd 안에 품는 방식(29.8부터, containerd가 깔려 있지 않을 때), `docker image inspect`의 크기(29.8부터 푼 크기까지 센다).
- **사. 다시 빌드하면 `<none>` 이미지가 쌓이는가**: 옛 저장소(overlay2)의 이야기다. containerd 저장소에서는 같은 태그로 다시 빌드하면 옛 이미지가 바로 지워진다(두 판에서 확인, 3.4).

### 2.3 기본값 한눈에

| 무엇 | 기본값 | 출처 |
|---|---|---|
| `docker stop`이 기다리는 시간 | 10초. 29.7부터 데몬 옵션 `default-stop-timeout`으로 바꿀 수 있다 | CLI 문서, 실측 10.2~10.7초 |
| 먼저 보내는 신호 | 이미지의 `STOPSIGNAL`, 없으면 SIGTERM. nginx는 SIGQUIT, postgres는 SIGINT | `docker image inspect` |
| 재시작 정책 | `no`. 켜면 100ms부터 두 배씩, 길어야 1분 간격 | https://docs.docker.com/reference/cli/docker/container/run/ |
| 메모리, CPU, PID 한도 | 없음(`max`) | 실측 |
| `--memory`만 줬을 때의 스왑 | 메모리와 같은 양만큼 더 | https://docs.docker.com/engine/containers/resource_constraints/ |
| 열린 파일 수(`ulimit -n`) | 1024(최대 524288). 29.0에서 1048576에서 내려왔다 | 릴리스 노트, [29.10] 실측 |
| 로그 | `json-file`, 크기 제한과 회전 **없음** | https://docs.docker.com/engine/logging/configure/ |
| 포트 열기(`-p 8080:80`) | 모든 주소(`0.0.0.0`과 `[::]`) | https://docs.docker.com/engine/network/port-publishing/ |
| 방화벽 도구 | iptables. nftables는 아직 실험 기능 | https://docs.docker.com/engine/network/packet-filtering-firewalls/ |
| 이미지 저장소 | 29.0부터 **새로 깐 곳**은 containerd(overlayfs). 올려 깐 곳은 overlay2 그대로 | https://docs.docker.com/engine/storage/containerd/ |
| 기본 브리지, 안쪽 DNS | `docker0`, 172.17.0.0/16. DNS는 호스트의 것을 베낀다. 직접 만든 네트워크는 127.0.0.11 | 실측 |
| 권한(capability) | 14개만. seccomp 기본 프로필과 (있으면) AppArmor가 켜진다 | 실측, https://docs.docker.com/engine/security/ |
| `HEALTHCHECK` | interval 30s, timeout 30s, start-period 0s, start-interval 5s, retries 3 | https://docs.docker.com/reference/dockerfile/ |

## 3. 장마다

### 3.1 새 01장: 컨테이너는 왜 생겼나 (옛 01의 1)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 30 | VM 부팅 "수십 초" | 보통의 가상 머신 이야기다. 마이크로VM은 시작 명령에서 게스트의 init까지 125ms 이하를 목표로 한다(Firecracker SPECIFICATION.md). "보통 수십 초"로 누그러뜨린다 |

**빠진 것**
- 맥과 윈도에서는 컨테이너가 리눅스 가상 머신 안에서 돈다. "호스트 커널"은 노트북이 아니라 그 가상 머신의 커널이다.
- 무엇을 내주나: 커널을 함께 쓴다, 리눅스 컨테이너는 리눅스 커널이 있어야 한다, CPU 종류(arm64, amd64)가 맞아야 한다.
- 어디서 왔나: 네임스페이스는 커널 2.6.15~2.6.26(2008-07)에, cgroup은 2.6.24에 들어갔다(https://docs.docker.com/engine/security/). OCI는 2015-06-22에 도커와 CoreOS 등이 시작했다(https://opencontainers.org/about/overview/). 도커가 만든 것은 기술보다 "이미지로 묶어 나르는 방법"이다.

**살릴 것**: "호스트 커널을 함께 쓰는 격리된 프로세스"라는 한 문장(22줄). VM과 컨테이너를 함께 쓴다는 상자(57~59줄).

**실험: 같은 커널, 다른 배포판**
```text
$ docker run --rm alpine:3 uname -r
6.8.0-100-generic                 ← 호스트(Ubuntu 24.04)의 uname -r과 같다
$ docker run --rm alpine:3 head -1 /etc/os-release
NAME="Alpine Linux"               ← 파일은 알파인 것이다
```
뜨는 데 걸리는 시간: `docker run --rm alpine:3 true`를 다섯 번 돌려 0.19~0.39초(명령이 오가는 시간 포함).

### 3.2 새 02장: 도커로 첫 컨테이너 띄우기 (옛 02)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 57, 85, 99, 102 | `nginx:1.27` | 지원이 끝났다. `nginx:alpine`이나 지금 판(1.30, 1.31)을 쓴다 |
| 76~79 | 이름을 레지스트리, 네임스페이스, 리포지터리, 태그로 나눔 | 규격에서는 `team/api-server` 전체가 리포지터리다. 줄여 쓰는 규칙이 빠졌다: `nginx`는 `docker.io/library/nginx:latest`다 |
| 86 | `sha256:5e2b3f1a...` | 지어낸 값이다. 실제 값으로 바꾼다(3.4) |
| 109 | `docker exec -it web bash` | 알파인 계열에는 bash가 없다. `sh`로 적는다 |
| 152~168 | 상태 이름에 stopped와 removed | 도커가 쓰는 상태는 `created`, `running`, `paused`, `restarting`, `removing`, `exited`, `dead`다. 멈춘 것은 `exited`로 보이고, 지운 것은 상태가 아니라 없어진다 |
| 170 | SIGTERM을 보낸다 | 이미지가 `STOPSIGNAL`을 정했으면 그 신호다(nginx SIGQUIT) |

**빠진 것**
- `docker run`은 받기, 만들기, 시작하기 셋이다. 이미지가 없으면 `Unable to find image '…' locally`가 먼저 나온다.
- 주 프로세스가 끝나면 컨테이너도 끝난다. `docker run -d alpine:3`은 바로 `Exited (0)`이 된다.
- 종료 코드: 125(도커가 옵션을 못 알아들음), 126(실행할 수 없는 파일), 127(그런 명령이 없음), 137(SIGKILL), 143(SIGTERM). 모두 실측했다.
- 로그는 끝없이 자란다. 2만 줄이 2.3MB였다. `--log-opt max-size=100k --log-opt max-file=2`를 주면 100KB마다 새 파일로 넘어가고 둘만 남긴다. 문서는 `local` 드라이버를 권한다.
- 도커 데스크톱은 직원이 250명을 넘거나 연 매출이 1천만 달러를 넘는 회사에서는 유료다(https://docs.docker.com/desktop/setup/install/mac-install/). 리눅스의 도커 엔진은 무료다.
- Docker Hub의 받기 제한: 로그인하지 않으면 IPv4 주소(또는 IPv6 /64)마다 6시간에 100번, 무료 계정은 200번, 유료는 제한 없음. 넘으면 429다. 회사나 CI처럼 주소를 함께 쓰면 금방 찬다. 실제 응답과 다른 점은 5절에 있다.
- `docker image ls`의 모양이 29.0부터 바뀌었다. 열이 `IMAGE  ID  DISK USAGE  CONTENT SIZE  EXTRA`이고 `U`는 쓰는 중이라는 뜻이다. 태그 없는 이미지는 `-a`를 줘야 보인다. 옛 글과 인터넷의 `REPOSITORY TAG IMAGE ID CREATED SIZE`와 다르다.

**살릴 것**: 이미지는 클래스, 컨테이너는 인스턴스(46~53줄). `:latest`는 최신이 아니라 기본 태그 이름일 뿐이라는 경고(89~91줄). `run` 옵션 모음(136~145줄).

**실험 1: 처음부터 끝까지**
```text
$ docker run -d --name farm-api -p 127.0.0.1:18436:8080 farm-api:1.0
ec345600f26eed57b162fc1dba70e90669cc72ba73fe904b45606b8558a92e07
$ docker ps
CONTAINER ID   IMAGE                  COMMAND           CREATED         STATUS        PORTS                       NAMES
ec345600f26e   farm-api:1.0   "python app.py"   2 seconds ago   Up 1 second   127.0.0.1:18436->8080/tcp   farm-api
$ curl http://127.0.0.1:18436/
{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "ec345600f26e"}   ← 호스트 이름이 컨테이너 ID 앞 열두 자리
$ docker logs farm-api
{"time": "02:36:50", "pod": "ec345600f26e", "event": "started", "version": "1.0"}
{"time": "02:36:51", "pod": "ec345600f26e", "method": "GET", "path": "/", "status": 200}
$ docker stop farm-api && docker ps -a      ← STATUS가 Exited (0), PORTS는 비어 있다
```
**실험 2: 상태 바뀜** (`docker inspect -f '{{.State.Status}}'`): create 뒤 `created`, start 뒤 `running`, pause 뒤 `paused`(`Up … (Paused)`), stop 뒤 `exited`(`Exited (3)`처럼 종료 코드가 붙는다). `-a` 없는 `docker ps`에는 멈춘 것이 안 보인다.

**자주 보는 오류 문장**
```text
Conflict. The container name "/web" is already in use by container "6d20ab28…". You have to remove (or rename) that container
cannot remove container "web": container is running: stop the container before removing or force remove
Bind for :::8080 failed: port is already allocated          ← 컨테이너는 Created 상태로 남는다
```
**실험 3: 스스로 다시 뜨기**: `--restart on-failure:3`으로 띄우고 `/crash`를 부르면 `RestartCount`가 1, 2로 늘고 로그에 `crash` 다음 `started`가 다시 찍힌다.

### 3.3 새 03장: 네임스페이스와 cgroup (옛 01의 2, 3, 5)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 14, 67~74 | 네임스페이스 여섯(pid, net, mnt, uts, ipc, user) | 리눅스에는 여덟이다. cgroup과 time이 빠졌다(https://man7.org/linux/man-pages/man7/namespaces.7.html) |
| 74, 89 | user 네임스페이스로 root를 비특권 사용자로 바꾼다 | 기능은 맞지만 **도커는 기본으로 쓰지 않는다**. `userns-remap`이나 rootless를 켜야 한다. `userns-remap`을 켜면 containerd 이미지 저장소를 못 쓴다 |
| 105 | cgroup으로 네트워크 대역폭도 제한 | v2의 컨트롤러는 `cpuset cpu io memory hugetlb pids rdma misc`다(실측). 대역폭 제한은 없다 |
| 107~110 | v1과 v2가 공존 | v1은 없어지는 중이다. 도커 29.0, containerd 2.2, runc 1.4가 폐기를 예고했고(도커와 containerd는 2029-05까지 지원), 쿠버네티스는 1.35부터 v1 노드에서 kubelet이 기본으로 뜨지 않는다(https://kubernetes.io/docs/concepts/architecture/cgroups/) |
| 186 | 기본 컨테이너는 "모든 capability" | 14개뿐이다. 모두 갖는 것은 `--privileged`다 |
| 196 | seccomp가 "커널 진입 전에" 막는다 | 커널 입구에서, 시스템 콜이 실행되기 전에 거른다. 도커는 기본으로 켠다(300여 개 가운데 44개쯤을 막음) |
| 200~207 | 권한을 줄인 `nginx` 실행 예 | **돌지 않는다.** `mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)`을 내고 `Exited (1)`. 아래의 고친 명령을 쓴다 |

그대로 되는 예: `unshare`(80~86줄), `/sys/fs/cgroup/demo`에 `200M`을 적는 예(113~118줄). 둘 다 리눅스에서 root로 해야 한다. 맥에서는 할 수 없으니 아래처럼 `docker run`으로 되는 실험을 앞에 둔다.

**살릴 것**: "네임스페이스는 무엇을 볼 수 있는가, cgroup은 얼마나 쓸 수 있는가"(105, 213줄).

**실험 1: 프로세스 하나에 번호가 둘**
```text
$ docker run -d --name ns --memory 64m alpine:3 sleep 600
$ docker exec ns ps
PID   USER     TIME  COMMAND
    1 root      0:00 sleep 600          ← 안에서는 1번
   13 root      0:00 ps
$ docker top ns
UID    PID     PPID    …   CMD
root   12264   12242   …   sleep 600    ← 밖에서는 12264번
$ docker run --rm --pid=host alpine:3 grep -E '^(Name|NSpid)' /proc/12264/status
Name:   sleep
NSpid:  12264   1                       ← 같은 프로세스의 두 번호
```
12264 자리에는 `docker inspect -f '{{.State.Pid}}' ns`의 값을 넣는다. `--pid=host`는 가상 머신의 프로세스를 보여 주므로 맥에서도 된다.

**실험 2: 네임스페이스 번호 견주기**. 안에서는 `docker exec ns ls -l /proc/self/ns`, 호스트의 것은 `docker run --rm --privileged --pid=host alpine:3 readlink /proc/1/ns/pid`(특권이 없으면 `Permission denied`).
```text
        호스트의 1번   컨테이너
pid     4026531836    4026533543    다름. net, mnt, uts, ipc, cgroup도 다르다
user    4026531837    4026531837    같음
time    4026531834    4026531834    같음. 29.5부터는 다르다([29.10]에서 확인)
```
time 네임스페이스는 켜진 뒤 흐른 시간(`/proc/uptime`)만 나누고 지금 시각(`date`)은 나누지 않는다.

**실험 3: 한도가 적히는 파일**
```text
$ docker run --rm --memory 64m --cpus 0.5 --pids-limit 100 alpine:3 sh -c \
    'cd /sys/fs/cgroup; cat memory.max memory.swap.max cpu.max pids.max; free -m | head -2; nproc'
67108864            ← memory.max: 64MiB
67108864            ← memory.swap.max: 따로 안 주면 같은 양의 스왑을 더 준다
50000 100000        ← cpu.max: 0.1초마다 0.05초
100
              total        used        free …
Mem:           3906        1648          91 …   ← free는 한도가 아니라 호스트를 보여 준다
4                                               ← nproc도 호스트의 CPU 수다
```
한도를 주지 않으면 `max`, `max`, `max 100000`, `max`다. `free`와 `nproc`이 한도를 모른다는 것이 JVM 이야기(3.6)로 이어진다.

**실험 4: 메모리를 넘기면**
```text
$ docker run --name oom --memory 64m alpine:3 sh -c \
    'dd if=/dev/zero of=/dev/null bs=100M count=1; echo "dd: $?"; cat /sys/fs/cgroup/memory.events'
Killed
dd: 137
low 0
high 0
max 19              ← 한도에 부딪힌 횟수
oom 1
oom_kill 1          ← 커널이 죽인 프로세스 수
oom_group_kill 0
$ docker inspect -f 'exit={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}}' oom
exit=0 OOMKilled=true
```
- 1번 프로세스(sh)는 살고 자식(dd)만 죽었다. 그래서 **종료 코드는 0인데 `OOMKilled`는 true**다. `dd`를 바로 돌리면 1번이 죽어 `Exited (137)`이 된다.
- 새싹농장 API로도 된다. `--memory 64m`으로 띄우고 `/leak?mb=20`을 부르면 두 번째까지 답하고(`57.2MiB / 64MiB`), 세 번째에 연결이 끊기며 `Exited (137)`, `OOMKilled=true`. **로그에는 아무 말도 없다.** 마지막 줄이 두 번째 요청이다.
- 실습 가상 머신에는 스왑이 없어 바로 죽는다. 스왑이 있는 서버는 먼저 느려진다.

**실험 5: CPU를 넘기면 죽지 않고 느려진다**. 같은 셈을 `--cpus`만 바꿔 돌리고 `cpu.stat`을 봤다.

| `--cpus` | 걸린 시간 | 멈춘 주기 / 전체 주기 |
|---|---|---|
| 1 | 0.82초 | 0 / 9 |
| 0.5 | 1.33초 | 13 / 14 |
| 0.2 | 3.85초 | 39 / 39 |

**격리가 약한 곳**
- 안에서 호스트의 커널 판, 전체 메모리, CPU 수, 부하(`/proc/loadavg`)가 보인다. `dmesg`, `mount`, 네트워크 장치 만들기는 막힌다.
- 기본 14개: chown, dac_override, fowner, fsetid, kill, setgid, setuid, setpcap, net_bind_service, net_raw, sys_chroot, mknod, audit_write, setfcap(`CapEff: 00000000a80425fb`). `--privileged`는 `000001ffffffffff`이고 seccomp와 AppArmor가 꺼지며 `/dev`의 장치가 15개에서 191개로 는다.
- `docker run -v /:/host …`를 할 수 있는 사람은 호스트의 root나 마찬가지다. 도커 소켓을 컨테이너에 넣어 주는 것도 같다(https://docs.docker.com/engine/security/).

**고친 예(돌아간다)**
```bash
docker run -d --cap-drop=ALL --security-opt=no-new-privileges --read-only farm-api:1.0
docker run -d --user 1000:1000 --cap-drop=ALL --security-opt=no-new-privileges --read-only \
  --tmpfs /var/cache/nginx:uid=1000,gid=1000 --tmpfs /run:uid=1000,gid=1000 nginx:alpine
```

### 3.4 새 04장: 이미지는 층으로 쌓인다 (옛 01의 4, 옛 02의 3)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 01장 136, 169 | OverlayFS와 "스토리지 드라이버" | 원리는 그대로다. 다만 29.0부터 새로 깐 도커는 스토리지 드라이버(overlay2)가 아니라 containerd의 overlayfs 스냅샷터를 쓴다. 옛 글이 가리킨 문서에도 옛 방식 설명이라는 안내가 붙었다 |
| 01장 153 | 100개를 띄워도 이미지 층은 한 번만 저장 | 맞다. 다만 containerd 저장소는 받은 압축본과 푼 것을 **둘 다** 갖고 있어 디스크를 더 쓴다 |
| 01장 155~167 | 손으로 하는 overlay 실험 | 된다. 파일을 **지웠을 때**가 빠졌다 |

**빠진 것**
- 지우기도 층에 적힌다. 겹친 곳에서 `other.txt`를 지우면 위층에 `c--------- 0, 0 other.txt`라는 가림 표시(whiteout)가 생기고 아래층의 파일은 그대로다. 그래서 다음 `RUN`에서 지워도 이미지가 작아지지 않는다(3.6).
- 태그, 인덱스, 매니페스트, 설정과 층이 이어지는 모양. 여러 CPU용 이미지.

**살릴 것**: lowerdir, upperdir, merged 세 이름(149~151줄). 받을 때 이미 가진 층은 건너뛴다는 설명(169줄).

**실험 1: 층 보기**
```text
$ docker history --format 'table {{.CreatedBy}}\t{{.Size}}' farm-api:1.0
CREATED BY                                      SIZE
CMD ["python" "app.py"]                         0B
EXPOSE [8080/tcp]                               0B
USER 10001                                      0B
ENV APP_VERSION=1.0                             0B
ARG APP_VERSION=1.0                             0B
COPY app.py . # buildkit                        16.4kB
RUN /bin/sh -c pip install --no-cache-dir -r…   16.9MB
COPY requirements.txt . # buildkit              12.3kB
WORKDIR /app                                    8.19kB
 …(여기부터 파이썬 이미지의 층)…
ADD alpine-minirootfs-3.25.1-aarch64.tar.gz …   9.31MB
```
`--format` 없이 보면 나오는 `IMAGE` 열의 `<missing>`은 오류가 아니다. 중간 이미지를 따로 남기지 않는다는 뜻이다.

**실험 2: 두 이미지가 층을 나눠 쓴다**: `docker image inspect -f '{{range .RootFS.Layers}}{{println .}}{{end}}'`로 보면 `farm-api:1.0`과 `:2.0`의 층 여덟 개가 **모두 같다**. 다른 것은 `APP_VERSION` 환경 변수, 곧 설정뿐이다. `docker system df -v`의 SHARED SIZE는 75.75MB로 나온다(29.5 전에는 압축본을 함께 쓰는 몫을 빼먹는다).

**실험 3: 쓰기 계층**
```text
$ docker exec a sh -c 'echo hello > /memo.txt; echo "# changed" >> /etc/profile; rm /etc/motd'
$ docker diff a
C /etc
C /etc/profile        ← C 바뀜: 이미지의 파일을 위층으로 베껴 와 고쳤다
D /etc/motd           ← D 지워짐
A /memo.txt           ← A 새로 생김
```
같은 이미지로 띄운 `b`에는 `/memo.txt`가 없다. `docker stop`과 `start`를 거쳐도 `a`의 파일은 남고, `docker rm` 뒤 새로 띄우면 없다. `docker ps -s`의 SIZE는 쓰기 계층, virtual은 이미지까지 더한 크기다.

**실험 4: 태그는 옮겨 가고 다이제스트는 내용의 해시다**
```text
$ docker buildx imagetools inspect --raw alpine:3 | shasum -a 256
deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e      ← 매니페스트 글자들의 해시가
$ docker image inspect -f '{{.RepoDigests}}' alpine:3
[alpine@sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e]   ← 그대로 다이제스트다
```
파일 한 줄만 바꿔 같은 태그로 두 번 빌드하면 ID가 `1ebd9f85…`에서 `d5836fd7…`로 바뀐다. 옛 이미지로 띄워 둔 컨테이너는 계속 돌고, `docker ps`의 IMAGE 칸이 태그 대신 `51a5a159b213` 같은 ID로 바뀐다. 이때 옛 이미지는 목록에서도 사라진다(moby/moby#46904에서 논의 중).

**실험 5: 여러 CPU용 이미지**: `docker image ls --tree alpine:3`은 `linux/amd64`, `linux/arm64/v8` 등 여덟 가지를 보여 주고, 받은 것(arm64)만 크기가 있다. 인덱스(`application/vnd.oci.image.index.v1+json`) 하나가 매니페스트 여럿을 가리키고, 매니페스트는 설정 하나와 층들을 가리킨다. 알파인은 층이 하나(4,209,212바이트)다. 인덱스에는 `unknown/unknown`이라는 항목도 섞여 있는데 만든 과정의 기록(attestation)이다.
CPU가 안 맞을 때: `docker run --platform linux/s390x alpine:3 uname -m`은 `exec /bin/uname: exec format error`, 종료 코드 255. amd64는 맥의 가상 머신에 흉내 내는 도구(QEMU, Rosetta)가 있어 돌아갈 때가 많다. 그래서 "내 맥에서는 됐는데 서버에서 안 된다"가 생긴다.

### 3.5 새 05장: Dockerfile로 이미지 굽기 (옛 03의 1, 2)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 26 | `FROM`이 모든 Dockerfile의 시작점 | `ARG`만은 `FROM` 앞에 올 수 있다 |
| 32, 51 | `ARG`는 흔적이 남지 않는다 | `docker history`에 값까지 남는다. 문서도 비밀값에 쓰지 말라고 경고한다(https://docs.docker.com/reference/dockerfile/) |
| 40~49 | `CMD`와 `ENTRYPOINT` 예 | 돌려 보니 맞다. 대괄호를 쓰는 모양(exec form)과 그냥 쓰는 모양(shell form)의 차이가 빠졌다 |
| 60, 230 | 명령마다 층 | 2.2의 나 |
| 166 | 빌드 문맥은 "데몬에 보내는 파일들" | BuildKit은 쓰는 파일만 보낸다. `COPY a.txt /`는 30MB짜리 파일이 옆에 있어도 35B만 보냈다. `COPY . .`이면 31.47MB를 모두 보내고 `.env`까지 이미지에 들어간다. `.dockerignore`는 여전히 필요하다 |
| 185 | BuildKit이 기본 | 맞다. 엔진 23.0부터다. `docker build`가 곧 `docker buildx build`다 |
| 226 | 여러 CPU용 빌드에 `--push` | containerd 저장소에서는 `--push` 없이 `docker build --platform linux/amd64,linux/arm64 -t … .`가 된다([29.10] 확인). overlay2에서는 따로 빌더가 있어야 한다 |

**빠진 것**
- `RUN`의 캐시는 명령의 글자만 본다. `apk add curl`은 몇 달 뒤에도 옛 결과를 쓴다. 새로 받으려면 `--no-cache`, 바탕 이미지까지 새로 받으려면 `--pull`이다. `apt-get update`와 `install`은 한 `RUN`에 둔다.
- `COPY`의 캐시는 내용과 권한을 보고 고친 시각은 안 본다. `touch`만 하면 캐시가 살고 `chmod`를 하면 깨진다(실측).
- 태그는 움직이므로 바탕 이미지를 고정하려면 `alpine:3.25@sha256:…`처럼 다이제스트를 붙인다. 대신 보안 수정도 자동으로 오지 않는다.

**살릴 것**: 의존성 먼저, 소스 나중(74~85줄). "한 층의 캐시가 깨지면 그 아래도 모두 깨진다"(62줄).

**실험 1: 캐시와 순서**(`$LAB/app/`)

| 무엇을 바꿨나 | requirements 먼저 | `COPY . .` 먼저 |
|---|---|---|
| 첫 빌드 | 3.7초 | 2.6초 |
| 아무것도 안 바꿈 | 0.4초 | 0.8초(`touch`만 함) |
| `app.py` 한 줄 | **0.2초**(pip는 CACHED) | **10.6초**(pip를 다시 돌림. 망에 따라 2~10초) |
| `requirements.txt` 한 줄 | 2.6초 | 재지 않음(pip를 다시 돌린다) |

`docker build --progress=plain`으로 보면 단계마다 `CACHED`가 찍힌다. `app.py`만 고치면 `[4/5] RUN pip install …`까지 `CACHED`이고 `[5/5] COPY app.py .`만 다시 돈다.

**실험 2: ENTRYPOINT와 CMD**(`ENTRYPOINT ["python","app.py"]`, `CMD ["--port","8080"]`)
```text
docker run img                         → ['app.py', '--port', '8080']
docker run img --port 9090             → ['app.py', '--port', '9090']
docker run img sh                      → ['app.py', 'sh']          ← 셸이 열리지 않는다
docker run --entrypoint sh img -c 'echo hi' → hi
```
**실험 3: 끝내라는 신호가 닿는가**

| 이미지의 시작 명령 | 1번 프로세스 | `docker stop` | 종료 코드 |
|---|---|---|---|
| `CMD ["python","app.py"]` | python | 0.1초. 로그에 `stopping`, `stopped` | 0 |
| 시작 스크립트에서 `python app.py` | sh | **10.2초**. 앱은 신호를 못 받음 | **137** |
| 시작 스크립트에서 `exec python app.py` | python | 0.5초 | 0 |
| `sleep 600` | sleep | 10.7초 | 137 |
| `docker run --init … sleep 600` | docker-init | 0.2초 | 143 |

- 까닭: 네임스페이스의 1번 프로세스에는 스스로 처리기를 단 신호만 전달된다(https://man7.org/linux/man-pages/man7/pid_namespaces.7.html). 안에서 `kill -9 1`을 해도 죽지 않는다.
- "대괄호 없이 쓰면 sh가 1번이 된다"는 셸마다 다르다. 데비안(dash)은 그렇고, 알파인(busybox)은 마지막 명령이 sh의 자리를 이어받아 앱이 1번이 된다(실측). 셸에 기대지 말고 대괄호로 쓴다. 18장의 파드 끝내기로 이어진다.

**실험 4: 올리기**([29.10], `registry:3`을 `localhost:5000`에 띄움): 1.0을 올릴 때는 층마다 `Pushed`, 환경 변수만 다른 1.1은 `Layer already exists`이고 설정 하나만 `Pushed`. 끝에 `1.1: digest: sha256:8080…`이 나온다. 29.10부터는 `insecure-registries`를 직접 적어 둔 곳에서 localhost 레지스트리를 저절로 봐주지 않는다.

### 3.6 새 06장: 작고 안전한 이미지 (옛 03의 3~5, 옛 47의 1)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 03장 102~149 | `golang:1.22`, `node:20`, `distroless/static-debian12` | 모두 지원이 끝났다. 1.27, 24나 26, `static-debian13`(https://github.com/GoogleContainerTools/distroless) |
| 03장 162 | distroless가 "가장 안전" | 공격할 거리가 적을 뿐이다. 앱과 라이브러리의 취약점은 그대로다 |
| 47장 42~56 | 여러 단계 빌드로 "빌드 의존성을 제외" | 빌드 단계가 이미 `npm ci --omit=dev`이고 두 단계의 바탕이 같으며 `/app`을 통째로 옮긴다. **단계를 나눈 효과가 없다** |
| 47장 51, 53 | `adduser … app`, `USER app` | 이름으로 적으면 쿠버네티스의 `runAsNonRoot: true`에서 뜨지 않는다. **번호로 적는다**(아래) |

**살릴 것**: `.dockerignore` 예(168~177줄), secret과 cache 마운트 예(192~207줄, 문법이 맞다).

**실험 1: 여러 단계 빌드.** PostgreSQL 드라이버 `psycopg2`(C 소스를 컴파일해야 한다)를 까는 이미지
```dockerfile
FROM python:3.14-alpine AS build
WORKDIR /app
RUN apk add --no-cache build-base libpq-dev
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.14-alpine
WORKDIR /app
RUN apk add --no-cache libpq
COPY --from=build /install /usr/local
COPY app.py .
USER 10001:10001
CMD ["python", "app.py"]
```
| | 크기 | gcc | 큰 층 |
|---|---|---|---|
| 한 단계 | 448MB | 있음 | `apk add build-base libpq-dev` 260MB |
| 두 단계 | 80.2MB | 없음 | `COPY /install` 1.63MB, `libpq` 528kB |

`libpq-dev` 대신 `postgresql-dev`를 깔면 한 단계가 1.04GB가 된다. 첫 빌드는 1분이 넘는다.

**실험 2: 나중에 지워도 작아지지 않는다**: 20MB를 만드는 `RUN`과 지우는 `RUN`을 나누면 55.5MB, 한 `RUN`에 묶으면 13.5MB.

**바탕 이미지의 크기**(받는 크기, 압축, amd64, Docker Hub 2026-12)

| 이미지 | MB | 이미지 | MB |
|---|---|---|---|
| alpine:3 | 3.9 | eclipse-temurin:25-jdk | 151 |
| debian:13-slim | 29.9 | eclipse-temurin:25-jre | 117 |
| ubuntu:26.04 | 42.2 | eclipse-temurin:25-jre-alpine | 78 |
| python:3.14 | 417 | node:24 | 410 |
| python:3.14-slim | 43.8 | node:24-slim | 81 |
| python:3.14-alpine | 18.2 | node:24-alpine | 63 |

distroless `static-debian13`은 2MiB쯤이다. 셸이 없어서 `docker run … sh`가 `exec: "sh": executable file not found in $PATH`로 실패한다. `:nonroot` 태그의 사용자는 65532다.

**root로 돌리지 않기**
- `alpine`, `python`, `nginx`, `postgres`, `mysql` 이미지는 모두 `User`가 비어 있다. 곧 root로 시작한다. postgres와 mysql은 시작 스크립트가 스스로 다른 사용자로 바꾼다.
- `USER 10001`만 적으면 그룹은 root다: `uid=10001 gid=0(root)`. `USER 10001:10001`로 적으면 둘 다 바뀐다. `$LAB/app/Dockerfile`은 앞의 모양이다.
- 이름과 번호의 차이(쿠버네티스 1.37, `runAsNonRoot: true`): `USER app`은 `CreateContainerConfigError`, `container has runAsNonRoot and image has non-numeric user (app), cannot verify user is non-root`. `USER 10001`은 Running.

**실험 3: 비밀값이 남는 곳**

| 넣은 방법 | 어디에 남나 |
|---|---|
| `ARG NPM_TOKEN`과 `--build-arg` | `docker history --no-trunc`에 `ARG NPM_TOKEN=tok-1234`와 `RUN \|1 NPM_TOKEN=tok-1234 …`. 빌드할 때 `SecretsUsedInArgOrEnv` 경고도 나온다 |
| `COPY token.txt`, 다음 `RUN`에서 `rm` | 컨테이너에서는 안 보이지만 `docker save`로 꺼낸 층에 `tok-5678`이 그대로 있다 |
| `RUN --mount=type=secret,id=npm_token` | 남지 않는다. 그 `RUN` 동안만 `/run/secrets/npm_token`(메모리 파일 시스템)에 있다. `env=NPM_TOKEN`을 붙이면 환경 변수로도 받는다 |

비밀값을 바꿔도 캐시는 깨지지 않는다(https://docs.docker.com/build/cache/invalidation/).

**Spring Boot 앱**(출처: https://docs.spring.io/spring-boot/reference/packaging/container-images/dockerfiles.html, https://docs.spring.io/spring-boot/reference/packaging/aot-cache.html)
- 권하는 순서: 빌드 단계에서 jar를 풀고, 네 층(`dependencies`, `spring-boot-loader`, `snapshot-dependencies`, `application`)을 따로 `COPY`한다. 문서의 바탕 이미지는 `bellsoft/liberica-openjre-debian:25-cds`다.
```dockerfile
RUN java -Djarmode=tools -jar application.jar extract --layers --destination extracted
...
COPY --from=builder /builder/extracted/dependencies/ ./
COPY --from=builder /builder/extracted/spring-boot-loader/ ./
COPY --from=builder /builder/extracted/snapshot-dependencies/ ./
COPY --from=builder /builder/extracted/application/ ./
RUN java -XX:AOTCacheOutput=app.aot -Dspring.context.exit=onRefresh -jar application.jar
ENTRYPOINT ["java", "-XX:AOTCache=app.aot", "-jar", "application.jar"]
```
- 마지막 두 줄이 시작을 빠르게 하는 AOT 캐시다(Java 25부터 권함). 그 전 판은 CDS(`-XX:ArchiveClassesAtExit`, `-XX:SharedArchiveFile`)를 쓴다. 빌드하면서 앱을 한 번 띄우므로 그때 DB에 붙지 않게 해야 한다.
- 인터넷에 많은 `-Djarmode=layertools`는 3.3에서 폐기되고 **4.1에서 없어졌다**(4.1 릴리스 노트).
- Dockerfile 없이: `./gradlew bootBuildImage`, `./mvnw spring-boot:build-image`. 4.2부터 기본 빌더가 `paketobuildpacks/ubuntu-resolute-builder`이고 셸이 없는 이미지가 나온다. 이쪽은 힙을 "한도 - (다이렉트 10MB + 메타스페이스 + 코드 캐시 240MB + 스레드 250개 x 1MB)"로 셈한다(https://paketo.io/docs/reference/java-reference/). 코드 캐시와 스레드만 490MB라서 한도가 작으면 힙에 남는 것이 없다.

**실험 4: JVM이 한도를 읽는 법**(`eclipse-temurin:25-jre-alpine`, `:27-jre-alpine`, `java -XX:+PrintFlagsFinal -version`)

| `--memory` | `--cpus` | 힙의 최대 | JDK 25의 GC | JDK 27의 GC |
|---|---|---|---|---|
| 256m | 1 | 126MiB | Serial | G1 |
| 512m | 1 | 128MiB | Serial | G1 |
| 1g | 2 | 256MiB | Serial | G1 |
| 1791m | 2 | 448MiB | Serial | G1 |
| 1792m | 2 | 448MiB | **G1** | G1 |
| 2g | 1 | 512MiB | Serial | G1 |

- JDK 26까지는 CPU가 2개보다 적거나 메모리가 1792MB보다 적으면 Serial을 고른다. **JDK 27부터는 언제나 G1이다**(JEP 523, https://openjdk.org/jeps/523).
- `MaxRAMPercentage`의 기본값은 25, 아주 작은 메모리에서는 `MinRAMPercentage` 50이 쓰인다(256m의 126MiB). 이름과 달리 `MinRAMPercentage`는 힙의 최솟값이 아니다.
- `--cpus 1.5`는 2개, `0.5`는 1개로 본다. 확인: `java -XshowSettings:system -version`이 `Provider: cgroupv2`, `Memory Limit: 512.00M`을 찍는다.
- 이미지를 바꾸지 않고 올리기: `-e JAVA_TOOL_OPTIONS=-XX:MaxRAMPercentage=75`. 512m에서 힙이 384MiB가 된다. 힙 말고도 메타스페이스, 스레드, 코드 캐시가 메모리를 쓰므로 100에 가깝게 올리면 컨테이너가 죽을 수 있다.

### 3.7 새 07장: 컨테이너 네트워크 (옛 04의 1~3)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 26, 31 | bridge는 `docker0`에 붙는다 | 기본 네트워크만 그렇다. 직접 만든 것은 `br-…` 브리지가 따로 생긴다 |
| 27 | host는 최고 성능용 | 도커 데스크톱에서는 4.34부터, 설정에서 켜야 된다. host에서는 `-p`가 무시되고 경고가 나온다 |
| 44 | overlay는 CNI 오버레이의 "선조 격" | 근거를 찾지 못했다. 뺀다 |
| 54, 61 | `127.0.0.1`에 묶기를 "권장", iptables DNAT로 구현 | 권하는 까닭이 빠졌다(실험 3). iptables는 지금도 기본이고 nftables는 29.0부터 실험 기능이다. `docker-proxy`라는 프로세스도 함께 포트를 듣는다 |
| 84 | `docker run -d --name db … postgres:16` | **바로 꺼진다.** `POSTGRES_PASSWORD`가 없으면 `Error: Database is uninitialized and superuser password is not specified.`와 함께 `Exited (1)` |
| 88 | `docker exec api ping db` | 이미지에 ping이 없을 수 있다. `postgres:18`에는 없다 |
| 94 | 기본 bridge에서는 `--link` | 없어지는 중이다. 29.0부터 환경 변수를 넣어 주지 않고 29.6부터 경고가 나온다 |

**살릴 것**: 이름으로 부르면 주소가 바뀌어도 된다(91줄). `EXPOSE`는 문서일 뿐이다(61줄).

**실험 1: 이름 찾기**

| | 기본 브리지 | `docker network create`로 만든 것 |
|---|---|---|
| 주소로 ping | 된다 | 된다 |
| 이름으로 ping | `ping: bad address 'b'` | 된다 |
| `/etc/resolv.conf` | 호스트의 것 | `nameserver 127.0.0.11`, `options ndots:0` |
| 다른 네트워크의 컨테이너 | 막힌다(100% packet loss) | 막힌다 |

- 멈췄다가 순서를 바꿔 켜면 주소가 서로 바뀐다(172.20.0.2와 0.3). 이름은 그대로 통한다.
- `--network-alias farm-db`로 별명을 줄 수 있고, `docker network connect`로 도는 컨테이너를 다른 네트워크에 더 붙일 수 있다(eth1이 생긴다).
- `--network none`은 `lo`만 있다. `--network container:이름`은 다른 컨테이너의 주소를 함께 쓴다. 이것이 파드의 원리다(17장).

**실험 2: 포트 열기**
```text
$ docker ps --format 'table {{.Names}}\t{{.Ports}}'
web          0.0.0.0:8080->80/tcp, [::]:8080->80/tcp    ← -p 8080:80
web-local    127.0.0.1:8082->80/tcp                     ← -p 127.0.0.1:8082:80
web-noport   80/tcp                                     ← -p 없이 EXPOSE만. 밖에서는 못 들어온다
```
다른 컴퓨터 자리에서 부르면 8080은 열리고 8082는 `Connection refused`다. `-P`는 32768 같은 높은 번호를 골라 연다.

**실험 3: 방화벽을 우회한다**([29.10], 도커가 도는 호스트에 두 포트를 막는 규칙을 넣음)
```text
iptables -A INPUT -p tcp --dport 8080 -j DROP    # 컨테이너가 연 포트
iptables -A INPUT -p tcp --dport 8081 -j DROP    # 호스트에서 그냥 도는 프로그램
              8080(컨테이너)    8081(보통 프로그램)
규칙 전        열림              열림
규칙 뒤        그대로 열림       막힘
```
- 까닭: 패킷이 `nat` 표의 `DOCKER` 체인에서 컨테이너 주소로 바뀌어 `INPUT`이 아니라 `FORWARD`를 지난다. ufw는 `INPUT`에 규칙을 넣으므로 `ufw deny 8080`이 듣지 않는다(https://docs.docker.com/engine/network/packet-filtering-firewalls/).
- 고치기: `-p 127.0.0.1:8080:80`으로 묶고 앞에 역방향 프록시를 둔다. 꼭 열어야 하면 `DOCKER-USER` 체인에 막는 규칙을 넣는다(넣으니 막혔다). nftables에는 `DOCKER-USER`가 없다.
- 28.0 전에는 `127.0.0.1`에 묶어도 같은 스위치에 붙은 컴퓨터가 닿을 수 있었다.

**실험 4: 접속이 안 될 때**
- 앱이 컨테이너 안에서 `127.0.0.1`에만 귀를 대고 있으면 `-p`를 줘도 `Connection reset by peer`다. `0.0.0.0`에 묶어야 한다(200이 나온다).
- 컨테이너 안의 `localhost`는 그 컨테이너다. 노트북에서 도는 서버를 `localhost`로 부르면 `Connection refused`, `host.docker.internal`로 부르면 된다. 리눅스 서버의 도커 엔진에서는 `--add-host=host.docker.internal:host-gateway`를 줘야 한다.

### 3.8 새 08장: 데이터 남기기 (옛 04의 4)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 121 | `-v dbdata:/var/lib/postgresql/data postgres:16` | 비밀번호가 없어 꺼진다. 18부터는 경로도 다르다 |
| 127 | `docker run -v dbdata:/data:ro alpine` | 할 일이 없어 바로 끝난다. 명령을 붙인다 |
| 133 | 바인드 마운트는 개발에만 | 설정 파일을 읽기 전용으로 넣는 일은 운영에서도 쓴다. 공식 문서도 그 쓰임을 든다 |

**살릴 것**: "컨테이너는 일회용, 데이터는 볼륨에"(130줄).

**실험 1: PostgreSQL 18의 경로**
```text
$ docker run -d --name db -e POSTGRES_PASSWORD=study -v farm-db:/var/lib/postgresql/data postgres:18
$ docker logs db          ← Exited (1)
Error: in 18+, these Docker images are configured to store database data in a
       format which is compatible with "pg_ctlcluster" …
       The suggested container configuration for 18+ is to place a single mount
       at /var/lib/postgresql …
```
`-v farm-db:/var/lib/postgresql`로 하면 뜬다. 컨테이너를 지우고 같은 볼륨으로 다시 띄우면 로그에 `Skipping initialization`이 나오고 넣어 둔 행이 그대로 있다. 실제 자리는 `/var/lib/postgresql/18/docker`다. 17 이하는 거꾸로 `/data`까지 적어야 하고, 안 그러면 이름 없는 볼륨에 저장된다(https://hub.docker.com/_/postgres 의 PGDATA).

**볼륨과 바인드 마운트의 차이**(모두 실측)

| | 볼륨 `-v farm-db:/data` | 바인드 마운트 `-v ./site:/data` |
|---|---|---|
| 어디에 | `/var/lib/docker/volumes/이름/_data` | 적은 그 폴더 |
| 비어 있을 때 | 이미지에 있던 파일을 베껴 온다 | 이미지의 파일을 **가린다**(빈 폴더가 보인다) |
| 원본이 없을 때 | 새로 만든다 | `-v`는 root 소유의 빈 폴더를 만들고, `--mount`는 `bind source path does not exist` 오류를 낸다 |
| 호스트에서 고치면 | 직접 건드리지 말라고 한다 | 바로 보인다 |

- 경로를 잘못 적은 `-v`는 조용히 빈 폴더를 만든다. 그래서 문서는 `--mount`를 권한다. 29.3부터 `bind-create-src` 옵션이 생겼다.
- 쓰는 컨테이너가 있는 볼륨은 지워지지 않는다: `volume is in use`.

**실험 2: 권한**
- root로 도는 컨테이너가 바인드 마운트에 만든 파일은 호스트에서도 root 것이다. 10001로 도는 컨테이너는 root 소유 폴더에 `Permission denied`.
- 이미지에 없던 경로에 붙인 볼륨은 root 소유라 `USER 10001`이 못 쓴다. Dockerfile에서 `RUN mkdir /data && chown 10001:10001 /data`를 해 두면 새 볼륨이 그 주인을 물려받아 써진다.

**실험 3: 메모리 파일 시스템**: `--tmpfs /cache:size=16m`에 20MB를 쓰면 16MB에서 멈추고, 쓴 만큼 `memory.current`에 더해진다(한도에 든다). 컨테이너를 다시 켜면 비어 있다.

**실험 4: 백업과 되살리기**
```bash
docker run --rm -v farm-db:/data:ro alpine:3 tar czf - -C /data . > backup.tgz
docker run --rm -i -v farm-db2:/data alpine:3 tar xzf - -C /data < backup.tgz
```
된다. 다만 도는 DB의 파일을 그대로 묶으면 앞뒤가 안 맞을 수 있으니 DB는 `pg_dump`를 쓰거나 멈추고 묶는다.

**이름 없는 볼륨**: `-v /data`나 이미지의 `VOLUME` 때문에 생긴다. `docker rm`으로는 남고 `docker rm -v`나 `--rm`이면 함께 지워진다. `postgres`, `mysql`을 `-v` 없이 띄우고 지우기를 되풀이하면 쌓인다.

### 3.9 새 09장: 도커 컴포즈 (옛 04의 5)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 146 | `"8080:8080"` | 모든 주소에 열린다. `"127.0.0.1:8080:8080"` |
| 150~151 | `depends_on: - db` | 순서만 지키고 준비는 기다리지 않는다. 아래 실험 1 |
| 156, 160 | `postgres:16`, `/data` | 2.2의 다 |
| 158 | 비밀번호를 파일에 그대로 | `secrets`와 `POSTGRES_PASSWORD_FILE` |
| 152~153, 161~162, 167~168 | `networks: appnet` | 없어도 `프로젝트_default` 네트워크가 저절로 생긴다 |

**지금의 문법**
- 파일 이름은 `compose.yaml`이 먼저다. 명령은 `docker compose`다. 파이썬으로 만든 `docker-compose` v1은 끝났다. v5(2025-12)는 v2와 하는 일이 같고, 옛 파일 형식 2와 3에 헷갈리지 않으려고 번호를 건너뛰었다(https://docs.docker.com/compose/intro/history/).
- 맨 위의 `version:`은 쓰지 않는다. 쓰면 ``the attribute `version` is obsolete, it will be ignored`` 경고가 나온다.
- 조건은 `service_started`(짧게 쓴 것과 같음), `service_healthy`, `service_completed_successfully` 셋이다.
- `profiles: [debug]`를 단 서비스는 `docker compose --profile debug up`일 때만 뜬다. `${PW:?비어 있다}`는 값이 없으면 멈춘다. 우선순위는 `run -e`, 셸, `.env` 순이다(실측).
- `down`은 컨테이너와 네트워크만 지우고 볼륨은 남긴다. `down -v`는 볼륨도 지운다(실측).
- 새로 생긴 것(이름만 알면 된다): `pre_start`(먼저 돌고 끝나는 컨테이너), `jobs`(v5.8과 엔진 29.10부터, 실험 기능이고 꺼져 있다).

**실험 1: 준비를 기다리지 않으면**([29.10]). `up -d`가 끝나자마자 기록을 여덟 번 보냈다.
```text
t1 → Connection reset by peer        ← API도 아직
t2 → 오류                            ← 로그: 'the database system is starting up' (57P03)
t3 → [{"id": 1, "body": "t3"}]       ← 여기부터 된다. 앞의 두 건은 사라졌다
```
`db`에 `healthcheck`를 달고 `condition: service_healthy`를 주면 `up -d`가 `farm-db-1 Waiting`, `Healthy`를 거친 뒤 API를 띄운다. 처음 만들 때 1.8초가 걸렸고, API가 뜰 1초만 기다리면 첫 기록부터 들어간다.

**실험 2: `pg_isready`의 함정**. PostgreSQL 이미지는 처음 뜰 때 임시 서버로 초기화를 하고 다시 뜬다. 이 임시 서버는 소켓으로만 듣는다.
```text
초기화 중   pg_isready -U farm               → accepting connections   ← 준비 안 됐는데 됐다고 한다
           pg_isready -h 127.0.0.1 -U farm  → no response             ← 맞는 답
```
문서와 인터넷의 예는 거의 다 앞의 모양이다. 초기화 스크립트가 길면 틀린다. `-h 127.0.0.1`을 붙인다.

**돌려 본 파일**([29.10])
```yaml
name: farm
services:
  api:
    build: ./api
    ports: ["127.0.0.1:8080:8080"]
    environment:
      DB_HOST: db
    command: ["sh", "-c", "DB_PASSWORD=$$(cat /run/secrets/db_password) exec python app.py"]
    secrets: [db_password]
    depends_on:
      db: {condition: service_healthy}
  db:
    image: postgres:18
    environment:
      POSTGRES_USER: farm
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
    volumes: ["farm-db:/var/lib/postgresql"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -h 127.0.0.1 -U farm"]
      interval: 5s
      timeout: 3s
      retries: 5
      start_period: 30s
      start_interval: 1s
volumes:
  farm-db:
secrets:
  db_password:
    file: ./db_password.txt
```
- `$$`는 컴포즈가 `$`를 풀지 않게 하는 표시다. 새싹농장 API는 비밀번호를 환경 변수로만 읽어서 `command`에서 옮겨 담았다.
- 파일로 준 secret은 바인드 마운트다. 원본 파일의 권한이 600이면 `USER 10001`이 `Permission denied`로 못 읽는다. `uid`, `gid`, `mode`는 `environment`로 준 secret에만 듣는다.
- 환경 변수로 넣은 비밀번호는 `docker inspect`에 보이고, secret 파일로 넣은 것은 보이지 않는다.

**실험 3: watch**: `develop.watch`에 `action: sync+restart`, `path: ./api/app.py`, `target: /app/app.py`를 적고 `docker compose watch`를 켠 채 파일을 고치면 `Syncing service "api" after 1 changes were detected`, 이어서 다시 시작한다. 소스는 `sync`, `requirements.txt`는 `rebuild`가 맞다.

**컴포즈로 부족해지는 때**: 한 대 안에서만 돈다. 서버가 죽으면 옮겨 주지 않고, 새 판으로 바꿀 때 그 서비스가 잠깐 끊긴다. 11장으로 넘어가는 다리다.

### 3.10 새 10장: 도커 아래의 부품들 (옛 05, 옛 02의 1)

| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 05장 53~59 | runc로 직접 띄우기 | root로, 터미널에서 해야 된다. 터미널이 없으면 `open /dev/tty: no such device or address`. `docker create`가 만든 컨테이너는 지워야 한다 |
| 05장 69 | `kata-runtime`이 저수준 런타임 | 지금은 containerd가 `containerd-shim-kata-v2`를 부른다. `kata-runtime`은 점검용 명령이다 |
| 05장 89 | shim은 컨테이너마다 | 2.2의 마 |
| 05장 89 | containerd를 다시 켜도 컨테이너는 산다 | 맞다. 그러나 **dockerd를 끄면 기본으로 컨테이너도 멈춘다**. `live-restore: true`를 켜야 산다(https://docs.docker.com/engine/daemon/live-restore/) |
| 05장 99 | CRI 문서 주소 | https://kubernetes.io/docs/concepts/containers/cri/ 로 옮겨졌다 |
| 05장 107~121 | apiserver가 kubelet에 스펙을 "전달", CRI가 따로 있는 상자 | kubelet이 apiserver를 지켜보다 가져온다. CRI는 약속이지 프로그램이 아니다. containerd 안의 플러그인이 받는다 |

**살릴 것**: 1.24에서 dockershim이 빠졌고 이미지는 그대로라는 상자(93~95줄, 맞다). 이미지와 실행을 나눈 OCI(43줄). 위는 "무엇을 원하나", 아래는 "어떻게 만드나"(123줄). 격리에는 비용이 든다는 상자(169~171줄).

**실험 1: 한 컨테이너를 네 층에서 보기**. 가상 머신 안에서 돌렸다.
```text
docker ps                                       <ID>  chain
ctr -n moby task ls                             <ID>  454173  RUNNING      ← containerd. 도커의 것은 moby라는 칸에 있다
runc --root /run/docker/runtime-runc/moby list  <ID>  454173  running  /run/containerd/io.containerd.runtime.v2.task/moby/<ID>
ps  454147     1  /usr/bin/containerd-shim-runc-v2 -namespace moby -id <ID> …
    454173 454147  sleep 120                    ← 부모는 shim이다. runc는 만들고 사라졌다
```
- 쿠버네티스 노드의 containerd는 칸 이름이 `k8s.io`다. 그래서 같은 서버라도 `docker ps`에 파드가 안 보인다. 노드에서는 `crictl ps`를 쓴다.
- 지나는 길이 오류 문장에 그대로 나온다: `failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: … exec: "nosuchcmd": executable file not found in $PATH`.
- 우분투 패키지로 깔면 `containerd`와 `dockerd`가 따로 도는 두 서비스다. 29.8부터는 containerd가 깔려 있지 않으면 dockerd 안에 품은 것을 쓴다. `docker:29-dind`에는 `containerd` 프로세스가 없었다.

**실험 2: runc만으로 띄우기**([29.10]). `docker export`로 푼 `rootfs`와 `runc spec`이 만든 `config.json`만으로 뜬다. 안에는 `lo`만 있고 루트는 읽기 전용이다. 네트워크와 이미지는 runc의 일이 아니라는 것이 보인다. `config.json`의 `namespaces`에는 pid, network, ipc, uts, mount, cgroup이 적혀 있다.

**OCI 규격 셋**: runtime-spec(푼 폴더와 `config.json`으로 실행하는 법. 상태는 creating, created, running, stopped), image-spec(인덱스, 매니페스트, 설정, 층), distribution-spec(레지스트리의 HTTP API).

**쿠버네티스가 도커를 뗀 일**
- 처음에는 도커만 쓸 수 있었다. 다른 런타임도 끼우려고 CRI를 만들었는데 도커 엔진은 CRI를 모른다. 그래서 dockershim이라는 임시 다리를 kubelet 안에 두었다.
- 1.20(2020-12-08)에서 폐기를 알렸고 1.24(2022-05-03)에서 지웠다. 까닭은 유지하는 짐과 새 기능과의 충돌이다(https://kubernetes.io/blog/2022/02/17/dockershim-faq/).
- 도커 엔진을 꼭 쓰려면 `cri-dockerd`(0.4.11, 2026-11)를 따로 깐다. 1.26부터 kubelet은 CRI `v1`만 받는다.
- 실습 노드: `crictl version`이 `RuntimeName: containerd`, `RuntimeVersion: v2.3.4`, `RuntimeApiVersion: v1`. `docker`는 없다. kubelet 설정은 `containerRuntimeEndpoint: unix:///run/containerd/containerd.sock`.
- 파드마다 shim 하나: 컨테이너 둘인 파드의 shim 아래에 `/pause`, `python app.py`, `sleep 600`이 함께 있었다. 노드의 파드 여섯에 shim도 여섯이었다.

**containerd 2.x**(https://github.com/containerd/containerd/blob/main/docs/containerd-2.0.md, RELEASES.md)
- 2.0(2024-11): 설정 파일 `version = 3`(플러그인 이름이 `io.containerd.cri.v1.runtime`, `…images`로 나뉨. 옛 파일은 저절로 바꿔 읽는다), CRI `v1alpha2`와 옛 shim(`runc.v1`) 제거, 도커 스키마 1 이미지 막음, NRI와 CDI가 기본으로 켜짐, 파드의 사용자 네임스페이스.
- 2.3(2026-04-30)이 첫 정기 LTS다. 2028-04-30까지다. 이때부터 넉 달마다 나와 쿠버네티스와 박자를 맞춘다. 2.4는 2027-05-16까지, 2.5는 2027-01-06 예정.
- 쿠버네티스 1.37에는 2.3.0 이상이나 2.4.0 이상을 권한다. `registry.mirrors`와 `configs` 설정은 2.7에서 없어질 예정이라 `config_path`(hosts.toml)를 쓴다.

**더 단단히 가두는 런타임**
- gVisor: 앱의 시스템 콜을 사용자 공간의 커널(Sentry)이 대신 받는다. 기본 방식은 systrap이고(2023년 중반부터) ptrace는 지원을 멈췄다. KVM 방식은 맨 서버에서만 권한다. containerd 2.0 이상, 리눅스 5.9 이상. 2026-07부터 실행 파일 하나가 아니라 묶음으로 깐다.
- 실험([29.10]): 같은 알파인을 `--runtime=runsc`로 띄우면 `uname -r`이 `6.8.0-100-generic` 대신 **`4.19.0-gvisor`**다. `--cap-add SYSLOG`를 주고 `dmesg`를 보면 `Starting gVisor...`로 시작한다.
- Kata: 파드를 가벼운 가상 머신에 넣는다. 4.0부터 Rust로 쓴 런타임이 기본이다. 쿠버네티스에는 `kata-deploy`로 깐다. 하드웨어 가상화가 있어야 해서 가상 머신 노드에서는 중첩 가상화가 필요하다.
- RuntimeClass(151~167줄)는 문법이 맞지만 노드에 런타임이 깔려 있어야 한다. 없으면 파드가 `ContainerCreating`에 머물고 `FailedCreatePodSandBox … no runtime for "runsc" is configured`가 되풀이된다. 없는 RuntimeClass를 적으면 만들 때 거절된다: `pod rejected: RuntimeClass "no-such-class" not found`.

## 4. 흔히 잘못 알려진 것

| 널리 퍼진 말 | 바른 설명 | 근거 |
|---|---|---|
| 컨테이너는 가벼운 가상 머신이다 | 커널을 함께 쓰는 프로세스다. `docker top`으로 호스트에서 보인다 | 3.1, 3.3 |
| 컨테이너의 root는 가짜 root다 | 번호가 같은 진짜 0번이다. 권한 일부와 시스템 콜이 막혀 있을 뿐이다 | 3.3 |
| 컨테이너 안의 `free`, `nproc`이 한도를 보여 준다 | 호스트를 보여 준다. 한도는 `/sys/fs/cgroup`에 있다 | 3.3 |
| `OOMKilled`면 종료 코드가 137이다 | 자식만 죽으면 0일 수 있다 | 3.3 |
| Dockerfile의 줄마다 층이 생긴다 | 파일을 바꾸는 명령만 만든다 | 3.4 |
| `RUN rm`으로 이미지를 줄인다 | 앞 층에 남는다. 같은 `RUN`에서 지우거나 단계를 나눈다 | 3.6 |
| `ARG`는 안전하다 | history에 남는다 | 3.6 |
| 셸 모양 `CMD`면 늘 sh가 1번이다 | 셸마다 다르다. 알파인에서는 앱이 1번이 됐다 | 3.5 |
| `EXPOSE`가 포트를 연다 | 적어 두는 것이다 | 3.7 |
| 방화벽에서 막았으니 `-p`로 열어도 안전하다 | 도커의 규칙이 먼저 지나간다 | 3.7 |
| `depends_on`이면 DB가 준비된 뒤 뜬다 | 띄운 순서만 지킨다 | 3.9 |
| 다시 빌드하면 `<none>`이 쌓인다 | containerd 저장소에서는 옛 이미지가 지워진다 | 3.4 |
| 작은 컨테이너의 JVM은 SerialGC를 쓴다 | JDK 26까지다. 27부터는 늘 G1이다 | 3.6 |
| 쿠버네티스가 도커를 버려서 도커 이미지를 못 쓴다 | 이미지는 OCI 규격이라 그대로 쓴다 | 3.10 |

## 5. 미확인과 불일치

- **불일치, Docker Hub 받기 제한**: 문서는 6시간에 100번(예시도 `100;w=21600`)인데, 2026-12-24에 두 차례 본 실제 응답 머리말은 `ratelimit-limit: 100;w=3600`, 곧 한 시간에 100번이다. 글에는 문서의 값을 쓰고 "바뀔 수 있으니 머리말로 확인한다"를 붙이기를 권한다.
- **불일치, nftables와 스웜**: nftables 문서는 스웜에서 켤 수 없다고 하고, 29.10.0 릴리스 노트는 스웜에 들어갈 수 있게 됐다고 한다(실험 기능).
- **불일치, RuntimeClass**: 쿠버네티스 문서는 런타임이 없거나 RuntimeClass가 없으면 파드가 `Failed`가 된다고 하지만, 1.37.0에서는 앞의 경우 `Pending`에 머물고 뒤의 경우 만들기가 거절됐다.
- **불일치, compose watch**: 문서는 컨테이너의 사용자가 대상 경로에 쓸 수 있어야 한다고 하지만, v5.8.1에서는 root 소유 파일을 10001 이미지에 `sync+restart`해도 됐다(파일의 주인이 10001로 바뀐다). 또 문서는 다시 빌드하면 옛 이미지가 dangling이 된다고 하는데 2.2의 사와 다르다.
- **불일치, Spring Boot 문서 안에서**: AOT 캐시를 한 곳은 Java 24부터, 다른 곳들은 25부터 쓰라고 한다. 25로 적는다.
- **미확인**: Spring Boot 이미지는 빌드해 보지 않았다(문서만 봤다). Kata는 띄워 보지 않았다. overlay2 저장소에서의 `<none>` 동작은 moby/moby#46904의 설명만 봤다. gVisor의 느려지는 정도는 가상 머신이 붐벼 재지 못했다.

## 6. 목차에 대한 의견

1. **03장의 "네임스페이스 여섯 가지"를 고친다.** 리눅스에는 여덟이고, 도커가 기본으로 나누는 것은 user를 뺀 일곱(29.5 전에는 time도 빼고 여섯)이다. "네임스페이스 여덟 가지: 나누는 것과 나누지 않는 것"을 권한다.
2. **06장이 너무 크다.** 여러 단계 빌드, 바탕 이미지, root, 비밀값에 Spring Boot와 JVM까지 들어 있다. "Spring Boot 앱을 이미지로(JVM과 메모리 한도)"를 따로 한 장으로 떼거나, 06장은 Dockerfile과 힙의 25% 규칙까지만 쓰고 GC 표와 숫자 정하기는 25장에 맡긴다.
3. **07장에 절을 둘 더한다.** "열린 포트와 방화벽"(실무 사고가 잦다)과 "컨테이너에서 내 노트북 부르기"(처음 배우는 사람이 꼭 막힌다).
4. **1번 프로세스와 신호의 자리를 정한다.** 05장의 CMD와 ENTRYPOINT 절에서 실험 3으로 다루고, 02장은 "10초 기다린다"까지만, 18장은 05장을 가리키는 것이 좋다.
5. **레지스트리가 02, 04, 05장에 겹친다.** 02장은 받기와 이름 규칙과 받기 제한, 04장은 태그와 다이제스트와 인덱스, 05장은 올리기로 나눈다.
6. 순서가 뒤집힌 곳은 없다. 03장(커널 기능)이 04장(이미지)보다 앞인 것도 괜찮다. 다만 03장의 실험은 모두 `docker run`으로 하게 하고, 리눅스에서 root로만 되는 `unshare`는 접어 둔다.
7. **정해야 할 것**: (가) DB 이미지를 `postgres:18`로 통일하고 경로를 `/var/lib/postgresql`로 맞출지, (나) JVM 예의 바탕을 25(LTS)로 하고 27의 바뀐 점을 덧붙일지, (다) 출력은 실습 판(29.2.1)으로 싣고 29.5와 29.8의 차이를 글로 밝힐지.
