---
title: "파드를 단단하게"
description: "파드를 띄울 수 있다는 것만으로 노드의 파일이 지워지는 모습을 보고, 보안 문맥을 한 칸씩 켜며 무엇이 막히는지 확인한다. 잠그지 않은 파드는 네임스페이스에 들어오지 못하게 한다."
date: 2026-12-24
tags: [쿠버네티스, 보안, securityContext, seccomp, 파드보안]
prev: /study/kubernetes/44-service-accounts
next: /study/kubernetes/46-admission-policy
---

# 파드를 단단하게

## 면접 질문

::: details Q1. (기본) 컨테이너 안의 root는 노드의 root와 같은 사용자인가?
같은 사용자다. 커널은 사용자를 이름이 아니라 번호로 알아보고, 따로 설정하지 않으면 컨테이너의 0번을 노드의 0번으로 친다. 다만 할 수 있는 일은 적다. 보이는 폴더가 다르고, root의 권한 41조각 가운데 14조각만 받는다. 그래서 평소에는 갇혀 있지만 노드의 폴더를 붙이거나 커널에 구멍이 나서 벽이 뚫리면 노드의 root로 행세한다. 앱을 root가 아닌 번호로 돌리는 까닭이 이것이다.
:::

::: details Q2. (기본) 앱을 단단하게 띄우려면 파드의 매니페스트에 무엇을 적는가?
`securityContext`에 다섯 가지를 적는다. root로 뜨지 못하게 하는 `runAsNonRoot: true`, 권한 조각을 모두 버리는 `capabilities.drop: [ALL]`, 도는 중에 권한을 늘리지 못하게 하는 `allowPrivilegeEscalation: false`, 커널에 할 수 있는 부탁을 줄이는 `seccompProfile`의 `RuntimeDefault`, 이미지의 파일을 고치지 못하게 하는 `readOnlyRootFilesystem: true`다. 앞의 넷은 파드 보안 표준의 `restricted`가 요구하는 것이고, 마지막은 요구하지 않지만 함께 켜 둔다. 앱이 파일을 적어야 하는 폴더에는 `emptyDir`를 붙여 준다.
:::

::: details Q3. (기본) 파드 보안 표준의 세 단계는 무엇이고, 네임스페이스에는 어떻게 거는가?
`privileged`는 아무것도 막지 않고, `baseline`은 노드로 가는 뻔한 길을 막고, `restricted`는 권한을 스스로 내려놓은 파드만 받는다. 네임스페이스에 `pod-security.kubernetes.io/enforce` 같은 라벨을 붙이면 걸린다. `enforce`는 거절하고, `warn`은 경고만 하고, `audit`은 감사 로그에 남긴다. 라벨이 없는 네임스페이스는 `privileged`와 같다. 돌고 있는 앱이 있으면 `--dry-run=server`로 무엇이 걸릴지 먼저 보고 고친 다음 `enforce`를 건다.
:::

::: details Q4. (심화) 네임스페이스에 `restricted`를 건 뒤로 배포 명령은 성공하는데 파드가 하나도 뜨지 않는다. 까닭은 무엇인가?
`enforce`가 막는 것은 디플로이먼트가 아니라 파드이기 때문이다. 디플로이먼트를 만들 때는 경고만 나오고 저장된다. 그 뒤 레플리카셋 컨트롤러가 파드를 만들려다 거절당한다. 거절된 까닭은 레플리카셋의 이벤트에 `violates PodSecurity`로 남는다. 반대로 라벨을 걸기 전부터 돌던 파드는 쫓겨나지 않고, 다음에 새로 뜰 때 걸린다. 그래서 문제가 라벨을 건 날이 아니라 며칠 뒤 배포나 노드 점검 때 드러나기도 한다.
:::

::: details Q5. (심화) seccomp는 무엇이고, 같은 이미지를 도커로 띄울 때와 쿠버네티스로 띄울 때 무엇이 다른가?
컨테이너가 커널에 할 수 있는 부탁, 곧 시스템 콜의 종류를 줄이는 거름망이다. 도커는 기본 목록을 저절로 켜지만 쿠버네티스는 적지 않으면 끈 채로 띄운다. 그래서 도커에서 막히던 시스템 콜이 클러스터에서는 통한다. 파드에 `seccompProfile`의 `type: RuntimeDefault`를 적으면 도커와 비슷한 목록이 걸린다. 노드의 kubelet에 `seccompDefault: true`를 켜서 적지 않은 파드에도 걸리게 할 수도 있다.
:::

::: info 학습 목표
- 컨테이너의 root가 노드의 파일에 손댈 수 있는 까닭을 설명할 수 있다.
- 보안 문맥을 한 칸씩 켜고, 프로세스의 상태를 읽어 정말 걸렸는지 확인할 수 있다.
- 잠근 뒤에 뜨지 않는 앱을 로그와 이벤트로 진단해 고칠 수 있다.
- 네임스페이스에 파드 보안 표준을 걸기 전에 무엇이 걸릴지 미리 보고, 순서대로 올릴 수 있다.
- 사용자 네임스페이스가 필요한 때와 쓸 수 있는 조건을 설명할 수 있다.
:::

::: tip 시작하기 전에
[44장](/study/kubernetes/44-service-accounts)까지 쓰던 `farm-api.yaml`, `farm-web.yaml`과 [23장](/study/kubernetes/23-statefulset)의 `farm-db.yaml`을 쓴다. AppArmor와 사용자 네임스페이스를 켠 파드는 노드가 컨테이너인 kind에서 뜨지 않는다. 그 자리는 도커와 노드 안에서 원리만 확인한다.
:::

월요일 아침, `saessak-worker`의 디스크가 찼다는 알림이 왔다. 소라가 들여다보니 벌써 정리되어 있었다. 개발자가 손을 썼다고 했다. 개발자에게는 노드에 들어갈 권한이 없으니, 노드의 로그 폴더를 붙인 디플로이먼트를 하나 띄워 오래된 로그를 지우게 한 것이다.

고마운 일이었지만 소라는 마음이 놓이지 않았다. 43장에서 개발자에게 준 것은 `farm` 네임스페이스에 디플로이먼트를 만드는 권한이었다. 노드의 파일을 지우라고 준 적은 없다. 그런데 파드를 띄울 수 있다는 것만으로 그 일이 되었다. 지워진 것이 로그라서 다행이었을 뿐이다.

## 1. 컨테이너의 root는 누구인가

같은 일을 작게 다시 해 보자. 진짜 로그 대신 연습용 폴더를 노드에 하나 만들고, 주인인 root만 읽고 쓸 수 있는 파일을 넣어 둔다.

```bash
docker exec saessak-worker sh -c 'mkdir -p /var/log/farm; echo old > /var/log/farm/old.log; chmod 600 /var/log/farm/old.log; ls -ln /var/log/farm'
```

```text
total 4
-rw------- 1 0 0 4 Dec 28 13:04 old.log
```

`ls`에 `-n`을 주면 주인을 이름 대신 번호로 보여 준다. 가운데의 `0 0`이 주인과 그룹이고, 0번은 root다. 이제 이 폴더를 붙인 파드를 띄운다.

```yaml
# log-cleaner.yaml
apiVersion: v1
kind: Pod
metadata:
  name: log-cleaner
spec:
  nodeName: saessak-worker        # 실험이라 노드를 콕 집는다
  containers:
    - name: sh
      image: busybox:1.37
      command: [sleep, infinity]
      volumeMounts:
        - name: node-log
          mountPath: /node-log
  volumes:
    - name: node-log
      hostPath:                   # 노드의 폴더를 그대로 붙인다
        path: /var/log/farm
```

```bash
kubectl apply -f log-cleaner.yaml
kubectl wait --for=condition=Ready pod/log-cleaner
kubectl exec log-cleaner -- id
kubectl exec log-cleaner -- rm /node-log/old.log
kubectl exec log-cleaner -- touch /node-log/memo.txt
docker exec saessak-worker ls -ln /var/log/farm
```

```text
pod/log-cleaner created
pod/log-cleaner condition met

uid=0(root) gid=0(root) groups=0(root),10(wheel)

total 0
-rw-r--r-- 1 0 0 0 Dec 28 13:04 memo.txt
```

파드 안에서 지운 파일이 노드에서 사라졌고, 파드 안에서 만든 파일이 노드에 root의 것으로 놓였다. 커널은 사용자를 이름이 아니라 번호로 알아본다. [3장](/study/kubernetes/03-namespaces-cgroups)에서 본 대로 컨테이너의 0번은 서버의 0번과 같은 번호이므로, 커널에게 이 파드의 root는 노드의 root다.

평소에 이 사실이 드러나지 않는 것은 컨테이너에게 노드의 파일이 보이지 않아서다. `hostPath`는 그 벽에 문을 하나 낸 셈이다. 문을 내지 않아도 안심할 수는 없다. 커널이나 컨테이너 런타임에 구멍이 나서 안의 프로세스가 벽을 넘는 날, 밖에 나온 것은 여전히 0번이다.

![0번으로 도는 파드는 노드의 root 파일을 지우고, 10001번으로 도는 파드는 거절당하는 모습](/images/study-kubernetes/45-same-number-light.png)
![0번으로 도는 파드는 노드의 root 파일을 지우고, 10001번으로 도는 파드는 거절당하는 모습](/images/study-kubernetes/45-same-number-dark.png)

그러니 가장 먼저 바꿀 것은 번호다. 오른쪽처럼 10001번으로 돌면 같은 폴더를 붙여 놓아도 커널이 남으로 보고 막는다.

## 2. 한 칸씩 잠그기

막고 난 뒤 달라진 것을 알아보려면 지금 모습을 적어 두어야 한다. 프로세스가 쥔 권한은 `/proc/1/status`에 있다.

```bash
kubectl exec log-cleaner -- grep -E 'Uid|Cap(Eff|Bnd)|NoNewPrivs|Seccomp:' /proc/1/status
```

```text
Uid:	0	0	0	0
CapEff:	00000000a80425fb
CapBnd:	00000000a80425fb
NoNewPrivs:	0
Seccomp:	0
```

아무것도 적지 않은 파드의 모습이다. `Uid`는 사용자의 번호다. 나머지 줄은 하나씩 잠그면서 읽는다. 잠그는 칸은 매니페스트의 `securityContext`에 모여 있고, 우리말로는 **보안 문맥**이라고 부른다. `log-cleaner.yaml`의 `command`와 `volumeMounts` 사이에 두 줄을 넣는다.

```yaml
      securityContext:
        runAsUser: 10001          # 이 번호로 돌린다
```

보안 문맥은 떠 있는 파드에서 고칠 수 없으므로 지우고 다시 띄운다.

```bash
kubectl delete pod log-cleaner --now
kubectl apply -f log-cleaner.yaml
kubectl wait --for=condition=Ready pod/log-cleaner
kubectl exec log-cleaner -- rm /node-log/memo.txt
```

```text
…
rm: can't remove '/node-log/memo.txt': Permission denied
command terminated with exit code 1
```

폴더는 그대로 붙어 있는데 이제 지우지 못한다. 상태를 다시 읽어 보면 `Uid`만 바뀐 것이 아니라 `CapEff`도 `0000000000000000`이 되어 있다. 3장에서 root의 힘은 41조각으로 나뉘어 있고 컨테이너는 그 가운데 14조각만 받는다고 했다. `CapEff`가 지금 손에 쥔 조각을 비트로 적은 것이고, root가 아니게 되면서 모두 내려놓았다.

그런데 `CapBnd`에는 아직 `a80425fb`가 남아 있다. 지금은 없어도 얻을 수는 있는 조각이다. 다시 얻는 길도 정말 있다. farm-db의 이미지에 든 `su`를 `ls -l`로 보면 권한이 `-rwsr-xr-x`다. 네 번째 글자 `s`는 누가 실행하든 파일의 주인인 root로 돈다는 표시다. 이런 프로그램에 구멍이 있으면 10001번으로 돌던 앱이 도로 root가 된다. 그래서 세 가지를 함께 잠근다. `runAsUser` 아래에 이어 적는다.

```yaml
        capabilities:
          drop: [ALL]                     # 권한 조각을 모두 버린다
        allowPrivilegeEscalation: false   # 도는 중에 권한을 늘리지 못한다
        readOnlyRootFilesystem: true      # 이미지의 파일을 고치지 못한다
```

앞에서처럼 지우고 다시 띄운 다음, 상태를 읽고 파일도 하나 적어 본다.

```bash
kubectl exec log-cleaner -- grep -E 'Uid|Cap(Eff|Bnd)|NoNewPrivs|Seccomp:' /proc/1/status
kubectl exec log-cleaner -- touch /tmp/x
```

```text
Uid:	10001	10001	10001	10001
CapEff:	0000000000000000
CapBnd:	0000000000000000
NoNewPrivs:	1
Seccomp:	0

touch: /tmp/x: Read-only file system
command terminated with exit code 1
```

`CapBnd`까지 0이 되어 얻을 수 있는 조각이 없어졌고, `NoNewPrivs`가 1이라 `su` 같은 프로그램을 실행해도 힘이 늘지 않는다. 누구나 쓸 수 있던 `/tmp`도 읽기 전용이 되었다. 앱에 구멍이 나더라도 도구를 내려받아 둘 자리가 줄어든다. 아직 0으로 남은 `Seccomp`는 4절에서 켠다.

### 우리 앱에 적기

연습이 끝났으니 farm-api에 옮긴다. 보안 문맥을 적는 자리는 둘이다. 파드에 적으면 그 안의 컨테이너에 모두 듣고, 권한 조각처럼 컨테이너에만 적을 수 있는 칸도 있다. 양쪽에 같은 칸을 적으면 [컨테이너의 것이 이긴다](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/#set-the-security-context-for-a-container).

```yaml
    spec:
      automountServiceAccountToken: false
      securityContext:                      # 파드에
        runAsNonRoot: true                  # root면 띄우지 않는다
      containers:
        - name: api
          image: farm-api:2.0
          securityContext:                  # 컨테이너에
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: [ALL]
          # …
```

`runAsUser` 대신 `runAsNonRoot`를 적었다. 앞의 것은 번호를 정하는 칸이고 뒤의 것은 확인하는 칸이다. farm-api의 이미지에는 [6장](/study/kubernetes/06-small-safe-images)에서 `USER 10001`을 적어 두었으니 번호는 정할 것이 없다. 누가 이미지를 고치다 그 줄을 빠뜨리면 뜨지 않게만 하면 된다.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- wget -qO- http://farm-api
```

```text
…
deployment "farm-api" successfully rolled out

{"message": "새싹농장에 오신 것을 환영합니다", "version": "2.0", "pod": "farm-api-786f4b77dd-bqxh2"}
```

농장주에게는 달라진 것이 없다. 같은 줄을 `farm-web.yaml`에도 넣으면 이번에는 새 파드가 `CreateContainerConfigError`에 걸린다. 이벤트에는 `container has runAsNonRoot and image will run as root`라고 적혀 있다. farm-web의 바탕인 nginx 이미지에는 `USER`가 없어 root로 뜨려 했고, `runAsNonRoot`가 제 일을 한 것이다. 이 이미지에는 `nginx`라는 101번 사용자가 들어 있다. `runAsNonRoot` 아래에 `runAsUser: 101`을 더해 다시 넣어 본다.

```bash
kubectl apply -f farm-web.yaml
kubectl get pods -l app=farm-web
kubectl logs -l app=farm-web --tail=1
```

```text
…
NAME                        READY   STATUS   RESTARTS     AGE
farm-web-698c596ddd-j4k48   0/1     Error    1 (6s ago)   7s
farm-web-698c596ddd-rlfl6   0/1     Error    1 (6s ago)   6s

nginx: [emerg] mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)
…
```

로그가 까닭을 말해 준다. nginx는 뜰 때 `/var/cache/nginx`에 임시 폴더를 만들고 `/run`에 제 프로세스 번호를 적는데, 읽기 전용이라 둘 다 막혔다. 필요한 폴더에만 빈 볼륨을 붙여 주면 된다.

더 놀라운 것은 위의 목록이다. 잘 돌던 옛 파드 둘까지 사라졌다. farm-web에는 readiness 프로브가 없어서, 떴다가 곧바로 죽는 파드도 잠깐은 준비된 것으로 쳤기 때문이다([19장](/study/kubernetes/19-probes)). 운영이었다면 화면이 끊겼을 것이다. 볼륨과 함께 프로브도 이참에 적는다.

```yaml
          readinessProbe:
            httpGet:
              path: /
              port: 80
            periodSeconds: 3
          volumeMounts:
            - name: conf
              mountPath: /etc/nginx/conf.d
            - name: cache                   # nginx가 쓰는 두 곳만 연다
              mountPath: /var/cache/nginx
            - name: run
              mountPath: /run
      volumes:
        - name: cache
          emptyDir: {}
        - name: run
          emptyDir: {}
        # … conf는 그대로
```

```bash
kubectl apply -f farm-web.yaml
kubectl rollout status deployment/farm-web
kubectl exec deployment/farm-web -- wget -qO- http://127.0.0.1/api/fields
```

```text
…
deployment "farm-web" successfully rolled out

[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]
```

101번 사용자가 권한 조각 하나 없이 80번 포트에서 답하고 있다. 1024보다 작은 포트는 root만 연다고 배웠다면 이상해 보일 것이다. 6장에서 본 도커처럼 containerd도 [2.0부터](https://github.com/containerd/containerd/blob/main/docs/containerd-2.0.md) 컨테이너 안에서는 이 제한을 풀어 둔다. `NET_BIND_SERVICE`라는 조각을 되돌려 주라는 옛 조언은 이제 따르지 않아도 된다.

### root의 파일을 읽어야 할 때

번호를 바꾸면 읽지 못하는 파일도 생긴다. [21장](/study/kubernetes/21-configmap-secret)에서 시크릿을 파일로 붙이는 법을 보았는데, 그 파일의 주인은 root다. 기본은 아무나 읽을 수 있는 권한이라 문제가 없다. 하지만 비밀값이니 주인만 읽게 조이면 앱도 못 읽는다.

```yaml
      volumes:
        - name: secret
          secret:
            secretName: farm-db
            defaultMode: 0400       # 주인만 읽는다
```

10001번으로 도는 `log-cleaner`에 이어서 해 볼 수 있다. `log-cleaner.yaml`의 `volumes`에 이 볼륨을 더하고, `volumeMounts`에 `name: secret`과 `mountPath: /secret`을 적어 다시 띄운다. 그 안에서 비밀번호를 읽어 보면 `Permission denied`가 나온다. 이럴 때 쓰는 칸이 `fsGroup`이다. 볼륨에 든 파일의 그룹을 이 번호로 바꾸고, 파드의 프로세스도 그 그룹에 넣는다. 파드의 `securityContext`에 `fsGroup: 10001`을 더하기 전과 뒤에 `ls -lnL`로 본 파일은 이렇게 다르다.

```text
-r--------    1 0        0               16 Dec 28 13:05 /secret/password

-r--r-----    1 0        10001           16 Dec 28 13:05 /secret/password
```

주인은 그대로 root인데 그룹이 10001이 되고, 그룹에 읽기가 열렸다. 앱은 읽을 수 있고 고칠 수는 없다. [40장](/study/kubernetes/40-pv-pvc)에서 새 디스크에 앱이 쓰지 못할 때 적은 것도 이 칸이다.

## 3. 잠그지 않은 파드는 들이지 않기

앱 둘은 잠갔지만 월요일의 일은 막지 못한다. 급한 사람이 잠깐 띄우는 파드에 보안 문맥을 꼼꼼히 적을 리 없고, 적지 않으면 root로 뜬다. 소라는 규칙을 적어 붙이는 대신, 규칙을 어긴 파드가 `farm`에 들어오지 못하게 하기로 했다.

무엇을 규칙으로 삼을지는 이미 정해진 것이 있다. 쿠버네티스는 파드를 얼마나 조일지를 [세 단계로](https://kubernetes.io/docs/concepts/security/pod-security-standards/) 나눠 두었고, 이것을 **파드 보안 표준**(Pod Security Standards)이라고 한다. 네임스페이스의 라벨을 보고 표준을 거는 것은 API 서버에 들어 있는 [파드 시큐리티 어드미션](https://kubernetes.io/docs/concepts/security/pod-security-admission/)(Pod Security Admission)이다. 옛 글에 나오는 PodSecurityPolicy가 하던 일을 물려받았고, 그것은 1.25에서 없어졌다.

| 단계 | 막는 것 | 어울리는 곳 |
|---|---|---|
| `privileged` | 없다 | 노드를 다루는 부품 |
| `baseline` | 노드로 가는 뻔한 길 | 당장 고치기 어려운 앱 |
| `restricted` | 스스로 잠그지 않은 파드 | 우리가 만드는 앱 |

`baseline`은 위험한 것을 일부러 적은 파드를 막는다. [39장](/study/kubernetes/39-k8s-volumes)에서 이 라벨로 `hostPath`를 막아 보았는데, 노드로 가는 다른 길도 함께 닫힌다. 노드의 네트워크를 그대로 쓰는 `hostNetwork`와 노드의 포트를 차지하는 `hostPort`, 노드의 프로세스가 보이는 `hostPID`, 3장의 `--privileged`에 해당하는 `privileged: true`가 그렇다. 14조각에 없던 권한 조각을 더하는 것도 막힌다. [38장](/study/kubernetes/38-network-policy)에서 `hostNetwork`인 파드가 네트워크 폴리시를 지나간 틈도 여기서 메워진다. 그런 파드는 `host namespaces (hostNetwork=true)`라는 까닭과 함께 거절당한다.

`restricted`는 한 걸음 더 가서 아무것도 적지 않은 파드까지 막는다. 2절에서 적은 `runAsNonRoot: true`, `drop: [ALL]`, `allowPrivilegeEscalation: false`에 `seccompProfile`까지 모두 적혀 있어야 통과한다. `readOnlyRootFilesystem`은 요구하지 않는다.

단계는 네임스페이스에 라벨로 건다. 라벨이 없으면 [`privileged`로 치므로](https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-admission-controller/) 지금까지 `farm`에서는 아무것도 막히지 않았다. 그런데 이미 앱이 돌고 있는 방에 덜컥 걸기는 겁난다. `--dry-run=server`를 붙이면 바꾸지는 않고, 지금 도는 파드 가운데 무엇이 걸릴지 알려 준다.

```bash
kubectl label --dry-run=server namespace farm pod-security.kubernetes.io/enforce=restricted
```

```text
namespace/farm labeled (server dry run)
Warning: existing pods in namespace "farm" violate the new PodSecurity enforce level "restricted:latest"
Warning: farm-api-786f4b77dd-bqxh2 (and 4 other pods): seccompProfile
Warning: farm-db-0: allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
Warning: log-cleaner: restricted volume types, runAsNonRoot != true, seccompProfile
```

쌍점 뒤가 저마다 고칠 목록이다. farm-api와 farm-web은 `seccompProfile` 하나만 남았고, 손대지 않은 farm-db는 넷이 모두 걸렸다. `log-cleaner`에는 붙이면 안 되는 볼륨이 있다고 한다. `runAsUser: 10001`로 이미 root가 아닌데도 `runAsNonRoot`에 걸린 것이 눈에 띈다. 표준은 번호를 짐작하지 않고 그 줄이 적혀 있는지를 본다.

세 앱을 마저 고치자. farm-api와 farm-web에는 `runAsNonRoot` 아래에 두 줄을 더한다. 무엇을 하는 줄인지는 4절에서 확인한다.

```yaml
        seccompProfile:
          type: RuntimeDefault
```

`farm-db.yaml`에는 처음부터 적는다. PostgreSQL의 공식 이미지는 root로 떠서 준비를 마친 다음 999번으로 바꾸는데, 처음부터 999번으로 띄워도 잘 돈다.

```yaml
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 999              # 이미지 안의 postgres 사용자
        runAsGroup: 999
        fsGroup: 999                # 새 디스크에도 쓸 수 있게
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: db
          image: postgres:18
          securityContext:
            allowPrivilegeEscalation: false
            capabilities:
              drop: [ALL]
          # …
```

사용자와 함께 그룹까지 적은 것은 파드가 이미지에 적힌 그룹을 따르지 않기 때문이다. `USER 10001:10001`로 구운 이미지도 파드로 띄우면 그룹은 0번이다. `runAsGroup`은 `runAsUser`와 짝으로 적는다. 혼자 적으면 파드가 뜨지 않는다.

```bash
kubectl apply -f farm-api.yaml -f farm-web.yaml -f farm-db.yaml
kubectl rollout status statefulset/farm-db
kubectl exec deployment/farm-api -- wget -qO- http://farm-api/worklogs
```

```text
…
partitioned roll out complete: 1 new pods have been updated...

[{"id": 1, "body": "비료"}]
```

전에 적어 둔 작업 기록도 그대로 읽힌다. 고칠 것을 다 고쳤으니 이번에는 진짜로 건다. 그리고 떠 있던 `log-cleaner`가 어떻게 되는지 본 다음, 지웠다가 다시 넣어 본다.

```bash
kubectl label namespace farm pod-security.kubernetes.io/enforce=restricted
kubectl get pod log-cleaner
kubectl delete pod log-cleaner --now
kubectl apply -f log-cleaner.yaml
```

```text
namespace/farm labeled
…

NAME          READY   STATUS    RESTARTS   AGE
log-cleaner   1/1     Running   0          87s

pod "log-cleaner" deleted from farm namespace

Error from server (Forbidden): error when creating "log-cleaner.yaml": pods "log-cleaner" is forbidden: violates PodSecurity "restricted:latest": restricted volume types (volume "node-log" uses restricted volume type "hostPath"), runAsNonRoot != true (…), seccompProfile (…)
```

라벨을 걸어도 돌고 있던 파드는 쫓겨나지 않는다. 이 문은 파드가 들어올 때만 보기 때문이고, 그래서 다시 넣을 때에야 걸렸다. 거절한 까닭의 첫머리에 `hostPath`가 있다. 덜어 낸 괄호 안에는 어느 컨테이너에 무엇을 적으면 되는지까지 나온다.

### 배포는 되는데 파드가 없다

파드를 바로 만들면 이렇게 분명하게 거절당한다. 월요일의 개발자처럼 디플로이먼트로 띄우면 모습이 다르다.

```bash
kubectl create deployment box --image=busybox:1.37 -- sleep infinity
kubectl get deployment box
```

```text
Warning: would violate PodSecurity "restricted:latest": allowPrivilegeEscalation != false (…), unrestricted capabilities (…), runAsNonRoot != true (…), seccompProfile (…)
deployment.apps/box created

NAME   READY   UP-TO-DATE   AVAILABLE   AGE
box    0/1     0            0           4s
```

만들어졌다고 하는데 파드는 하나도 없다. 위의 경고를 지나쳤다면, 특히 배포를 사람이 아니라 도구가 했다면 어디가 잘못됐는지 찾기 어렵다. `kubectl get pods`에는 아예 나오지 않으니 볼 파드도 없다.

![디플로이먼트는 경고와 함께 만들어지고, 레플리카셋 컨트롤러가 파드를 만들려다 거절당해 이벤트를 남기는 순서](/images/study-kubernetes/45-quiet-reject-light.png)
![디플로이먼트는 경고와 함께 만들어지고, 레플리카셋 컨트롤러가 파드를 만들려다 거절당해 이벤트를 남기는 순서](/images/study-kubernetes/45-quiet-reject-dark.png)

거절당한 것은 3번의 파드이고, 그 요청을 보낸 것은 개발자가 아니라 레플리카셋 컨트롤러다. 답도 컨트롤러가 받았으니 까닭은 컨트롤러가 남긴 이벤트에 있다. `kubectl describe replicaset -l app=box`를 치면 맨 아래에 나온다.

```text
  Warning  FailedCreate  3s    replicaset-controller  Error creating: pods "box-866c6dd66d-q5hkm" is forbidden: violates PodSecurity "restricted:latest": …
```

디플로이먼트가 `0/1`인데 파드가 보이지 않으면 레플리카셋의 이벤트부터 본다. 새 앱만 겪는 일도 아니다. 라벨을 걸기 전부터 돌던 앱은 멀쩡하다가, 며칠 뒤 새 판을 올리거나 노드를 비워 파드가 새로 뜰 때 막힌다. 라벨을 걸기 전에 `--dry-run=server`로 보고 고쳐야 하는 까닭이다.

### 경고부터 켜고, 라벨은 운영 담당만

앱이 많아 한꺼번에 고치기 어려우면 막지 말고 알리기부터 한다. 라벨의 끝을 `enforce` 대신 `warn`으로 적으면 어긋난 것을 넣을 때마다 경고만 나오고, `audit`으로 적으면 [감사 로그](/study/kubernetes/47-supply-chain-secrets)에 남는다. 경고가 잦아들면 `enforce`로 올린다. 단계도 따로 정할 수 있어서, `enforce`는 `baseline`에 두고 `warn`은 `restricted`에 두는 식으로 한 걸음씩 조이기도 한다. 새싹농장 이야기로 이 순서를 밟는 모습은 [보안 스터디 16장](/study/security/16-container-kubernetes)에 있다.

`log-cleaner`처럼 노드를 정말 다뤄야 하는 파드도 있다. [22장](/study/kubernetes/22-daemonset)의 로그 수집기가 그랬다. 이런 것 때문에 `farm`의 단계를 낮추지 않고, 라벨을 `privileged`로 둔 네임스페이스를 따로 만들어 모은다. 거기에 파드를 만들 수 있는 사람은 노드의 root나 마찬가지이니 권한도 따로 준다.

규칙을 건 라벨을 개발자가 뗄 수 있다면 소용이 없다. 43장처럼 `--as=dev --as-group=farm-developers`를 붙여 떼어 보면 `User "dev" cannot get resource "namespaces"`로 막힌다. 네임스페이스를 고칠 권한을 준 적이 없기 때문이다. 이제 디스크가 차면 개발자는 소라를 부른다.

운영 클러스터의 네임스페이스에는 이 라벨을 매니페스트에 적어 두고 늘 켠다. [62장](/study/kubernetes/62-capstone)의 `farm`은 처음부터 그렇게 만든다. 연습용 클러스터에서는 떼어 두자. 앞으로도 시험 삼아 파드를 띄울 일이 많은데 그때마다 걸리기 때문이다. 라벨 이름 끝에 `-`를 붙이면 떼라는 뜻이다. 앱에 적은 보안 문맥은 남겨 둔다.

```bash
kubectl delete deployment box
kubectl label namespace farm pod-security.kubernetes.io/enforce-
```

## 4. 커널에 할 수 있는 부탁 줄이기

표준이 요구해서 적기는 했지만 `seccompProfile`이 무엇을 하는지는 아직 보지 않았다. 프로그램은 파일을 열거나 네트워크로 보내는 일을 스스로 하지 못하고 커널에 부탁한다. 이 부탁이 **시스템 콜**(system call)이고 리눅스에는 300가지가 넘게 있다. 웹 앱이 쓰는 것은 그 일부인데, 나머지도 모두 부를 수 있다. 커널의 구멍은 거의 쓰이지 않는 시스템 콜에서도 나온다.

쓸 일이 없는 부탁을 문 앞에서 돌려보내는 거름망이 3장에서 이름만 본 **seccomp**다. 같은 이미지를 도커와 쿠버네티스에서 띄워 견주어 본다. 거름망이 있는지 읽은 다음, 3장에서 본 리눅스 네임스페이스를 새로 만드는 `unshare`를 불러 본다. 앱이 쓸 일은 없는 명령이다. 라벨을 떼었으니 `log-cleaner.yaml`도 다시 뜬다.

```bash
kubectl apply -f log-cleaner.yaml
kubectl wait --for=condition=Ready pod/log-cleaner
docker run --rm --user 10001 busybox:1.37 sh -c 'grep Seccomp: /proc/1/status; unshare -U id'
kubectl exec log-cleaner -- sh -c 'grep Seccomp: /proc/1/status; unshare -U id; unshare -U grep CapBnd /proc/self/status'
```

```text
…
Seccomp:	2
unshare: unshare(0x10000000): Operation not permitted

Seccomp:	0
uid=65534(nobody) gid=65534(nobody) groups=65534(nobody)
CapBnd:	000001ffffffffff
```

2는 거름망이 걸렸다는 뜻이고 0은 없다는 뜻이다. 도커는 [기본으로 켜 주지만](https://docs.docker.com/engine/security/seccomp/) 쿠버네티스는 [적지 않으면 켜지 않는다](https://kubernetes.io/docs/reference/node/seccomp/). 그래서 도커에서 막힌 일이 파드에서는 되었다.

마지막 줄은 더 뜻밖이다. 2절에서 0으로 만든 `CapBnd`가 41조각을 모두 채운 값으로 돌아왔다. 새 네임스페이스 안에서만 통하는 힘이라 노드의 파일을 지울 수는 없다. 그래도 평소에는 닿지 못하던 커널의 코드까지 두드려 볼 수 있게 되므로, 도커의 기본 목록은 이 부탁을 받지 않는다. 권한 조각을 버린 것만으로는 모자라고 거름망이 함께 있어야 한다는 말이다.

`log-cleaner.yaml`의 `readOnlyRootFilesystem` 아래에 `seccompProfile` 두 줄을 넣고 지웠다가 다시 띄우면, `Seccomp:`가 2로 바뀌고 `unshare`도 도커에서처럼 `Operation not permitted`로 막힌다.

`RuntimeDefault`는 컨테이너 런타임이 갖고 있는 기본 목록을 쓰라는 뜻이다. 보통의 앱은 이것으로 충분하고, 켰다고 멈추는 일도 드물다. 앱이 쓰는 것만 골라 적은 목록을 노드에 두고 `Localhost`로 가리킬 수도 있지만, 라이브러리를 올릴 때마다 목록도 손봐야 하니 꼭 필요한 곳에만 쓴다.

파드마다 적는 것이 미덥지 않으면 노드 쪽에서 켠다. kubelet의 설정에 `seccompDefault: true`를 적으면 적지 않은 파드에도 `RuntimeDefault`가 [걸린다](https://kubernetes.io/docs/tutorials/security/seccomp/#enable-the-use-of-runtimedefault-as-the-default-seccomp-profile-for-all-workloads). 노드에 손댈 수 없는 관리형 클러스터라면 들어오는 파드에 이 두 줄을 채워 넣는 방법이 있는데, 다음 장에서 만들어 본다.

### 파일을 가려 주는 AppArmor

거름망은 부탁의 종류만 본다. 파일을 여는 부탁은 받아 줄 수밖에 없으니 어느 파일인지는 다른 장치가 봐야 한다. **AppArmor**가 그 일을 하는 리눅스의 보안 기능이다. 컨테이너마다 건드려도 되는 파일과 안 되는 파일을 적은 프로필을 걸어 둔다.

![앱의 시스템 콜이 seccomp, 사용자 번호와 권한 조각, AppArmor를 차례로 지나 커널이 실행하는 모습](/images/study-kubernetes/45-syscall-gates-light.png)
![앱의 시스템 콜이 seccomp, 사용자 번호와 권한 조각, AppArmor를 차례로 지나 커널이 실행하는 모습](/images/study-kubernetes/45-syscall-gates-dark.png)

셋이 묻는 것이 다르므로 하나가 뚫려도 다음 것이 남는다. AppArmor가 켜진 리눅스에서 `docker run --rm busybox:1.37 cat /proc/1/attr/current`를 치면 걸린 프로필의 이름이 `docker-default (enforce)`라고 나온다.

쿠버네티스에서도 이것은 저절로 걸린다. AppArmor를 지원하는 노드라면 적지 않아도 [런타임의 기본 프로필](https://kubernetes.io/docs/concepts/security/pod-security-standards/#baseline)이 붙으므로 대개 할 일이 없다. 직접 고르려면 `securityContext`의 `appArmorProfile`에 적는다. 조심할 것은 지원하지 않는 노드다. 기능이 없으면 그냥 띄우는 것이 아니라 파드를 거절한다. kind에서 적어 보니 `STATUS`가 `AppArmor`인 채로 끝났고, 까닭은 `Cannot enforce AppArmor: AppArmor is not enabled on the host`였다.

우분투와 데비안 계열의 노드는 AppArmor를, 레드햇 계열은 같은 일을 하는 SELinux를 쓴다. 노드의 종류를 섞어 쓴다면 이 칸은 비워 두는 편이 낫다.

## 5. 꼭 root여야 한다면

모든 이미지가 farm-api처럼 고분고분하지는 않다. 개발자가 밭 사진을 줄이는 데 쓰는 오래된 도구는 root가 아니면 시작조차 하지 않는다. 남이 만든 이미지라 고치기도 어렵다. 그렇다고 0번으로 띄우면 1절로 돌아간다.

그러면 안에서는 0번으로 보이고 밖에서는 아닌 번호를 주면 어떨까. 4절에서 막은 `unshare -U`가 만들던 것이 바로 그 장치다. 파드 안에서 마음대로 만들게 두면 위험하지만, 노드가 파드를 띄울 때 대신 만들어 주면 울타리가 된다. 노드 안에서 원리를 볼 수 있다. 안의 0번부터 65536개를 밖의 200000번부터로 바꿔 읽게 하고, 안에서 root로 파일을 하나 만들어 본다.

```bash
docker exec saessak-worker bash -c 'unshare --user --map-users=0:200000:65536 --map-groups=0:200000:65536 --setuid 0 --setgid 0 sh -c "id; touch /etc/x; sleep 3" & sleep 1; ps -eo uid,args | grep "[s]leep 3$"; wait'
```

```text
uid=0(root) gid=0(root) groups=0(root)
touch: cannot touch '/etc/x': Permission denied
200000 sleep 3
```

안에서 물으면 틀림없이 root인데 노드의 `/etc`에는 아무것도 만들지 못한다. 마지막 줄은 그 순간 밖에서 본 모습이다. 같은 프로세스가 200000번으로 돌고 있다.

![컨테이너의 0번부터 65535번이 노드에서는 200000번부터의 번호로 바뀌어 root의 파일에 손대지 못하는 모습](/images/study-kubernetes/45-user-namespace-light.png)
![컨테이너의 0번부터 65535번이 노드에서는 200000번부터의 번호로 바뀌어 root의 파일에 손대지 못하는 모습](/images/study-kubernetes/45-user-namespace-dark.png)

번호를 이렇게 바꿔 주는 것을 **사용자 네임스페이스**(user namespace)라고 한다. 3장에서 본 리눅스 네임스페이스의 한 종류다. 파드에서는 한 줄이면 켜지고, kubelet이 파드마다 [겹치지 않는 번호](https://kubernetes.io/docs/concepts/workloads/pods/user-namespaces/)를 골라 준다.

```yaml
spec:
  hostUsers: false        # 노드의 번호를 그대로 쓰지 않는다
```

벽을 넘더라도 밖에 나온 것은 아무 파일의 주인도 아닌 번호다. 안에서 쥔 권한 조각도 밖에서는 듣지 않는다. 그래서 `restricted`도 이 줄이 적힌 파드에는 `runAsNonRoot`를 묻지 않는다. `hostUsers: false`를 적고 나머지 셋을 채운 파드를 3절의 네임스페이스에 넣어 보니 root인데도 받아 주었고, 그 줄만 빼자 `runAsNonRoot != true`로 거절했다.

다만 붙인 볼륨에는 이 벽이 없다. 볼륨의 파일은 [안에서 보는 번호 그대로](https://kubernetes.io/docs/concepts/workloads/pods/user-namespaces/#introduction) 읽고 쓰므로, 1절처럼 `hostPath`로 연 문은 `hostUsers: false`로 닫히지 않는다. 그 문은 3절의 표준이 닫는다.

1.36부터 정식 기능이지만 노드가 받쳐 주어야 한다. 리눅스 6.3 이상, containerd 2.0 이상, runc 1.2 이상이 있어야 하고, NFS 볼륨을 붙였거나 `hostNetwork`를 쓰는 파드에는 켜지 못한다. 저절로 켜지지도 않으니 파드마다 적는다. kind에서는 노드가 이미 컨테이너라 이 줄을 적은 파드가 `ContainerCreating`에 머문다. root가 필요 없는 앱에도 켜 두면 벽이 한 겹 늘지만, 순서로는 root로 돌리지 않는 것이 먼저다.

여기까지 잠가도 커널 하나를 함께 쓴다는 사실은 바뀌지 않는다. 손님이 올린 코드처럼 누가 짰는지 모르는 것을 돌려야 한다면 커널까지 나누는 런타임을 쓴다([10장](/study/kubernetes/10-container-runtime)). 연습하던 것을 치운다.

```bash
kubectl delete pod log-cleaner --now
docker exec saessak-worker sh -c 'rm /var/log/farm/memo.txt; rmdir /var/log/farm'
```

::: tip 핵심 정리
- 컨테이너의 0번은 노드의 0번이다. 벽이 뚫렸을 때를 생각해 앱은 root가 아닌 번호로 돌린다.
- `runAsNonRoot`, `drop: [ALL]`, `allowPrivilegeEscalation: false`, `seccompProfile`, `readOnlyRootFilesystem` 다섯을 적고, 걸렸는지는 `/proc/1/status`로 확인한다.
- 앱이 써야 하는 폴더에는 `emptyDir`를 붙이고, 볼륨의 파일을 읽지 못하면 `fsGroup`을 적는다.
- 네임스페이스의 라벨로 파드 보안 표준을 건다. `--dry-run=server`로 먼저 보고, `warn`에서 `enforce`로 올린다. 도는 파드는 쫓겨나지 않고 다음에 뜰 때 막힌다.
- 디플로이먼트는 만들어졌는데 파드가 없으면 레플리카셋의 `FailedCreate` 이벤트를 본다.
- 쿠버네티스는 seccomp를 저절로 켜 주지 않는다. 꼭 root여야 하는 앱은 `hostUsers: false`로 노드의 root와 떼어 놓는다.
:::

## 문제로 확인하기

::: quiz 확인
`farm`에 `enforce=restricted`를 걸고 나서, 며칠 뒤 개발자가 새 앱을 배포했다. 명령은 `created`로 끝났는데 화면은 이렇다. 까닭을 찾으려면 무엇을 봐야 하는가?

```text
NAME        READY   UP-TO-DATE   AVAILABLE   AGE
photo-api   0/2     0            0           6m
```

1. `kubectl logs deployment/photo-api`로 앱의 로그를 본다
2. `kubectl describe replicaset -l app=photo-api`로 이벤트를 본다
3. `kubectl describe node`로 노드의 남은 자리를 본다
4. `kubectl rollout undo`로 되돌린 다음 다시 배포한다

답: 2

`UP-TO-DATE`가 0이라 파드가 하나도 만들어지지 않았다. 파드를 만들려던 레플리카셋 컨트롤러가 거절당한 것이고, 까닭은 그 이벤트에 `violates PodSecurity`로 적혀 있다.

파드가 없으니 볼 로그도 없다. 자리가 모자란 것이라면 파드는 만들어져 `Pending`으로 목록에 보였을 것이다. 처음 배포한 앱이라 되돌릴 앞의 판도 없다.
:::

::: quiz 확인
다음 파드를 `enforce=restricted`가 걸린 네임스페이스에 넣었다. 거절 메시지에 나오는 것은 무엇인가?

```yaml
spec:
  securityContext:
    runAsUser: 10001
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: api
      image: farm-api:2.0
      securityContext:
        allowPrivilegeEscalation: false
        capabilities:
          drop: [ALL]
```

1. `runAsNonRoot != true`
2. `readOnlyRootFilesystem != true`
3. `unrestricted capabilities`
4. 아무것도 나오지 않고 만들어진다

답: 1

10001번이면 실제로는 root가 아니지만, 표준은 `runAsNonRoot: true`라는 줄이 있는지를 본다. 한 줄만 더하면 통과한다.

읽기 전용 파일 시스템은 켜 두면 좋지만 표준이 요구하지 않는다. 권한 조각은 `drop: [ALL]`로 이미 버렸으므로 걸리지 않는다.
:::

::: quiz 확인
어느 파드 안에서 1번 프로세스의 상태를 읽었더니 이렇게 나왔다. 이 파드의 `securityContext`에 빠져 있는 것은 무엇인가?

```text
Uid:	10001	10001	10001	10001
CapEff:	0000000000000000
CapBnd:	00000000a80425fb
NoNewPrivs:	1
Seccomp:	2
```

1. `runAsUser`나 이미지의 `USER`
2. `allowPrivilegeEscalation: false`
3. `seccompProfile`
4. `capabilities`의 `drop: [ALL]`

답: 4

`CapEff`가 0인 것은 root가 아니어서 손에 쥔 조각이 없다는 뜻일 뿐이다. 얻을 수 있는 조각의 천장인 `CapBnd`에는 기본 14조각이 그대로 남아 있다. `drop: [ALL]`을 적으면 이 줄도 0이 된다.

`Uid`가 10001이니 번호는 정해져 있고, `NoNewPrivs`의 1과 `Seccomp`의 2는 2번과 3번을 이미 적었다는 표시다.
:::

## 다음 챕터

[들어오는 요청 걸러 내기: 어드미션](/study/kubernetes/46-admission-policy)에서는 표준에 없는 새싹농장만의 규칙을 건다. 파드 보안이 서 있던 셋째 문에 무엇이 더 있는지 보고, 규칙을 직접 적어 거절하고 고친다.
