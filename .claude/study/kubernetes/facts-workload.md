# 사실 파일: 3부 앱 돌리기(17~24장), 4부 자원과 자리(25~30장)
조사한 날은 2026-12-24다. 실습 클러스터는 Kubernetes 1.37.0(kind, 노드 셋, containerd 2.3.4, runc 1.4.3, cgroup v2, metrics-server 0.9.2)이다.

- [실습]은 이 클러스터에서 돌려 얻은 것이다. 시각은 UTC다. 여럿이 함께 쓰는 가상 머신이라 초 단위 값은 조금씩 달라진다.
- `D/`는 `https://kubernetes.io/docs/`(지금은 1.38판이 보인다. 1.37판은 `https://v1-37.docs.kubernetes.io/docs/`), `S/`는 `https://github.com/kubernetes/kubernetes/blob/v1.37.0/`이다. 릴리스 글은 `https://kubernetes.io/blog/2026/08/26/kubernetes-v1-37-release/`와 `https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/`다.
- "옛 15:31"은 옛 15장의 31행이다. 기능의 단계(알파, 베타, 정식)는 `S/pkg/features/kube_features.go`와 같은 파일의 v1.38.0을 견준 것이다.
- 실험에 쓴 매니페스트와 스크립트는 실습 폴더의 `work/r-c/`에 있다(임시 폴더라 사라질 수 있다). 파일 이름을 각 실험 옆에 적었다.
- 옛 글의 매니페스트 35개를 서버 쪽 검증(`--dry-run=server`)에 넣었다. CRD가 필요한 둘(VPA, KEDA)과 우선순위 클래스를 먼저 만들어야 하는 파드 하나(21:24)를 빼고 문법은 모두 통과했다. 문법은 맞아도 돌지 않는 것은 각 장의 표에 적었다.

## 새 장마다 볼 곳
| 새 장 | 절 | 꼭 실을 만한 실험 |
|---:|---|---|
| 17 | 2.1 | 한 파드의 두 컨테이너가 같은 주소를 쓴다. `/crash` 뒤에 남는 것과 사라지는 것 |
| 18 | 2.2 | 롤링 업데이트 중 요청 실패 114건, 30건, 0건. CrashLoopBackOff의 간격 |
| 19 | 2.3 | 프로브 넷을 느린 앱에 걸기. DB까지 보는 liveness가 장애를 키우는 97초 |
| 20 | 2.4 | 레플리카셋 둘의 숫자가 엇갈려 바뀌는 모습. 멈춘 배포가 종료 코드 1을 낸다 |
| 21 | 2.5 | 볼륨은 10~82초 뒤에 바뀌고 환경 변수와 subPath는 안 바뀐다 |
| 22 | 2.6 | 노드에 라벨을 붙이면 파드가 생기고 떼면 사라진다 |
| 23 | 2.7 | 파드를 지워도 이름과 디스크가 그대로다. 고장 난 판은 되돌려도 안 돌아온다 |
| 24 | 2.8 | 재시도 간격. 놓친 일정 180번 가운데 하나만 돈다 |
| 25 | 2.9 | CPU 한도에 걸린 일이 1초에서 5초로. OOMKilled와 137. 다시 띄우지 않고 한도 바꾸기 |
| 26 | 2.10 | 노드의 CPU를 5퍼센트만 쓰는데도 자리가 없다. 안티어피니티가 롤아웃을 멈춘다. 막았던 노드를 풀어도 파드는 옮겨 가지 않는다 |
| 27 | 2.11 | 고르게 펴기 규칙이 컨트롤 플레인까지 세어 파드가 멈춘다 |
| 28 | 2.12 | 밀어내기 7초의 기록. PDB는 `kubectl delete pod`를 막지 못한다 |
| 29 | 2.13 | 부하를 건 지 26초 만에 1개에서 3개로, 부하가 끝나고 5분 28초 뒤에 다시 1개로 |
| 30 | 2.14 | 돌려 보지 않았다(CRD와 클라우드가 필요하다) |

공유 결정(guide.md)의 근거: 결정 2(메모리는 요청과 한도를 같게, CPU는 요청만)는 2.9, 결정 3(readiness는 늘, liveness는 가려서)은 2.3, 결정 12(복제본 둘과 PDB)는 2.12, 결정 14(preStop의 sleep)는 2.2.

## 1. 여러 장에 걸친 문제
### 1.1 서로 다르게 답하면 안 되는 것
| 문제 | 답 | 걸리는 장 |
|---|---|---|
| 준비 안 된 파드는 엔드포인트슬라이스에서 지워지나 | 지워지지 않고 `ready: false`로 남는다. kube-proxy가 쓰지 않을 뿐이다. 문서는 "removes"라고 적지만 [실습]에서는 `{"pr-live":true,"pr-ready":false}`로 둘 다 남아 있었다(옛 15:126도 이렇게 고친다) | 18, 19, 20, 32 |
| 끝나는 파드는 | 곧바로 `ready=false serving=true terminating=true`가 되고, 끝난 뒤에 빠진다 | 18, 32, 34 |
| 자리를 셈하는 기준 | 스케줄러, Cluster Autoscaler, Karpenter는 실제 사용량이 아니라 요청의 합을 본다. HPA의 사용률(%)은 사용량을 요청으로 나눈 값이다(한도가 아니다) | 25, 26, 29, 30 |
| 메모리가 모자랄 때 쫓겨나는 순서 | QoS가 아니라 (1) 요청을 넘겨 쓰는가 (2) 우선순위 (3) 요청을 얼마나 넘겼는가. QoS 문서는 "BestEffort, Burstable, Guaranteed 순"이라고 적어 서로 다르다(4절) | 25, 28 |
| 다시 시도하는 간격 | 컨테이너는 kubelet이 10초에서 300초까지, 잡의 파드는 잡 컨트롤러가 10초에서 10분까지 | 18, 24 |
| PDB가 막아 주는 것 | 축출 API를 거치는 것뿐이다(`kubectl drain`, 노드 자동 확장, descheduler). 파드나 디플로이먼트를 지우는 것과 롤링 업데이트는 막지 않는다 | 20, 28, 49 |

### 1.2 백분율을 반올림하는 방향
| 칸 | 방향 | 근거 |
|---|---|---|
| 디플로이먼트 `maxSurge` | 올림 | `S/pkg/controller/deployment/util/deployment_util.go`(ResolveFenceposts) |
| 디플로이먼트 `maxUnavailable` | 내림. 둘 다 0이 되면 `maxUnavailable`을 1로 본다 | 같은 곳 |
| 스테이트풀셋 `maxUnavailable` | 내림, 적어도 1 | `S/pkg/controller/statefulset/stateful_set_utils.go` 699행. 문서는 올림이라고 적었다(4절) |
| PDB `minAvailable`, `maxUnavailable` | 둘 다 올림 | `D/tasks/run-application/configure-pdb/` |
| HPA의 복제본 수 | 올림 | `D/concepts/workloads/autoscaling/horizontal-pod-autoscale/` |

### 1.3 실습 클러스터(kind)라서 그런 것
- 할당 가능량이 전체와 같다(`cpu 4`, `memory 3999788Ki`). kubelet 설정에 예약이 없고 축출 기준이 0이다. 노드 압박 축출은 여기서 재현되지 않는다. 실제 노드에서는 다르다(2.9, 2.12).
- 노드에 `topology.kubernetes.io/zone` 라벨이 없다. 존을 기준으로 `DoNotSchedule`을 걸면 파드가 모두 Pending이다.
- 컨트롤 플레인에 `node-role.kubernetes.io/control-plane:NoSchedule`이 붙어 있어 보통 파드는 워커 둘에만 간다.
- `farm-api`는 IPv4로만 듣는다. 컨테이너 안에서 `wget http://localhost:8080`은 `::1`로 가서 거절된다. `127.0.0.1`로 적는다. busybox 컨테이너에서는 `localhost`도 됐다. `START_DELAY` 동안에도 포트를 열어 둔다(응답만 늦다). `/readyz`는 SIGTERM을 받으면 503이 된다. 하던 요청을 끝낸 뒤 종료 코드 0으로 끝난다.
- 메모리 초과가 `OOMKilled`가 아니라 `Error`(137)로 찍히면 가상 머신의 `fs.inotify.max_user_instances`가 다 찬 것이다. 512로 올린 뒤로는 바르게 나온다. 쿠버네티스의 동작이 아니니 본문에 쓰지 않는다.

## 2. 장별
### 2.1 17장 파드 (옛 15의 1, 2절)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 15:92~105 | 그림에서 바깥 트래픽이 pause를 지나간다 | pause는 리눅스 네임스페이스를 붙잡고만 있다. 앱이 같은 네트워크 네임스페이스에서 직접 포트를 연다 | [실습] 아래 |
| 15:26~29 | 나눠 쓰는 것에 호스트 이름이 빠졌다 | net, ipc, uts를 나눠 쓴다. pid, mnt, cgroup은 따로다 | [실습] 아래 |
| 15:283 | `image: fluent-bit:3.0` | 그런 공식 이미지가 없다. `fluent/fluent-bit`다. `myapp:1.0`도 자리만 채운 이름이라 `ImagePullBackOff`가 난다 | `https://hub.docker.com/r/fluent/fluent-bit` |

- **빠진 것**: 같은 파드의 두 컨테이너가 같은 포트를 열면 하나가 죽는다. 떠 있는 파드에서 그냥 고칠 수 있는 칸은 `image`와 `activeDeadlineSeconds`, 톨러레이션 추가뿐이다(`S/pkg/apis/core/validation/validation.go` 5849행. CPU와 메모리는 2.9의 resize로). 파드는 다른 노드로 옮겨지지 않는다. 새 파드가 대신 만들어질 뿐이다(`D/concepts/workloads/pods/pod-lifecycle/`).
- **살릴 것**: 앱이 emptyDir에 쓴 로그를 옆 컨테이너가 읽는 예(15:66~89), `-c`로 컨테이너 고르기.

[실습] 한 파드의 두 컨테이너(`two.yaml`). 앞의 값은 api, 뒤는 helper다.
```text
net    net:[4026534085]    net:[4026534085]     같다
ipc    ipc:[4026534213]    ipc:[4026534213]     같다
uts    uts:[4026534212]    uts:[4026534212]     같다(hostname도 둘 다 two)
pid    pid:[4026534219]    pid:[4026534225]     다르다(helper의 ps에는 자기 것만 보인다)
mnt    mnt:[4026534218]    mnt:[4026534224]     다르다
```

- helper에서 `wget -qO- http://localhost:8080/`을 부르면 api가 답한다.
- 노드에서 보면 셋이 같은 네트워크 네임스페이스에 있다: `sleep`, `python`, 샌드박스 프로세스 `/pause`가 모두 `net:[4026533002]`(다시 띄운 파드의 값). `crictl ps -p {파드 ID}`에는 앱 컨테이너 둘만 나오고 pause는 `crictl pods`에 파드로 나온다.
- 두 컨테이너가 모두 8080을 열면 둘째가 `OSError: [Errno 98] Address in use`로 죽고 파드는 `1/2 Error`가 된다(phase는 Running).

[실습] `/crash` 앞뒤(`keep.yaml`)
```text
[죽기 전] IP=10.244.1.32 UID=1ef1217a… 재시작=0   /tmp/a: 적어둠   /shared/a: 적어둠
[뒤]      IP=10.244.1.32 UID=1ef1217a… 재시작=1   /tmp/a: 없음     /shared/a: 적어둠
```

컨테이너만 새로 떴다. 주소, UID, emptyDir(`/shared`)은 남고 컨테이너의 파일은 사라졌다. 이 파드를 `kubectl delete pod keep`으로 지우면 `NotFound`이고 아무도 다시 만들지 않는다.

### 2.2 18장 파드의 한살이 (옛 15의 3, 4, 6, 7절)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 15:135 | 스케줄이나 이미지 받기에 실패하면 Failed가 된다 | Pending에 머문다. 끝없이 다시 시도한다 | [실습] 아래 표 |
| 15:124 | `Unknown`을 살아 있는 단계로 설명 | API 타입에 "2015년부터 쓰지 않는다"고 폐기 표시가 있다. 노드가 끊기면 보통 파드가 `Terminating`으로 남는다 | `S/staging/src/k8s.io/api/core/v1/types.go` 3733행 |
| 15:243 | `restartPolicy`는 파드 단위이고 모든 컨테이너에 적용된다 | 사이드카는 늘 다시 뜬다. 컨테이너마다 `restartPolicy`와 `restartPolicyRules`(종료 코드별)를 둘 수 있다. 1.35부터 베타이고 켜져 있다. 42면 다시 시작하라고 적은 컨테이너가 42로 두 번 끝날 때는 다시 떴고, 7로 끝나자 `Failed`가 됐다 | `D/concepts/workloads/pods/pod-lifecycle/#container-restart-rules`, [실습] |
| 15:253 | SIGTERM, 유예 시간, SIGKILL만 적고 preStop을 따로 붙였다 | preStop이 끝나야 SIGTERM이 간다. 유예 시간은 preStop을 포함한 전체다. 같은 순간에 엔드포인트도 바뀐다 | `D/concepts/workloads/pods/pod-termination/` |
| 15:264 | `sleep 5 && nginx -s quit`를 exec로 | `preStop.sleep`이 있다(1.34 정식). 이미지에 `sleep` 명령이 없어도 된다 | 기능 스위치 PodLifecycleSleepAction |
| 15:273 | 네이티브 사이드카의 판이 없다 | 1.28 알파, 1.29 베타, 1.33 정식 | 기능 스위치 SidecarContainers |

- **빠진 것**: `kubectl get`의 STATUS는 phase가 아니다. `CrashLoopBackOff`는 컨테이너의 상태도 아니고 `Waiting`의 까닭이다(옛 15:140). 셸이 1번 프로세스면 SIGTERM이 앱에 가지 않는다. 첫 다시 시작은 기다리지 않는다. 10분 동안 탈 없이 돌면 간격이 처음으로 돌아간다. 137은 128+9(SIGKILL), 143은 128+15(SIGTERM). 출처는 `D/concepts/workloads/pods/` 아래의 `pod-lifecycle/`, `pod-termination/`, `sidecar-containers/`.
- **살릴 것**: DB가 뜰 때까지 기다리는 초기화 컨테이너(15:160~181), "잡의 곁 컨테이너 때문에 잡이 끝나지 않던 문제"(15:271).

[실습] STATUS와 phase (`states.yaml`)

| 일부러 낸 고장 | STATUS | phase | 볼 곳(이벤트) |
|---|---|---|---|
| 없는 이미지 | `ErrImagePull`, `ImagePullBackOff` | Pending | `Failed to pull image …` |
| 없는 컨피그맵을 환경 변수로 | `CreateContainerConfigError` | Pending | `configmap "nope" not found` |
| 없는 컨피그맵을 볼륨으로 | `ContainerCreating` | Pending | `FailedMount: MountVolume.SetUp failed …` |
| 없는 명령 | `RunContainerError` | Running | `exec: "farmctl": executable file not found in $PATH` |
| CPU 64개 요청 | `Pending` | Pending | `FailedScheduling: 0/3 nodes are available …` |
| 초기화 컨테이너 실패(Always) | `Init:Error`, `Init:CrashLoopBackOff` | Pending | `BackOff` |
| 초기화 컨테이너 실패(Never) | `Init:Error` | Failed | |
| 종료 코드 0, 3(Never) | `Completed`, `Error` | Succeeded, Failed | |
| 계속 죽는 앱 | `Error`와 `CrashLoopBackOff`를 오간다 | Running | `Back-off restarting failed container` |

[실습] 계속 죽는 컨테이너의 간격(`crash.yaml`, 1초 뒤 `exit 1`)
```text
01:35:16 죽음 → 바로 다시 시작
01:35:17 죽음 → back-off 10s   → 01:35:32
01:35:33 죽음 → back-off 20s   → 01:35:57
01:35:58 죽음 → back-off 40s   → 01:36:39
01:36:42 죽음 → back-off 1m20s → 01:38:03쯤
01:38:04 죽음 → back-off 2m40s → 01:40:51
01:40:52 죽음 → back-off 5m0s   (여기서부터 5분마다. RESTARTS 6)
```

- 1.37과 1.38에서 기본값은 바뀌지 않았다(10초에서 두 배씩, 300초까지). 노드마다 최댓값을 줄이는 kubelet 설정 `crashLoopBackOff.maxContainerRestartPeriod`(1초~300초)가 1.35부터 베타다. 기본을 1초와 60초로 줄이는 `ReduceDefaultCrashLoopBackOffDecay`는 1.38에서도 알파이고 꺼져 있다.

[실습] 초기화 컨테이너와 사이드카의 순서(`side.yaml`. 사이드카 a에는 3초 걸리는 startupProbe가 있다)
```text
01:43:11 init-1 시작      01:43:13 init-1 끝
01:43:14 side-a 시작      01:43:17 side-b 시작(a의 startupProbe가 통과한 뒤)   01:43:17 main 시작
01:43:20 main TERM        01:43:23 main 끝
01:43:24 side-b TERM      01:43:24 side-a TERM                  (적은 순서의 반대)
```

- 뜨는 동안 STATUS는 `Init:0/3`, `Init:1/3`, `Init:2/3`, `Running`으로 바뀌고 phase는 Pending이다.
- 같은 도우미를 보통 컨테이너로 넣은 잡은 `0/1`에서 끝나지 않고(파드는 `1/2 NotReady`), 사이드카로 넣은 잡은 9초 만에 `Complete`가 됐다(`sidejob.yaml`). 사이드카의 종료 코드가 137이어도 파드는 Succeeded다.

[실습] 파드 하나를 지울 때(`term.sh`). 왼쪽은 `preStop.sleep` 5초, 오른쪽은 없음
```text
01:40:55 ready=false serving=true terminating=true    01:41:27 ready=false serving=true terminating=true
01:41:00 앱이 SIGTERM을 받음                          01:41:27 앱이 SIGTERM을 받음(같은 초)
01:41:00 앱이 끝남, exit 0, phase Succeeded           01:41:27 앱이 끝남
지우는 데 6.5초                                       지우는 데 0.8초
```

- `metadata.deletionTimestamp`는 지운 시각이 아니라 마감 시각이다(01:40:55에 지웠더니 01:41:25).
- `preStop.sleep`은 유예 시간보다 짧아야 한다. 40초를 넣으면 `must be non-negative and less than terminationGracePeriodSeconds (30)`으로 거절된다.
- preStop이 유예 시간을 넘기면 kubelet이 2초를 한 번 더 준다. liveness 실패로 죽일 때도 preStop이 돈다.

[실습] 롤링 업데이트를 하면서 1초에 50번씩 새 연결로 요청(복제본 3, 뜨는 데 3초 걸리는 앱, `roll.sh`)

| 설정 | 보낸 요청 | 실패 | 실패의 모습 |
|---|---:|---:|---|
| 프로브 없음, preStop 없음 | 900 | 114 | TimeoutError 94, ConnectionRefused 16, ConnectionReset 4 |
| readiness만 (두 번) | 1100, 1100 | 30, 30 | 옛 파드가 끝나는 순간에 몰린다 |
| readiness와 `preStop.sleep` 5초 (두 번) | 1000, 1000 | 0, 0 | |

첫째 줄은 준비 안 된 새 파드로 가서, 둘째 줄은 이미 닫힌 옛 파드로 가서 실패한다. 노드의 규칙이 바뀌기까지 짧은 틈이 있기 때문이다(34장).

[실습] 신호를 못 받는 앱(`pid1.yaml`, `slow.yaml`)

| 띄우는 법 | 1번 프로세스 | 지우는 데 | 끝난 모습 |
|---|---|---:|---|
| `sh -c "exec python app.py"` | python | 0.9초 | exit 0, Succeeded |
| `sh -c "python app.py; echo done"` | sh | 30.3초 | exit 137, Failed |
| `/slow?s=8` 처리 중에 지움, 유예 30초 | python | | 200으로 끝까지 답함(8.0초) |
| 같은 요청, 유예 3초 | python | | `Empty reply from server` |

- `sh -c "python app.py"`처럼 명령이 하나뿐이면 이 이미지의 셸(busybox)은 스스로 exec 해서 python이 1번이 된다. "셸을 끼우면 늘 신호가 안 간다"고 쓰지 않는다.
- 1.38부터 `lifecycle.stopSignal`이 베타이고 켜져 있다(`spec.os.name`을 함께 적어야 한다). 1.37에서는 알파다.

### 2.3 19장 프로브 (옛 15의 5절)
틀린 것은 거의 없다. 옛 15:197의 네 방식과 옛 15:239의 "바쁜 앱을 liveness가 죽인다"는 살린다.

- **빠진 것**: 기본값 표, 포트가 열렸는지만 보는 tcpSocket의 함정, readiness가 없으면 컨테이너가 뜨자마자 준비된 것으로 친다는 점, liveness와 readiness는 서로 기다려 주지 않는다는 점, DB까지 보는 liveness.

| 칸 | 기본값 | 덧붙일 것 |
|---|---:|---|
| `initialDelaySeconds` | 0 | startup이 있으면 그것이 성공한 뒤부터 센다 |
| `periodSeconds` | 10 | 준비되기 전의 readiness는 이보다 자주 볼 수 있다 |
| `timeoutSeconds` | 1 | 느린 앱에서 가장 먼저 걸린다 |
| `failureThreshold` | 3 | 연속 실패 횟수 |
| `successThreshold` | 1 | liveness와 startup은 1만 된다 |
| `terminationGracePeriodSeconds` | 파드의 값 | 프로브에 따로 둘 수 있다. readiness에는 못 둔다 |

근거는 `D/concepts/workloads/pods/probes/`와 [실습](적지 않은 칸을 API 서버가 채운 값). 그대로 두면 고장을 알아채는 데 20~30초, 죽이는 데 최대 30초가 더 걸린다.

- httpGet은 200~399면 성공이다. 다른 호스트로 돌려보내면 성공으로 치고 `ProbeWarning`을 남긴다. 본문은 10KiB까지만 읽는다.
- 아래 셋도 같은 문서다. grpc 프로브는 1.27에 정식이 됐다. 포트 이름을 쓸 수 없고 gRPC 상태 확인 규약을 앱이 지켜야 한다. TLS(`mode: TLS`)와 HTTP/2 평문(`protocol: HTTP2`)은 1.37 알파, 1.38부터 베타이고 켜져 있다.
- exec 프로브는 볼 때마다 프로세스를 새로 띄운다. 파드가 많으면 노드의 CPU를 먹는다.
- [실습] 노드에 이미 있는 etcd 이미지에 `grpc: {port: 2379}`를 걸면 통과하고, gRPC가 아닌 farm-api에 걸면 `Liveness probe failed: timeout: failed to connect service "10.244.1.18:8080" within 1s`로 다시 시작한다.

[실습] 뜨는 데 25초 걸리는 앱(`START_DELAY=25`, `periodSeconds: 5`, `probe.yaml`)

| 걸어 둔 것 | 6초 뒤 | 34초 뒤 | 뜻 |
|---|---|---|---|
| liveness만 | `1/1` | `1/1`, RESTARTS 2 | 준비 안 됐는데 1/1이고, 15초마다 죽어 영영 못 뜬다 |
| startup(12번)과 liveness | `0/1` | `1/1`, RESTARTS 0 | |
| readiness를 tcpSocket으로 | `1/1` | `1/1` | 포트만 열리고 답은 못 하는데 준비됐다고 본다 |
| readiness를 httpGet `/readyz`로 | `0/1` | `1/1` | |

이벤트: `Liveness probe failed: … context deadline exceeded`, `Container api failed liveness probe, will be restarted`.

[실습] 같은 고장(`/tmp/down` 만들기)을 두 파드에 냈을 때. readiness를 건 쪽은 4초 뒤 `0/1`이 되고 엔드포인트에서 `ready=false`, RESTARTS 0. liveness를 건 쪽은 RESTARTS 1이고 컨테이너가 새로 뜨며 그 파일도 사라져 저절로 나았다. "다시 시작하면 나아지는 고장"을 보이기 좋다.

[실습] DB까지 보는 liveness(`cascade.yaml`, `cascade.sh`). 앱마다 복제본 2, 5초마다 두 번 실패하면 판정
```text
01:46:15 DB 끔
01:46:32 bad: 0/1 r1, 0/1 r1                                  good: 0/1 r0, 0/1 r0
01:47:12 bad: CrashLoopBackOff r3, CrashLoopBackOff r3        good: 0/1 r0, 0/1 r0
01:47:52 DB 켬
01:48:00 bad: CrashLoopBackOff r4, 1/1 r5                     good: 1/1 r0, 1/1 r0
01:48:33 bad: 1/1 r5, 1/1 r5
```

DB가 97초 멈췄다. liveness가 DB를 보는 앱(bad)은 다섯 번씩 다시 시작했고, DB가 돌아온 뒤에도 기다리는 시간 때문에 41초가 지나서야 모두 돌아왔다. readiness만 DB를 보는 앱(good)은 한 번도 안 죽고 8초 만에 돌아왔다. 다만 readiness가 DB를 보면 모든 파드가 한꺼번에 빠지므로, DB 없이도 답할 수 있는 주소가 있는 앱에는 그것도 권하지 않는다.

### 2.4 20장 디플로이먼트 (옛 16 전체)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 16:129 | 둘 다 0이면 진행이 막힌다 | API 서버가 받지 않는다: `may not be 0 when maxSurge is 0` | [실습] |
| 16:120~127 | 1과 1일 때 새 파드가 준비된 뒤에 옛것을 줄인다 | 시작하자마자 옛것 하나를 함께 줄인다(여유 1이 있으므로) | [실습] 아래 |
| 16:118 | 동시에 도는 파드는 최대 5개 | 끝나는 중인 파드는 세지 않는다. 그래서 잠깐 더 많을 수 있다 | `D/concepts/workloads/controllers/deployment/` |
| 16:50 | 레플리카셋은 라벨만 보고 주인을 정한다 | `ownerReferences`로 정한다. 주인 없는 파드만 라벨이 맞으면 데려온다. 디플로이먼트의 레플리카셋은 셀렉터에 `pod-template-hash`가 있어 손으로 만든 파드를 데려오지 않는다 | [실습] 아래 |
| 16:149~153 | change-cause를 적는 때가 없다 | 이미지를 바꾼 다음 적는다. 먼저 적으면 앞 리비전의 사유가 덮인다 | [실습] |
| 16:155 | 600초 안에 배포가 끝나야 한다는 뜻으로 읽힌다 | 마지막으로 나아간 뒤로 600초다. 넘겨도 멈추거나 되돌리지 않고 상태만 적는다 | `D/concepts/workloads/controllers/deployment/#failed-deployment` |

- **빠진 것**: 셀렉터는 못 바꾼다. HPA를 쓰면 매니페스트에서 `replicas`를 뺀다. `minReadySeconds`(기본 0). `status.terminatingReplicas`가 1.35부터 베타이고 켜져 있다. 디플로이먼트의 `podReplacementPolicy`는 아직 없다(`https://github.com/kubernetes/enhancements/issues/5882`는 알파를 1.36으로 잡았지만 1.38.0의 소스에 칸도 스위치도 없다. 잡에만 있다). 1.38의 `spec.scheduling`은 알파다.
- **살릴 것**: 레플리카셋을 직접 쓰지 않는 까닭, 전략을 고르는 표(16:184~188), `pause`와 `resume`.

| 복제본 | 기본값 25%와 25%일 때 maxSurge | maxUnavailable | 롤아웃 중 최대 파드 |
|---:|---:|---:|---:|
| 1 | 1 | 0 | 2 |
| 2 | 1 | 0 | 3 |
| 3 | 1 | 0 | 4 |
| 4 | 1 | 1 | 5 |
| 10 | 3 | 2 | 13 |

앞의 셋은 [실습]으로 확인했다(레플리카셋의 애너테이션 `deployment.kubernetes.io/max-replicas`). 뒤의 둘은 셈이다.

[실습] 복제본 3, 1.0에서 2.0으로(`roll.yaml`). 이벤트가 그대로 이야기가 된다.
```text
8s  Scaled up replica set roll-7877dcf7c7 from 0 to 1
6s  Scaled down replica set roll-756ffc958b from 3 to 2
6s  Scaled up replica set roll-7877dcf7c7 from 1 to 2
4s  Scaled down replica set roll-756ffc958b from 2 to 1
4s  Scaled up replica set roll-7877dcf7c7 from 2 to 3
3s  Scaled down replica set roll-756ffc958b from 1 to 0
```

`maxSurge: 1`, `maxUnavailable: 1`이면 첫 순간(02:11:31)에 `새것 0 → 1`과 `옛것 3 → 2`가 함께 일어난다.

[실습] 멈춘 배포(없는 이미지, `progressDeadlineSeconds: 15`)
```text
$ kubectl rollout status deploy/roll
Waiting for deployment "roll" rollout to finish: 1 out of 3 new replicas have been updated...
error: deployment "roll" exceeded its progress deadline          (종료 코드 1)
READY 3/3  UP-TO-DATE 1  AVAILABLE 3                             (옛 파드 셋이 계속 받는다)
Available=True MinimumReplicasAvailable
Progressing=False ProgressDeadlineExceeded: ReplicaSet "roll-696cb54f47" has timed out progressing.
```

- 되돌리면 리비전 번호가 새로 매겨진다: 1, 2가 있을 때 되돌리면 2, 3이 되고 1은 사라진다. 같은 레플리카셋을 다시 쓴다.
- 1.36부터 `kubectl apply`로 만든 것을 `rollout undo`하면 경고가 나온다: `Rolling back will not update the kubectl.kubernetes.io/last-applied-configuration annotation …`(kubernetes/kubernetes#137064). 파일을 되돌려 적으라는 공유 결정 6의 근거가 된다.
- 셀렉터 바꾸기: `spec.selector: Invalid value: … field is immutable`.
- `rollout pause` 뒤에 이미지와 환경 변수를 바꾸고 `resume`하면 새 레플리카셋은 하나만 생긴다. `rollout restart`는 틀에 `kubectl.kubernetes.io/restartedAt` 애너테이션을 적는 것이다. `scale`은 리비전을 늘리지 않는다.
- `Recreate`: `Terminating 셋 → ContainerCreating → Running 0/1 → 1/1`까지 준비된 파드가 하나도 없는 시간이 2~3초 있었다.
- 카나리(서비스 하나에 1.0 둘, 2.0 하나): 300번 가운데 198번과 102번. 복제본 수로만 나눌 수 있다. 블루그린(셀렉터의 `track`을 blue에서 green으로): 500번 가운데 실패 0(`bg.yaml`).
- 라벨 `app: farm`만 단 낯선 파드를 만들면 디플로이먼트는 건드리지 않는데 서비스는 그 파드에도 요청을 보낸다. 반대로 파드의 `app` 라벨을 바꾸면 서비스에서 빠지고, 레플리카셋이 새 파드를 만들고, 뗀 파드는 주인 없이 남는다(고장 난 파드를 떼어 놓고 살필 때 쓴다).
- 도구의 지금 판: Argo Rollouts 1.11.0, Flagger 1.45.0.

### 2.5 21장 설정과 비밀값 (옛 19 전체)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 19:102 | 파일이 `/etc/config/app.properties`로 생긴다 | `items`에서 `path: application.properties`로 적었으니 `/etc/config/application.properties`다. `items`를 쓰면 적은 키만 생긴다 | [실습] |
| 19:176 | 환경 변수 이름 규칙을 따라야 한다 | 1.34부터 `=`만 아니면 인쇄할 수 있는 ASCII를 모두 쓴다. 컨피그맵의 키는 이제 모두 환경 변수가 된다 | `D/tasks/inject-data-application/define-environment-variable-container/`, [실습] |
| 19:195 | 보통 1분 안 | 열두 번 재서 10~82초 | [실습] 아래 |
| 19:119~125 | 종류 다섯 | 여덟이다. `kubernetes.io/dockercfg`, `kubernetes.io/ssh-auth`, `bootstrap.kubernetes.io/token`이 빠졌다. `service-account-token`은 옛 방식이다 | `D/concepts/configuration/secret/#secret-types` |
| 19:150 | etcd에 평문(base64)으로 저장된다 | base64는 API에서 주고받는 모양이다. etcd에는 암호화하지 않은 값이 들어간다 | `D/concepts/configuration/secret/` |

- **빠진 것**: `kubectl apply`의 262144바이트 한계, 없는 컨피그맵을 가리킬 때의 모습(2.2의 표), `optional: true`, 컨피그맵을 고친 뒤 다시 띄우는 법(`kubectl rollout restart`), 파일 권한. 출처는 `D/concepts/configuration/configmap/`과 `secret/`.
- **살릴 것**: 환경 변수와 볼륨을 견주는 표(19:171~176, 이름 규칙 줄은 뺀다), 이름에 판을 붙여 새로 만들기(19:223), 체크섬 애너테이션(19:200~206).

[실습] 컨피그맵을 고친 뒤 볼륨에 나타나기까지(`cm.yaml`, 파드 둘, 여섯 번)

| 회 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| 파드 가 | 43초 | 34초 | 10초 | 69초 | 42초 | 69초 |
| 파드 나 | 55초 | 54초 | 44초 | 28초 | 82초 | 33초 |

- 여섯 번 고치는 동안 환경 변수와 `subPath`로 붙인 파일은 끝까지 `v0`이었다.
- 파드의 애너테이션을 아무거나 고치면 1초 안에 갱신된다(문서에도 있는 방법). 늦는 까닭은 kubelet이 파드를 주기적으로 다시 맞추기 때문이다. 최대는 "kubelet의 주기 + 캐시가 늦는 시간"이다(`D/concepts/configuration/configmap/`).
- 볼륨 속은 `GREETING → ..data/GREETING`, `..data → ..2026_12_24_01_51_17…`인 심볼릭 링크다. 폴더를 통째로 바꿔 끼우므로 파일이 반쯤 바뀐 상태로 보이지 않는다.
- 크기: 1MiB를 넘으면 `Too long: may not be more than 1048576 bytes`(시크릿도 같다). 300KB를 `kubectl apply`하면 그보다 먼저 `metadata.annotations: Too long: may not be more than 262144 bytes`로 막힌다. `--server-side`로는 된다.
- `envFrom`: 키 `LOG_LEVEL`, `farm.name`, `1st-field`, `app.properties`가 모두 환경 변수로 들어왔다. 문서의 "규칙에 안 맞는 키는 빠진다"는 말은 컨피그맵에서는 더 일어나지 않는다. 앱이나 셸이 그런 이름을 읽지 못할 수는 있다.
- `immutable`: 고치면 `data: Forbidden: field is immutable when immutable is set`. `immutable: false`로 되돌리는 것도 안 된다. 지우고 다시 만들어도 이미 뜬 파드는 옛것을 물고 있으므로 파드도 다시 만든다.
- 시크릿: `describe`는 `password: 9 bytes`만 보인다. `get -o jsonpath` 뒤에 `base64 -d`를 붙이면 바로 나온다. 볼륨은 `tmpfs … noswap`이라 메모리에만 있다. 컨피그맵 볼륨은 노드의 디스크다.
- 시크릿 볼륨에 `defaultMode: 0400`을 주면 파일 주인이 root라서, 10001번으로 도는 앱은 `Permission denied`가 난다. `0440`과 `fsGroup`을 함께 쓴다(45장).
- 초기화 컨테이너가 만든 파일에서 환경 변수를 읽는 `fileKeyRef`가 1.35부터 베타다(`D/tasks/inject-data-application/define-environment-variable-via-file/`). 값은 작은따옴표로 감싸야 한다. `TOKEN="x"`는 `couldn't parse env file`로 실패한다([실습]).

### 2.6 22장 데몬셋 (옛 17의 1, 2절)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 17:62, 20:279 | 스케줄러가 아니라 다른 방식으로 노드를 고른다, `nodeName`을 적는 것과 비슷하다 | 컨트롤러가 노드마다 파드를 만들며 `metadata.name`으로 고르는 노드 어피니티를 적고, 기본 스케줄러가 놓는다 | `D/concepts/workloads/controllers/daemonset/#how-daemon-pods-are-scheduled`, [실습] |
| 17:79 | `maxUnavailable`과 `maxSurge`로 함께 조절한다 | 둘을 함께 0이 아닌 값으로 둘 수 없다: `may not be set when maxUnavailable is non-zero`. 기본은 1과 0 | [실습] |
| 17:46~47 | `operator: Exists`만 적은 톨러레이션 | 모든 테인트를 견딘다. 컨트롤 플레인에만 더 띄우려면 `node-role.kubernetes.io/control-plane`만 적는다 | [실습] |

[실습] (`ds.yaml`) 처음에는 워커 둘에만 하나씩. 톨러레이션을 더하면 하나씩 바뀌며 셋이 된다. 파드에는 저절로 `not-ready`, `unreachable`(NoExecute, 시간 제한 없음), `disk-pressure`, `memory-pressure`, `pid-pressure`, `unschedulable`(NoSchedule)을 견디는 것이 붙는다. 그래서 막아 둔(cordon) 노드에도 뜨고, 노드가 끊겨도 5분 뒤에 쫓겨나지 않는다. `hostNetwork`면 `network-unavailable`도 붙는다. 이벤트의 보낸 이는 `default-scheduler`다.

[실습] 노드 라벨을 따라 움직이는 모습(`nodeSelector: {saessak.example/sensor: "true"}`)
```text
02:13:25 라벨 없음:       원함=0
02:13:28 worker에 라벨:   원함=1  Running(saessak-worker)
02:13:34 worker2에도:     원함=2  Running(saessak-worker) Running(saessak-worker2)
02:13:40 하나를 지우면:   원함=2  (다시 생겼다)
02:13:46 worker 라벨을 떼면: 원함=1  Running(saessak-worker2)
```

- 클러스터에 이미 도는 데몬셋: `kube-system`의 `kindnet`, `kube-proxy`(노드마다 하나씩 셋).
- `kubectl drain`은 데몬셋의 파드가 있으면 `cannot delete DaemonSet-managed Pods (use --ignore-daemonsets to ignore)`로 멈춘다(49장).
- 살릴 것: 쓰임새 목록(17:26~29), `OnDelete`.

### 2.7 23장 스테이트풀셋 (옛 17의 3~6절, 32의 1~3절)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 17:106~138, 32:48~80 | mysql과 postgres 예제에 비밀번호가 없다. 32:77의 `fast-ssd` 클래스도 없다 | 둘 다 뜨지 않는다. postgres의 로그: `Database is uninitialized and superuser password is not specified` | [실습] |
| 32:70 | postgres 데이터를 `/var/lib/postgresql/data`에 붙인다 | 18부터는 `/var/lib/postgresql`에 붙인다. 옛 자리에 붙이면 `in 18+, these Docker images are configured to …`로 멈춘다 | `https://hub.docker.com/_/postgres`, [실습] |
| 17:195, 32:97~111 | 노드가 죽으면 다른 노드에서 같은 디스크로 뜬다 | 두 조건이 붙는다. 디스크가 그 노드에서도 닿아야 하고(실습의 `standard`는 노드의 폴더라 못 옮긴다), 옛 파드가 끝난 것이 확인돼야 한다. 노드가 끊기면 파드는 `Terminating`으로 남고 새것을 만들지 않는다. 노드가 돌아오거나, 노드 오브젝트를 지우거나, `node.kubernetes.io/out-of-service` 테인트를 붙여야 풀린다 | `D/tasks/run-application/force-delete-stateful-set-pod/` |
| 32:114 | PVC는 스테이트풀셋에 묶여 있다 | 이름 규칙으로만 이어진다. 기본값(Retain)에서는 주인이 없다 | `D/concepts/workloads/controllers/statefulset/` |
| 17:197 | 1.27부터 PVC 정책을 쓴다 | 1.27 베타, 1.32 정식 | 기능 스위치 StatefulSetAutoDeletePVC |
| 17:210 | 늘 하나씩 바꾼다 | 기본은 하나씩이다. `rollingUpdate.maxUnavailable`이 1.37부터 베타이고 켜져 있다(1.35에 켰다가 버그로 껐다) | 1.37 릴리스 글, [실습] |
| 32:150 | CloudNativePG와 Strimzi도 속에서 스테이트풀셋을 쓴다 | 둘 다 쓰지 않는다. CloudNativePG는 파드와 PVC를 직접 다루고, Strimzi는 0.35에서 StrimziPodSet으로 바꾸고 스테이트풀셋 지원을 뺐다 | `https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/controller.md`, `https://github.com/strimzi/strimzi-kafka-operator/blob/main/CHANGELOG.md` |

- **빠진 것**: 스테이트풀셋은 복제를 해 주지 않는다(옛 그림의 primary와 replica는 앱이 하는 일이다). `serviceName`과 `volumeClaimTemplates`는 만든 뒤에 못 바꾼다(디스크를 늘리려면 PVC를 고친다). 헤드리스 서비스는 직접 만들어야 한다. 1.38부터 `updateStrategy: Recreate`가 베타이고 켜져 있다. 출처는 `D/concepts/workloads/controllers/statefulset/`.

[실습] 만들어지는 순서(`sts.yaml`, 준비에 2초)
```text
01:53:08 db-0 0/1 Pending
01:53:15 db-0 1/1 Running | db-1 0/1 Pending            (앞이 준비된 뒤에 다음)
01:53:20 db-0 1/1 | db-1 1/1 | db-2 0/1 Pending
PVC: data-db-0, data-db-1, data-db-2 (틀 이름-스테이트풀셋 이름-번호)
```

- DNS: `db.r-c.svc.cluster.local`은 파드 셋의 주소를, `db-1.db.r-c.svc.cluster.local`은 하나를 준다. 파드 안에서 `hostname -f`는 `db-0.db.r-c.svc.cluster.local`이다.
- `db-1`을 지우면 같은 이름, 같은 디스크로 다시 뜨고 주소만 바뀐다(10.244.1.172 → 10.244.1.175). `/data/first`에 적은 처음 만든 때가 그대로다.
- 파드에 `apps.kubernetes.io/pod-index`와 `statefulset.kubernetes.io/pod-name` 라벨이 붙는다.
- 3에서 1로 줄여도 PVC 셋이 남는다. 다시 늘리면 옛 데이터가 있다. `whenScaled: Delete`로 바꾸고 2에서 1로 줄이면 `data-db-1`만 사라진다. 그 전에 남겨진 `data-db-2`는 그대로다(줄이는 순간에 쫓기는 것만 지운다).
- `partition: 1`로 두고 틀을 바꾸면 `db-1`만 새 리비전이 된다.
- `ordinals.start: 5`로 바꾸면 `db-5`, `db-6`을 먼저 띄우고 뒤에 옛 번호를 지운다(1.31 정식).
- 복제본 3, 준비에 4초일 때 롤아웃: `maxUnavailable` 1이면 24초, 2면 16초(`sts2.yaml`).
- `farm-db`를 `postgres:18`로 세워 확인했다(`farmdb.yaml`: 비밀번호는 시크릿, `mountPath: /var/lib/postgresql`, readiness는 `pg_isready -U farm`, 한도 256Mi). `PGDATA`는 `/var/lib/postgresql/18/docker`다. `farm-api`로 기록을 하나 적고 `farm-db-0`을 지웠다가 다시 물으니 기록이 남아 있었다.

[실습] 고장 난 판을 올렸다가 되돌리기. 처음 배우는 사람이 꼭 걸린다.
```text
set image … busybox:nope      → db-1 0/1 ErrImagePull
set image … busybox:1.37(되돌림) → 15초 뒤에도 db-1은 busybox:nope, ImagePullBackOff
kubectl delete pod db-1       → 바른 이미지로 다시 뜬다
```

알려진 문제로 문서에 적혀 있고(`#forced-rollback`) 1.37.0에서도 그대로다. 살릴 것: 디플로이먼트로 DB를 띄우면 안 되는 까닭(32:21~23), 세 컨트롤러를 견주는 표(17:224~231).

### 2.8 24장 잡과 크론잡 (옛 18 전체)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 18:97 | 재시도 간격은 최대 6분 | 최대 10분 | `D/concepts/workloads/controllers/job/#pod-backoff-failure-policy`, `S/pkg/controller/job/job_controller.go` 79행 |
| 18:192 | `startingDeadlineSeconds`가 없으면 놓친 실행이 한꺼번에 몰린다 | 가장 최근 것 하나만 시작한다 | [실습] 아래 |
| 18:180 | `Forbid`는 이번 일정을 건너뛴다 | 앞 잡이 끝나자마자 밀린 일정 하나가 늦게 시작한다. 정말 건너뛰려면 `startingDeadlineSeconds`를 함께 짧게 둔다(10초보다 짧으면 아예 안 돌 수 있다) | [실습] 아래 |
| 18:194~208 | 겹침을 먼저 보고 마감을 본다 | 마감을 먼저 본다 | `S/pkg/controller/cronjob/cronjob_controllerv2.go` 568행부터 |
| 18:210 | 개수를 정하지 않으면 잡이 계속 쌓인다 | 기본으로 성공 3개, 실패 1개만 남긴다. 계속 쌓이는 것은 크론잡 없이 만든 잡이다 | `D/concepts/workloads/controllers/cron-jobs/` |
| 18:115 | `podFailurePolicy`는 1.25부터 | 1.25 알파, 1.31 정식. `restartPolicy: Never`일 때만 쓴다 | 같은 문서 |

- **빠진 것**: `parallelism`만 두면 하나라도 성공한 뒤로 새 파드를 만들지 않는다. `OnFailure`는 한도에 닿으면 파드를 지워 로그가 사라질 수 있다. 같은 잡이 두 번 돌 수 있으니 두 번 돌아도 괜찮게 만든다. 크론잡 이름은 52자까지. `CRON_TZ=`는 거절된다(`use timeZone field instead`). `@daily` 같은 줄임말도 된다. 손으로 한 번 돌리기는 `kubectl create job 새이름 --from=cronjob/이름`. 출처는 `D/concepts/workloads/controllers/job/`과 `cron-jobs/`.

| 기능 | 상태(1.37) |
|---|---|
| 번호가 있는 잡(`completionMode: Indexed`), `suspend` | 1.24 정식 |
| `ttlSecondsAfterFinished` | 1.23 정식 |
| `timeZone` | 1.27 정식. 안 적으면 kube-controller-manager의 시간대 |
| `podFailurePolicy` | 1.31 정식 |
| `backoffLimitPerIndex`, `successPolicy` | 1.33 정식 |
| `podReplacementPolicy` | 1.34 정식. 기본은 끝나기 시작하면 바로 새 파드, `Failed`면 완전히 끝난 뒤(`podFailurePolicy`를 쓰면 이쪽이 기본) |
| `spec.scheduling`(한꺼번에 자리 잡기) | 칸이 1.37에 생겼다(알파). 1.38 베타이지만 꺼져 있다 |

[실습] 잡 일곱 개(`jobs.yaml`)

| 잡 | 설정 | 결과 |
|---|---|---|
| idx | 5개, 동시에 2개, Indexed | 16초에 `5/5`. 로그 `밭 0 정리, idx-0`. 번호는 `JOB_COMPLETION_INDEX` |
| failjob | 종료 코드 42면 FailJob | 한 번 만에 `Failed`, `PodFailurePolicy … failed with exit code 42 matching FailJob rule at index 0` |
| retry | `backoffLimit: 3`, 늘 실패 | 파드를 만든 때 01:55:46, :57, 01:56:17, … (10초, 20초, 40초) |
| perindex | 1번만 실패, `backoffLimitPerIndex: 0` | `completedIndexes=0,2,3 failedIndexes=1`, 잡은 `Failed` |
| success | 0번이 성공하면 끝 | `1/3`에서 `Complete`, 나머지 파드는 정리 |
| deadline | `activeDeadlineSeconds: 5` | `DeadlineExceeded` |
| ttl | 10초 | 10초 뒤 오브젝트가 사라짐(`NotFound`) |

[실습] 크론잡(`cron.yaml`)

- 놓친 일정: 매분 도는 크론잡의 `status.lastScheduleTime`을 세 시간 전으로 고치고 `suspend`를 풀었다(180번 놓친 셈). 잡은 하나만 생겼고 경고가 남았다: `TooManyMissedTimes: too many missed start times. Set or decrease .spec.startingDeadlineSeconds or check clock skew`. "100번 넘게 놓치면 시작하지 않는다"는 옛 설명은 이제 틀리다. 문서도 고쳐졌다.
- 겹침: 매분, 90초 걸리는 잡, `Forbid`.
```text
잡                  예정       만든 때    끝난 때
overlap-29967957   01:57:00   01:57:00   01:58:34
overlap-29967958   01:58:00   01:58:34   …            (34초 늦게 시작)
이벤트: JobAlreadyActive  Not starting job because prior execution is running and concurrency policy is Forbid
```

- **살릴 것**: cron 다섯 자리 그림(18:153~161), 겹침 정책 표, 나눠 하기 두 모양(18:212~243).

### 2.9 25장 CPU와 메모리 (옛 22 전체)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 22:87~93, 22:121~126 | QoS가 쫓겨나는 순서를 정한다 | kubelet은 QoS를 보지 않는다. 요청을 넘겨 쓰는 파드부터, 그 안에서 우선순위와 넘긴 양으로 정한다. QoS는 결과를 어림하는 데 쓴다. OOM 점수에는 QoS가 쓰인다 | `D/concepts/scheduling-eviction/node-pressure-eviction/#pod-selection-for-kubelet-eviction` |
| 22:82 | 메모리 요청과 한도를 같게 하면 OOM을 막는다 | 한도를 넘으면 똑같이 죽는다. 막는 것은 노드가 모자랄 때 먼저 희생되는 일이다 | 같은 곳 |
| 22:61 | 프로세스를 죽인다 | cgroup v2에서는 컨테이너 안의 프로세스를 모두 함께 죽인다(`memory.oom.group=1`). kubelet 설정 `singleProcessOOMKill`로 끌 수 있다 | [실습], `https://docs.kernel.org/admin-guide/cgroup-v2.html` |

- **빠진 것**: 한도만 적으면 요청이 같은 값으로 채워진다(그래서 Guaranteed가 된다. [실습]). `400m` 메모리는 0.4바이트다. 메모리 초과는 이벤트에 남지 않는다. JVM. 제자리에서 크기 바꾸기. 할당 가능량. 출처는 `D/concepts/configuration/manage-resources-containers/`.
- **살릴 것**: 스케줄러는 사용량이 아니라 요청의 합을 본다(22:26), CPU 한도를 신중히(22:82), LimitRange와 ResourceQuota를 함께 쓰는 까닭(22:197).

[실습] 파드가 cgroup v2에서 갖는 값(`cg.yaml`. 노드 4코어, 약 3.8GiB)

| 자원 | QoS | 컨테이너 `cpu.weight` | `cpu.max` | `memory.max` | `oom_score_adj` |
|---|---|---:|---|---|---:|
| 요청 250m/32Mi, 한도 500m/64Mi | Burstable | 35 | `50000 100000` | 67108864 | 992 |
| 요청과 한도 1/64Mi | Guaranteed | 100 | `100000 100000` | 67108864 | -997 |
| 요청만 100m/32Mi | Burstable | 17 | `max 100000` | `max` | 992 |
| 아무것도 없음 | BestEffort | 1 | `max 100000` | `max` | 1000 |

- 요청은 `cpu.weight`(모자랄 때 나누는 비율), 한도는 `cpu.max`(100ms 가운데 쓸 수 있는 시간)가 된다. 메모리 요청은 기본 설정에서 cgroup에 아무것도 적지 않는다(`memory.min`, `memory.low`, `memory.high` 모두 기본값). OOM 점수에만 쓰인다: 1000 - 1000 × 요청 ÷ 노드 메모리.
- 셈법이 바뀌었다. runc 1.3.2와 crun 1.23부터 1코어가 39가 아니라 100이 된다(cgroup v2의 기본값과 같다). 쿠버네티스가 아니라 런타임이 바꾼 것이라, 파드 전체를 묶는 cgroup은 kubelet이 옛 셈법으로 적는다(1코어 39, 250m 10, 100m 4. [실습], 1.38.0 소스도 같다). `https://kubernetes.io/blog/2026/01/30/new-cgroup-v1-to-v2-cpu-conversion-formula/`
- MemoryQoS가 1.37부터 베타이고 켜져 있지만, `memoryThrottlingFactor`와 `memoryReservationPolicy`를 정하지 않으면 아무 일도 하지 않는다. `https://kubernetes.io/blog/2026/09/14/kubernetes-v1-37-memory-qos-graduates-to-beta/`

[실습] CPU 한도(`burn.yaml`, `/burn?ms=1000`: CPU 1초어치 일)

| 한도 | 걸린 시간 | `cpu.stat` |
|---|---:|---|
| 200m | 5.05초 | `nr_periods 56 nr_throttled 49` |
| 없음 | 1.02초 | `nr_throttled 0` |

[실습] 메모리 한도 64Mi(`oom.yaml`). `/leak?mb=10`을 두 번 부르고 `/leak?mb=100`을 부르면 `Empty reply from server`가 오고,
```text
NAME        READY   STATUS      RESTARTS
oom         1/1     Running     1 (4s ago)
oom-never   0/1     OOMKilled   0             (restartPolicy: Never)
    Last State:     Terminated
      Reason:       OOMKilled
      Exit Code:    137
```

파드의 이벤트에는 아무것도 없다. `Last State`를 봐야 한다. 앱의 로그에도 죽는다는 말이 없다(`--previous`로 앞 컨테이너의 로그를 본다). 셸이 띄운 자식이 넘겼을 때도 셸까지 함께 죽었다. 커널 로그: `Tasks in … are going to be killed due to memory.oom.group set`.

[실습] 다시 띄우지 않고 바꾸기(1.35 정식. `D/tasks/configure-pod-container/resize-container-resources/`)
```text
kubectl patch pod burn-lim --subresource resize -p '{"spec":{"containers":[{"name":"api","resources":{"limits":{"cpu":"1"}}}]}}'
cpu.max 20000 → 100000, 같은 일이 4.98초 → 1.00초, 재시작 0      이벤트 ResizeStarted, ResizeCompleted
메모리 한도 64Mi → 96Mi: memory.max 100663296, 재시작 0
```

- `--subresource resize` 없이 고치면 `pod updates may not change fields other than …`으로 거절된다. 노드보다 크게는 `node didn't have enough allocatable resources`, QoS가 바뀌는 값은 `Pod QOS Class may not change as a result of resizing`.
- 지금 자리가 없으면 `PodResizePending`의 `Deferred`로 기다린다. `resizePolicy`로 메모리만 다시 시작하게 할 수 있다. JVM처럼 뜰 때 크기를 정하는 앱에는 늘려 줘도 소용이 없다. 디플로이먼트의 틀을 고치면 여전히 새 파드로 바뀐다. 1.38부터 자리를 내려고 낮은 우선순위를 밀어낼 수 있다(베타, 켜짐).
- 파드 전체에 거는 `spec.resources`는 1.34 베타(켜짐), 1.38 정식. [실습] 컨테이너 둘에 파드 한도 500m/96Mi를 주면 한도를 안 적은 컨테이너도 `memory.max`가 100663296이 된다.

JVM: [실습] Temurin 25, 한도별 기본 최대 힙(`MaxRAMPercentage` 25)

| 메모리 한도, CPU | 최대 힙 | GC |
|---|---:|---|
| 256Mi, 1 | 126MiB | Serial |
| 512Mi, 1 | 128MiB | Serial |
| 1Gi, 2 | 256MiB | Serial |
| 2Gi, 2 | 512MiB | G1 |
| 512Mi, 1에 `-XX:MaxRAMPercentage=75` | 384MiB | Serial |

힙 말고도 스레드, 메타스페이스, 버퍼가 메모리를 쓰므로 100에 가깝게 두지 않는다. CPU 한도 0.5면 JVM은 CPU를 1개로 본다(`Effective CPU Count: 1`).

할당 가능량: 전체에서 `kubeReserved`, `systemReserved`, 축출 기준(기본 메모리 100Mi)을 뺀 값이다(`D/tasks/administer-cluster/reserve-compute-resources/`). 스왑: 1.34 정식, 기본은 `NoSwap`이라 파드는 못 쓴다([실습] 컨테이너의 `memory.swap.max=0`). `LimitedSwap`을 노드에 켜야 하고, 1.38에 파드가 양을 정하는 `WorkloadControlledSwap`이 알파로 들어왔다.

[실습] 울타리(`D/concepts/policy/limit-range/`, `resource-quotas/`)

- ResourceQuota가 있는 곳에 요청 없는 파드: `failed quota: team: must specify limits.memory for: p1; requests.cpu for: p1; …`. 같은 것을 디플로이먼트로 만들면 `created`라고 나오고 파드가 안 생긴다. `kubectl get deploy`의 `0/1`, `ReplicaFailure=True FailedCreate`, 레플리카셋의 이벤트에서 까닭을 본다.
- LimitRange를 더하면 `{"limits":{"memory":"64Mi"},"requests":{"cpu":"50m","memory":"32Mi"}}`로 채워진다. 최댓값을 넘기면 `maximum memory usage per Container is 128Mi, but limit is 256Mi`. 이미 뜬 파드에는 영향이 없다.

### 2.10 26장 스케줄러 (옛 20의 1~3절)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 20:74~76 | 점수 플러그인 셋 | 남은 자리가 넓은 노드에 점수를 주는 `NodeResourcesFit`(기본 `LeastAllocated`)이 빠졌다. 가중치: TaintToleration 3, NodeAffinity 2, PodTopologySpread 2, InterPodAffinity 2, 나머지 1 | `S/pkg/scheduler/apis/config/v1/default_plugins.go` |
| 21:132~137 | descheduler의 정책(strategy) | 지금은 `descheduler/v1alpha2`의 프로파일과 플러그인이다. 0.37.0(1.37용). 기본은 요청으로 셈하고, 지표로 셈하게 할 수도 있다 | `https://github.com/kubernetes-sigs/descheduler/blob/v0.37.0/README.md` |

- **빠진 것**: 노드 어피니티의 여러 `nodeSelectorTerms`는 하나만 맞으면 되고 `matchExpressions`는 모두 맞아야 한다. 가중치는 1~100. `Gt`, `Lt`는 노드 어피니티에만 있다. 파드 안티어피니티는 이미 떠 있는 파드의 규칙도 지킨다. `matchLabelKeys`(1.33 정식. 문서의 쪽지는 아직 베타라고 적었다). 노드가 100개를 넘으면 일부만 보고 고른다. `schedulingGates`(1.30 정식)면 STATUS가 `SchedulingGated`다. 출처는 `D/concepts/scheduling-eviction/` 아래의 `assign-pod-node/`, `kube-scheduler/`.
- **살릴 것**: 스케줄러는 자리만 정하고 띄우는 것은 kubelet(20:21), `IgnoredDuringExecution`의 뜻(20:115), `topologyKey`(20:149).

[실습] Pending의 까닭 읽기. `0/3 nodes are available:` 뒤를 노드 수로 나눠 읽는다.

| 까닭 | 메시지 |
|---|---|
| CPU 부족 | `1 node(s) had untolerated taint(s), 2 Insufficient cpu` |
| 라벨이 없음 | `2 node(s) didn't match Pod's node affinity/selector` |
| 안티어피니티 | `2 node(s) didn't match pod anti-affinity rules` |
| 고르게 펴기 | `2 node(s) didn't match pod topology spread constraints` |

뒤의 `preemption: …`은 밀어내서 자리를 만들 수 있는지 본 결과다. `Preemption is not helpful for scheduling`이면 밀어내도 소용없다는 뜻이다.

[실습] 쓰지 않아도 자리를 차지한다. CPU 2500m을 요청하고 잠만 자는 파드 셋: 둘은 뜨고 하나는 `2 Insufficient cpu`. 그때 `kubectl top node`는 워커가 5퍼센트와 4퍼센트, `describe node`의 요청 합은 `3060m (76%)`이었다.

[실습] 안티어피니티와 롤아웃(`anti.yaml`). "노드마다 하나"를 required로 걸고 워커 수(2)만큼 띄운 뒤 새 판을 올리면 새 파드가 영영 Pending이다. 기본 설정에서 `maxUnavailable`이 0이라 옛것을 못 줄이고, 새것은 옛것 때문에 자리가 없다. `maxUnavailable: 1`로 두거나 `matchLabelKeys: [pod-template-hash]`를 적으면 풀린다(둘 다 확인했다). `matchLabelKeys`는 옛 파드에도 있어야 통한다. 새 틀에만 넣으면 `2 node(s) didn't satisfy existing pods anti-affinity rules`로 여전히 막혔고, 한 번 모두 내렸다 올린 뒤부터 됐다.

[실습] 한 번 정하면 옮기지 않는다(`stay.yaml`. 아무 규칙 없이 복제본 3). 한 노드를 막아 두고 띄우면 셋 모두 `saessak-worker`에 간다. 노드를 풀고 12초가 지나도 3과 0이다. `kubectl rollout restart` 뒤에 2와 1로 나뉜다. `ScheduleAnyway`로 펴는 규칙을 둔 앱도 노드를 푸는 것만으로는 움직이지 않았다.

### 2.11 27장 테인트와 고르게 펴기 (옛 20의 4~6절, 21의 2, 3절)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 20:276 | `nodeName`으로 없는 노드를 적으면 파드가 실패한다 | 없는 노드면 1분쯤 뒤 파드가 통째로 지워진다(파드 정리 컨트롤러). 자리가 모자란 노드면 `Failed`, `OutOfcpu` | [실습] |
| 21:125 | 기본 분산이 "설정돼 있다" | 스케줄러에 내장돼 있다: 호스트 이름 maxSkew 3, 존 maxSkew 5, 둘 다 `ScheduleAnyway`. 파드에 규칙을 직접 적으면 이 둘은 쓰지 않는다 | `D/concepts/scheduling-eviction/topology-spread-constraints/#internal-default-constraints` |
| 20:211 | 마스터 노드 | 컨트롤 플레인. 테인트는 `node-role.kubernetes.io/control-plane:NoSchedule` | [실습] |

- **빠진 것**: 모든 파드에 저절로 붙는 300초. 줄일 때나 노드가 늘 때는 다시 펴 주지 않는다(2.10의 마지막 실습). 노드 테인트를 셈에 넣는 칸. `Gt`, `Lt` 톨러레이션은 1.35 알파이고 1.38에서도 알파다.
- **살릴 것**: 톨러레이션은 자격일 뿐이라 어피니티와 함께 써야 한다(20:254~256).

- 노드가 죽고 옮겨지기까지: kubelet의 소식이 50초 끊기면(`--node-monitor-grace-period`) 노드가 `Unknown`이 되고 `node.kubernetes.io/unreachable:NoExecute`가 붙는다. 파드마다 `not-ready`와 `unreachable`을 300초 견디는 톨러레이션이 저절로 들어 있으므로([실습] `describe pod`의 `op=Exists for 300s`) 합쳐서 6분쯤 뒤에 쫓겨난다. 더 빨리 옮기려면 `tolerationSeconds`를 직접 적는다. 노드를 끄는 실험은 하지 않았다.
- `NoSchedule`은 이미 떠 있는 파드를 그대로 두고, `PreferNoSchedule`은 점수만 깎고, `NoExecute`는 떠 있는 것도 쫓아낸다(`D/concepts/scheduling-eviction/taint-and-toleration/`). 이때 PDB를 보지 않는다(파드를 바로 지운다. `S/pkg/controller/tainteviction/taint_eviction.go` 147행).

[실습] 고르게 펴기의 함정(`spread.yaml`. 복제본 3, 호스트 이름, `maxSkew: 1`, `DoNotSchedule`)
```text
1 Pending   1 Running saessak-worker   1 Running saessak-worker2
1 node(s) had untolerated taint(s), 2 node(s) didn't match pod topology spread constraints
```

셋째 파드를 워커에 놓으면 2, 1, 0이 된다. 테인트 때문에 못 가는 컨트롤 플레인도 0개짜리 자리로 세기 때문이다(`nodeTaintsPolicy`의 기본값이 `Ignore`). `nodeTaintsPolicy: Honor`를 더하면 2와 1로 모두 뜬다. 12장의 클러스터에서 그대로 겪는 일이라 꼭 싣는다.

[실습] 존 라벨이 없는 노드에서 옛 21:74의 예를 돌리면 여섯 개가 모두 Pending이다: `didn't match pod topology spread constraints (missing required label)`.

### 2.12 28장 우선순위와 쫓아내기 (옛 21의 1, 5절, 12의 5절)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 21:43~54 | 쫓겨난 파드가 큐로 돌아간다 | 그 파드는 지워진다. 디플로이먼트가 새 파드를 만들어 새 이름으로 기다린다. 홀로 만든 파드는 사라진다 | [실습] 아래 |
| 21:57 | "preemption을 피해야 하는 파드"에 `preemptionPolicy: Never`(밀려나지 않게 해 주는 것으로 읽힌다) | 남을 밀어내지 않겠다는 뜻이다. 자기는 밀려날 수 있다. 우선순위 클래스에 적는다 | `D/concepts/scheduling-eviction/pod-priority-preemption/`, [실습] |
| 21:196 | BestEffort, Burstable, Guaranteed 순 | 1.1의 표 | |
| 12:185 | PDB가 `kubectl delete pod`를 막아 준다 | 막지 않는다. 스스로 비우는 일이지만 축출 API를 거치지 않는다 | `D/concepts/workloads/pods/disruptions/`, [실습] |

네 가지 쫓아내기

| | 밀어내기 | 노드 압박 축출 | 축출 API | 테인트 |
|---|---|---|---|---|
| 누가 | 스케줄러 | 그 노드의 kubelet | drain, 노드 자동 확장, descheduler | 테인트 축출 컨트롤러 |
| 언제 | 높은 파드가 자리를 못 찾을 때 | 메모리, 디스크, PID가 기준 아래로 | 사람이나 도구가 부를 때 | `NoExecute` 테인트를 못 견딜 때 |
| PDB | 되도록 지키되 어길 수 있다 | 보지 않는다 | 지킨다(어기면 429) | 보지 않는다 |
| 유예 시간 | 파드의 값 | 급한 기준이면 0초 | 파드의 값 | 파드의 값 |
| 남는 것 | 지워진다 | `Failed` 파드가 남는다 | 지워진다 | 지워진다 |
| `DisruptionTarget`의 까닭 | `PreemptionByScheduler` | `TerminationByKubelet` | `EvictionByEvictionAPI` | `DeletionByTaintManager` |

- kubelet의 기본 기준(리눅스, `D/concepts/scheduling-eviction/node-pressure-eviction/`): `memory.available<100Mi`, `nodefs.available<10%`, `imagefs.available<15%`, `nodefs.inodesFree<5%`, `imagefs.inodesFree<5%`. 하나라도 고치면 적지 않은 나머지는 0이 된다(`mergeDefaultEvictionSettings: true`면 남는다). 10초마다 본다. 디스크가 모자랄 때는 파드를 쫓아내기 전에 죽은 컨테이너와 안 쓰는 이미지부터 치운다. 압박 표시는 5분 동안 유지된다.
- OOM과 다르다: OOM은 커널이 컨테이너를 죽이고 같은 자리에서 다시 뜬다. 축출은 kubelet이 파드를 끝내고, 컨트롤러가 만든 새 파드가 압박 테인트가 없는 노드에 놓인다.
- 우선순위 클래스(`D/concepts/scheduling-eviction/pod-priority-preemption/`): 기본으로 `system-cluster-critical`(2000000000)과 `system-node-critical`(2000001000) 둘. 직접 만드는 값은 10억까지, 이름은 `system-`으로 시작할 수 없다. 적지 않은 파드는 0이다.
- 1.38에 `EvictionRequest` API가 알파로 들어왔다(1.37에도 스위치는 있다).

[실습] 밀어내기(`prio.yaml`. 남에게 영향이 없게 가상의 자원 `saessak.example/slot`을 노드에 둘 두고 썼다)
```text
01:59:55 low-…-dzc5d Terminating   low-…-w5pcl Pending   low-bare Terminating   order-api Pending (nominatedNodeName=saessak-worker2)
02:00:02 low-…-w5pcl Pending       order-api Running     low-bare는 사라졌다
이벤트 Preempted: Preempted by pod … on node saessak-worker2
```

7초가 걸린 것은 밀려난 파드의 유예 시간(5초) 때문이다. `preemptionPolicy: Never`인 파드는 `preemption: not eligible due to preemptionPolicy=Never`로 기다리기만 했다.

[실습] PDB(`pdb.yaml`. 복제본 2, `minAvailable: 2`. 문서는 `D/tasks/run-application/configure-pdb/`)

| 한 일 | 결과 |
|---|---|
| 축출 API | `TooManyRequests: Cannot evict pod as it would violate the pod's disruption budget.` |
| `kubectl delete pod` | 바로 지워진다 |
| 두 파드가 모두 준비 안 된 상태에서 축출 | 역시 거절(기본 `IfHealthyBudget`). 고장 난 앱 때문에 노드를 못 비운다 |
| `unhealthyPodEvictionPolicy: AlwaysAllow` 뒤 | 201, 축출된다(1.31 정식. 문서도 이쪽을 권한다) |

- `minAvailable`을 복제본 수와 같게, 또는 `maxUnavailable`을 0으로 두면 `ALLOWED DISRUPTIONS`가 0이라 drain이 끝나지 않는다. `maxUnavailable: 1`이 복제본 수가 바뀌어도 맞는다. 한 파드가 PDB 둘에 걸리면 축출이 500으로 거절된다.

[실습] kubelet이 쫓아낸 모습(`evictdisk.yaml`. 임시 저장소 한도 20Mi에 40MB를 쓴다. 노드 압박을 만들지 않고 보일 수 있다)
```text
disk-…-n9xh2 0/1 Error     Failed Evicted Pod ephemeral local storage usage exceeds the total limit of containers 20Mi.
disk-…-s9vlt 1/1 Running
```

STATUS에는 `Error`로 보였다. `.status.reason`이 `Evicted`인지 본다. 쫓겨난 파드의 기록은 저절로 지워지지 않는다(끝난 파드가 12500개를 넘으면 치운다).

- **살릴 것**: 밀어내기와 축출의 차이(21:209~211).

### 2.13 29장 HPA (옛 23의 1, 2, 6절)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 23:44 | 공식에 올림이 없다 | `올림(지금 수 × 지금 값 ÷ 목표 값)`. 비가 1에서 10퍼센트 안이면 움직이지 않는다 | `D/concepts/workloads/autoscaling/horizontal-pod-autoscale/` |
| 23:166 | HPA는 0으로 못 줄인다 | 1.37부터 `minReplicas: 0`이 베타이고 켜져 있다. Object나 External 지표가 있을 때만 된다 | 1.37 릴리스 글, [실습] |

- **빠진 것**: 요청이 없으면 셈하지 못한다. 준비 안 된 파드와 지표가 빠진 파드의 셈법. `ContainerResource`(1.30 정식). 지표가 여럿이면 가장 큰 값. 매니페스트의 `replicas`가 HPA와 싸운다. 아래 표도 첫 줄의 문서에 있다.

| 값 | 기본 |
|---|---|
| 셈하는 간격 | 15초 |
| 허용 오차 | 10퍼센트. `behavior.scaleUp.tolerance`, `scaleDown.tolerance`로 HPA마다 바꾼다(1.37 정식) |
| 늘릴 때 | 기다리지 않는다. 15초마다 4개 또는 두 배 가운데 큰 쪽까지 |
| 줄일 때 | 지난 300초 동안의 권고 가운데 가장 큰 값을 따른다. 그 뒤로는 한 번에 끝까지 |
| 뜬 지 얼마 안 된 파드 | 처음 5분은 준비된 뒤의 CPU만 센다. 처음 30초 안의 준비 안 됨은 아직 뜨는 중으로 본다 |
| 지표가 없는 파드 | 늘릴 때는 0퍼센트, 줄일 때는 목표의 100퍼센트를 쓰는 것으로 친다 |

- 지표 서버가 있어야 한다. `metrics.k8s.io`가 1.37에서 `v1`로 정식이 됐지만 HPA는 아직 `v1beta1`을 쓴다. 지표 서버 0.9.2도 `v1beta1`을 내준다([실습]).
- `kubectl autoscale … --cpu-percent=60`은 폐기 예고가 나온다. `--cpu=60%`를 쓴다.
- 앱의 지표는 `custom.metrics.k8s.io`, 바깥 지표는 `external.metrics.k8s.io`로 받는다. 둘 다 어댑터를 따로 깔아야 한다(prometheus-adapter, KEDA). 지표 서버는 CPU와 메모리만 준다.
- 메모리로 늘리면 메모리를 잘 돌려주지 않는 앱(JVM)은 줄어들지 않기 쉽다.

[실습] 늘고 주는 모습(`hpa.yaml`: 요청 100m, 한도 300m, 목표 50퍼센트, 1~3개. `/burn?ms=20`을 1초에 12번, 70초 동안)
```text
02:17:57 부하 시작      cpu=6%    1개
02:18:14                cpu=49%   1개
02:18:23                cpu=237%  1개 → 3개   (26초 만에. 올림(1 × 237 ÷ 50) = 5인데 최대가 3)
02:19:07쯤 부하 끝
02:19:35                cpu=45%   3개         (올림(3 × 45 ÷ 50) = 3. 3개를 권한 마지막 때)
02:19:51                cpu=5%    3개         (권고는 1개지만 기다린다)
02:24:35                cpu=3%    3개 → 1개   (마지막 3개 권고에서 5분쯤 뒤. 한 번에 1개로)
```

- 상태의 말: `ScalingLimited=True TooManyReplicas`(최대에 닿음), `AbleToScale=True ScaleDownStabilized`(줄이려고 기다리는 중), 이벤트 `SuccessfulRescale: New size: 3; reason: cpu resource utilization (percentage of request) above target`, 줄 때는 `New size: 1; reason: All metrics below target`.
- 처음 30초쯤은 `cpu: <unknown>/50%`다. 계속 `<unknown>`이면 까닭을 본다. 요청이 없는 앱: `missing request for cpu in container farm-api of Pod noreq-…`.
- CPU 지표만으로 `minReplicas: 0`: `must specify at least one Object or External metric to support scaling to zero replicas`.
- 안 늘 때 보는 순서: `get hpa`의 TARGETS → `describe hpa`의 Conditions → `kubectl top pod` → 컨테이너의 요청 → 최대 복제본 → 새 파드가 Pending인지(26장, 30장).

- **살릴 것**: `4 × 80 ÷ 50 = 6.4 → 7`의 예, 늘리기는 빠르게 줄이기는 천천히(23:219).

### 2.14 30장 VPA, 노드 자동 확장, KEDA (옛 23의 3~5절)
| 옛 글 | 틀리거나 낡은 것 | 맞는 내용 | 근거 |
|---|---|---|---|
| 23:127 | `updateMode: "Auto"` | VPA 1.4부터 폐기 예고. 지금은 `Recreate`와 같다. `Off`, `Initial`, `Recreate`, `InPlaceOrRecreate`를 쓴다 | `D/concepts/workloads/autoscaling/vertical-pod-autoscale/` |
| 23:113, 23:131 | VPA는 파드를 다시 띄워야 한다 | `InPlaceOrRecreate`가 VPA 1.6에서 정식이 됐다. 제자리에서 바꿔 보고 안 되면(5분 넘게 자리가 없거나, 한 시간 넘게 안 끝나거나, QoS가 바뀌거나, 다시 시작하지 않는 컨테이너의 메모리 한도를 줄여야 할 때) 다시 띄운다. 쫓아내지 않는 `InPlace`는 1.7 알파 | `https://github.com/kubernetes/autoscaler/blob/vertical-pod-autoscaler-1.8.1/vertical-pod-autoscaler/docs/features.md` |
| 23:181~184 | KEDA 예제가 비밀번호를 그대로 적었다 | `hostFromEnv`나 `TriggerAuthentication`을 쓴다 | `https://keda.sh/docs/2.21/scalers/rabbitmq-queue/` |
| 23:166 | 0으로 줄이는 것은 KEDA만 된다 | 1.37부터 HPA도 된다(2.13). KEDA는 바깥 지표를 읽는 어댑터를 대신해 주고 0에서 1로 깨우는 일을 직접 한다 | |

| 도구 | 지금 판(2026-12) | 덧붙일 것 |
|---|---|---|
| VPA | 1.8.1(1.36~1.38용) | 권고, 갱신, 어드미션 세 부품. 같은 지표(CPU나 메모리)로 HPA와 함께 쓰지 않는다. `Off`로 권고만 받는 것부터 시작한다 |
| Cluster Autoscaler | 1.37.0. 쿠버네티스와 같은 판을 쓴다 | 핵심 코드가 `kubernetes-sigs/cluster-autoscaler`로 옮겨 가는 중이다. 10초마다 보고, 10분 동안 한가한(요청 합 50퍼센트 아래) 노드를 비운다(`https://github.com/kubernetes-sigs/cluster-autoscaler/blob/main/pkg/FAQ.md`) |
| Karpenter | 핵심 1.15.3, AWS 1.15.5 | 노드 그룹 없이 파드에 맞는 기계를 고른다. AWS와 Azure가 붙었다 |
| KEDA | 2.21.2. 시험한 쿠버네티스는 1.34~1.36(1.37은 표에 없다) | 30초마다 보고, 0으로 줄이기 전에 300초 기다린다. `minReplicaCount` 기본 0, 최대 100. 속에서 HPA를 만든다(`https://keda.sh/docs/2.21/reference/scaledobject-spec/`) |

- 줄이기가 어려운 까닭. Cluster Autoscaler는 빡빡한 PDB가 걸린 파드, 컨트롤러 없이 만든 파드, 로컬 저장소(hostPath, 메모리가 아닌 emptyDir)를 쓰는 파드, `cluster-autoscaler.kubernetes.io/safe-to-evict: "false"`가 붙은 파드가 있는 노드를 비우지 않는다. emptyDir만 써도 걸린다는 것을 모르는 사람이 많다(`--skip-nodes-with-local-storage` 기본 true).
- Karpenter: `consolidationPolicy`는 `WhenEmpty`, `Balanced`, `WhenEmptyOrUnderutilized`(기본, `consolidateAfter: 0s`). 노드 수명 `expireAfter` 기본 720시간. 한 번에 바꾸는 노드는 기본 10퍼센트. 수명이 다한 노드는 이 예산을 따르지 않는다. PDB와 `karpenter.sh/do-not-disrupt`를 지킨다(`https://karpenter.sh/docs/concepts/disruption/`).
- 노드 자동 확장도 사용량이 아니라 요청을 본다(`D/concepts/cluster-administration/node-autoscaling/`). 요청을 부풀리면 노드가 는다.

- **살릴 것**: 부하가 오르면 파드, 자리가 없으면 노드로 이어지는 그림(23:29~37), 함께 쓸 때의 표(23:203~205).

## 3. 흔히 잘못 알려진 것
1. "STATUS가 CrashLoopBackOff면 파드의 단계도 그것이다": phase는 Running이다. STATUS는 kubectl이 만들어 보이는 말이다(18장).
2. "readiness가 실패하면 파드가 다시 시작한다": 안 한다. liveness와 startup만 다시 시작한다(19장).
3. "liveness는 꼭 넣어야 한다": 앱이 고장 나면 스스로 죽는다면 필요 없다. 문서도 그렇게 적는다(19장).
4. "롤링 업데이트면 끊기지 않는다": 기본 설정으로는 끊겼다. readiness와 preStop이 있어야 한다(18장).
5. "preStop은 SIGTERM 뒤에 돈다", "유예 시간은 preStop이 끝난 뒤부터 센다": 둘 다 반대다(18장).
6. "컨피그맵을 고치면 앱이 저절로 바뀐다": 볼륨의 파일만, 그것도 1분쯤 뒤에 바뀐다. 앱이 다시 읽지 않으면 그대로다(21장).
7. "시크릿은 암호화돼 있다": base64다(21장).
8. "`envFrom`에서 점이나 숫자로 시작하는 키는 빠진다": 1.34부터 들어온다(21장).
9. "데몬셋은 스케줄러를 거치지 않는다": 1.12부터 기본 스케줄러가 놓는다(22장).
10. "스테이트풀셋을 쓰면 DB가 복제된다", "노드가 죽으면 알아서 옮겨진다": 둘 다 아니다(23장).
11. "크론잡이 100번 넘게 놓치면 영영 멈춘다": 경고만 남기고 최근 것 하나를 돌린다(24장).
12. "`Forbid`면 겹친 일정은 사라진다": 앞 잡이 끝나자마자 늦게 돈다(24장).
13. "노드가 한가하면 파드가 뜬다": 요청의 합으로 정한다(25, 26장).
14. "CPU 한도를 넘으면 죽는다": 느려질 뿐이다. 죽는 것은 메모리다(25장).
15. "Guaranteed는 절대 안 죽는다": 한도를 넘으면 죽고, 밀어내기는 QoS를 보지 않는다(25, 28장).
16. "안티어피니티를 required로 걸면 안전하다": 노드 수만큼 띄우면 롤아웃이 멈춘다(26장).
17. "PDB가 있으면 파드가 늘 그만큼 떠 있다": 축출 API만 막는다(28장).
18. "HPA는 한도 대비 사용률을 본다": 요청 대비다. 그래서 100퍼센트를 넘는다([실습] 237퍼센트, 29장).
19. "크기를 바꾸려면 파드를 다시 띄워야 한다": 1.35부터 제자리에서 된다(25, 30장).

## 4. 미확인과 불일치
불일치

| 무엇 | 한쪽 | 다른 쪽 | 쓸 답 |
|---|---|---|---|
| 압박 때 쫓겨나는 순서 | `D/concepts/workloads/pods/pod-qos/`: BestEffort, Burstable, Guaranteed 순 | `D/concepts/scheduling-eviction/node-pressure-eviction/`: kubelet은 QoS로 순서를 정하지 않는다 | 뒤쪽. QoS는 어림으로만 소개한다 |
| 준비 안 된 파드 | `D/concepts/workloads/pods/probes/`: 엔드포인트슬라이스에서 주소를 뺀다 | [실습]과 같은 문서의 쪽지: 남아 있고 `ready: false`가 된다 | 뒤쪽 |
| 스테이트풀셋 `maxUnavailable`의 백분율 | 스테이트풀셋 문서(1.37, 1.38): 올림 | 소스와 1.38 변경 기록(#142541): 내림, 적어도 1. API 설명이 틀렸다고 고쳤다 | 내림 |
| VPA의 제자리 바꾸기 | `D/concepts/workloads/autoscaling/`: 아직 안 된다 | VPA 문서와 `D/concepts/workloads/autoscaling/vertical-pod-autoscale/`: 된다 | 된다 |
| 1코어의 `cpu.weight` | 공식 블로그 본문: 102 | 같은 글의 공식과 [실습]: 100 | 100 |
| 파드 어피니티의 `matchLabelKeys` | 문서의 쪽지: 베타 | 소스: 1.33 정식 | 정식 |
| 디플로이먼트의 `podReplacementPolicy` | KEP-5882: 알파를 1.36으로 계획 | 1.37.0과 1.38.0의 소스: 없다 | 없다 |
| KEDA 2.21과 1.37 | 시험한 판은 1.34~1.36 | 1.37에서 안 된다는 말도 없다 | "시험한 범위 밖"이라고만 |

미확인

- 노드를 끄거나 끊어서 5분 뒤에 옮겨지는 모습, 스테이트풀셋 파드가 `Terminating`으로 남는 모습, `NoExecute`로 쫓겨나는 모습: 클러스터를 함께 쓰므로 돌려 보지 않았다. 문서와 소스로만 확인했다.
- 노드 압박 축출: 실습 클러스터에서 기준이 0이라 재현되지 않는다. 임시 저장소 한도를 넘기는 축출로 대신했다.
- `preStop`이 유예 시간을 넘길 때의 2초 연장, liveness 실패 때 preStop이 도는 것: 문서로만.
- VPA, Karpenter, Cluster Autoscaler, KEDA: 깔아 보지 않았다. 판은 저장소의 태그로, 동작은 공식 문서로 확인했다.
- 1.38에서 바뀐 것은 소스와 릴리스 글로만 확인했다. 옛 글의 `nginx:1.27`, `perl:5.34`, `prom/node-exporter:v1.8.0`은 받아 보지 않았다(문법만 확인).

## 5. 목차에 대한 의견
1. 18장이 가장 무겁다(단계, 다시 시작, 초기화와 사이드카, 끝내기, 요청 흘리지 않기). 500줄을 넘을 것 같으면 "요청을 흘리지 않고 끝내기"를 20장 앞으로 보내기보다, 상태 이름 표를 57장에 맡기고 18장에는 넷(Pending, ErrImagePull, CrashLoopBackOff, Completed)만 두는 편이 낫다. 롤링 업데이트로 재는 실험은 20장의 말(롤아웃)을 먼저 쓰게 되는데, 12장에서 이미 해 봤으므로 괜찮다.
2. 18장의 실험에는 readiness가 필요한데 19장에서 배운다. 18장에서는 "준비됐다고 알리는 장치(19장)"라고 한 문장으로 두고, 표의 세 줄 가운데 둘째 줄부터 켜 둔 채로 시작하는 편이 순서가 맞다. 프로브가 없는 줄(114건)은 19장이나 20장으로 옮길 수 있다.
3. 22장의 "컨트롤 플레인에도 띄우기"는 테인트를 27장보다 먼저 쓴다. 목차대로 예고 한 문장이면 된다.
4. 26장 5절(한 번 정하면 옮기지 않는다)과 27장 4절이 겹친다. 실험(한 노드를 막아 두고 셋을 띄운 뒤 풀어도 그대로. 2.10)은 26장 5절에 두는 것을 권한다. 고르게 펴기 규칙 없이도 보인다. 27장은 "줄일 때와 노드가 늘 때 다시 펴 주지 않는다"는 한 문장과 링크면 된다.
5. 27장에는 `nodeTaintsPolicy` 함정을 꼭 넣는다. 독자의 클러스터(12장)에서 그대로 겪는다. 존을 쓰는 예는 노드에 라벨을 붙이는 단계를 먼저 둔다(끝나면 뗀다).
6. 28장의 "노드가 힘들 때"는 독자의 클러스터에서 재현되지 않는다. 임시 저장소 한도 실험으로 보이고, 노드 압박은 표와 문장으로 쓴다. "시작하기 전에" 상자에 밝힌다.
7. 23장과 42장: 옛 32:150(오퍼레이터가 스테이트풀셋을 쓴다)은 틀렸으므로 42장도 되풀이하지 않게 한다. 23장의 `farm-db`는 `mountPath: /var/lib/postgresql`이다. 9장(컴포즈)과 62장도 같은 값이어야 한다.
8. 30장은 돌려 볼 것이 거의 없다. 제자리에서 크기 바꾸기는 25장 5절에서 이미 해 보므로, 30장 1절은 그 결과를 되살려 "이것을 자동으로 하는 것이 VPA"로 여는 편이 좋다.
