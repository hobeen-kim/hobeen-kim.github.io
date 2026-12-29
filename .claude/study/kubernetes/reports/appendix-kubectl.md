# 부록 "명령어 모음" 보고

## 쓴 파일

- docs/_study/kubernetes/appendix-kubectl.md (여는 문단부터 6절 끝까지 350줄. 접은 상자와 7절의 연습 열 개는 뺀 값이다)
- 그림은 없다. 찾아보는 쪽이라 표와 명령만 두었다.

모양에서 정한 것

- 셋째 칸은 "처음 나온 장"이다. 본문 1~61장에서 찾아 가장 앞의 장을 적었고, 본문에 없는 명령은 "여기"로 적었다. 여는 문단이 그렇게 밝힌다.
- "지우기" 표만 셋째 칸이 "벌어지는 일"이다. 컴포즈, 헬름과 Kustomize의 표는 장이 하나씩이라 두 열로 두고 앞 문장에 장을 적었다.
- 긴 명령은 표에 넣지 않고 코드 블록으로 뺐다.
- 연습 열 개는 `::: details`의 제목이 문제이고 펴면 답이다. 면접 질문과 `::: quiz`는 두지 않았다.
- 용어는 지침대로 "문맥"을 썼다(프롬프트의 "컨텍스트").

## 실행해서 확인한 것

환경: 실습 클러스터(1.37.0), 네임스페이스 `apx`, kubeconfig의 사본(도구 컨테이너의 `/tmp/apx`), 헬름 4.3.3, 도커 29.2.1. 노드에 거는 것은 모두 `--dry-run`으로만 돌렸다.

- kubectl의 표와 코드 블록: 아래 "돌리지 않은 것"을 뺀 모두를 한 번 넘게 돌렸다. 다 쓴 글에서 명령을 다시 뽑아(96줄) 한 번 더 돌렸다. 도중에 클러스터가 느려져(아래) 멈춘 묶음 가운데 로그부터 권한까지는 다시 돌려 모두 확인했고, 7절의 크론잡부터 끝까지는 두 번째 출력을 보지 못했다. 이 명령들은 글을 쓰기 전에 하나씩 돌려 결과를 봤다.
- 도커와 컴포즈: 이름 앞에 `apx`를 붙여 `run`, `ps -a`, `logs`, `exec`, `rm -f`, `build`(컴포즈의 `--build`로), `stats`, `system df`, `inspect`, `up -d --wait`, `up -d --build`, `exec`, `config`, `down`, `down -v`를 돌렸다. `down`은 볼륨을 남기고 `down -v`는 지웠다.
- 헬름과 Kustomize: 53장의 차트를 베껴 `template`, `upgrade --install`, `--rollback-on-failure`, `list`, `get values`, `get manifest`, `history`, `rollback`, `uninstall`, `kubectl kustomize`, `diff -k`, `apply -k`를 돌렸다.

글에 실은 관찰 가운데 앞 장에 없던 것

- `CrashLoopBackOff`인 파드와 준비 안 된 파드를 하나씩 띄워 놓고 `--field-selector=status.phase!=Running,status.phase!=Succeeded`로 찾으면 `No resources found`가 나온다.
- `helm rollback`에 번호를 빼면 바로 앞 리비전이 `failed`여도 그리로 간다. 1(성공), 2(실패, 이미지 9.9), 3(성공)에서 치니 4번이 `Rollback to 2`였고 디플로이먼트의 이미지가 `farm-api:9.9`가 됐다.
- `kubectl apply -f`에 Kustomize의 바탕 폴더를 주면 다른 파일은 들어가고 `kustomization.yaml`에서만 `apiVersion not set, kind not set`으로 실패한다(종료 코드 1).
- `kubectl wait`의 기본 시간은 30초다. 실패한 잡을 `condition=Complete`로 기다리면 시간을 다 채운다.
- `rollout pause` 동안 `set image`와 `set env`를 차례로 쳐도 레플리카셋이 생기지 않고, `resume` 뒤에 하나만 생긴다. 도움말에 디플로이먼트만 된다고 적혀 있다.
- `kubectl cp`는 `deployment/이름`을 받지 않는다(`pods "farm-api" not found`).
- `-l 'app!=farm-api'`에는 `app` 라벨이 없는 파드도 나온다.
- `kubectl config unset current-context` 뒤의 명령은 `localhost:8080 was refused`로 실패하고, `--context`를 주면 된다.
- `KUBECONFIG`에 두 파일을 이으면 두 문맥이 함께 보인다. `use-context`는 앞 파일에 적히고, `config view --flatten`에는 개인 키가 그대로 들어간다.
- `auth can-i`는 `no`일 때 종료 코드가 1이다.

돌리지 않은 것

- 실제로 노드를 비우는 `kubectl drain`, `cordon`, `uncordon`, `label node`, `taint node`는 `--dry-run=server`로만 돌렸다.
- `kubectl debug node/…`는 돌리지 않았다. facts-ops.md 6.9절과 57장의 결과를 따랐다.
- `-it`가 붙은 것은 터미널이 없어 `-i`나 옵션 없이 돌렸다. `docker logs -f`, `kubectl logs -f`, `get pods -w`, `port-forward`는 몇 초만 돌려 확인했다.
- `docker volume prune -a`는 돌리지 않았다(8장의 근거를 따랐다).
- kuberc는 15장을 가리키기만 했다.
- zsh의 자동 완성은 완성 스크립트를 설정 없는 zsh에 읽혀 `kubectl`에 붙는 것까지만 봤다.

## 고친 사실과 근거

옛 부록에서 되풀이하지 않은 것(facts-ops.md 8.1, 8.2절)

- `set image`에서 컨테이너 이름이 틀리면 "아무 일도 일어나지 않는다"는 옛 설명은 틀렸다. `unable to find container named "…"`로 끝난다.
- `status.phase!=Running`으로 고장 난 파드를 찾는 문제는 `READY`의 두 수를 견주는 한 줄로 바꿨다.
- `kubectl get endpoints`는 폐기 경고가 나와 `describe svc`로 바꿨다. `autoscale --cpu-percent`도 폐기돼 싣지 않았다.
- `cordon` 다음에 `drain`을 치라는 순서는 `drain` 하나로 바꿨다.
- zsh에 `complete -F __start_kubectl k`를 쓰라는 안내는 bash에만 남겼다.
- 예제의 이름 `web`, `nginx:1.27`은 `farm-api`와 `farm-web`으로 바꿨다(도커의 표만 2장을 따라 `web`과 `nginx:1.29-alpine`).

## 본문에서 빼고 부록에만 남긴 것

앞 장이 넘긴 것은 다음처럼 실었다.

- 14, 15장 보고: `--sort-by`(1절), `wait --for=jsonpath`(1절), `events --for`(1절), 셀렉터의 `in`(1절), `KUBECONFIG` 나눠 쓰기(5절). 모두 실었다.
- 20, 21장 보고: `rollout pause`와 `resume`(2절). 실었다.

분량 때문에 싣지 않은 것: `set resources`, `-o kyaml`, `top --containers`, `logs --timestamps`, `config view --minify`, `rollout history --revision`, 도커의 `network`, `volume ls`, `history`, `push`, 컴포즈의 `ps`와 `logs`, `helm show values`, kind의 명령.

## 확인하지 못한 사실

없음.

## 사전에 넣을 용어

없음. 새로 소개한 개념이 없다.

## 다른 장이 맞춰야 하는 것

- 62장: next가 이 쪽이다. 일하는 도중에 파일이 생겨 이제 경고가 없다.
- 53장: `helm get values`와 `helm upgrade --install`은 53장에 나오지 않아 "여기서 처음 나온다"고 적었다. 53장이 이것을 더하면 이 쪽의 6절 문장을 고친다.
- README.md: 부록 목록이 아직 옛 파일 이름(`appendix-kubectl-cheatsheet`)을 가리킨다. `appendix-glossary.md`의 prev도 옛 이름이다.

## 읽으며 찾은 것

- 49-upgrade-drain.md 377줄(그 파일을 지금 누가 고치고 있어 번호가 바뀔 수 있다)과 그 아래 설명: 판을 올린 뒤 `--field-selector=status.phase!=Running,status.phase!=Succeeded`가 "뜨지 못한 파드만 보여 주므로 아무것도 나오지 않는 것이 좋다"고 한다. 57장 1절, 이 부록과 어긋난다. `CrashLoopBackOff`나 준비 안 된 파드가 있어도 아무것도 나오지 않는 것을 실습에서 확인했다. 이 부록 1절의 `awk` 한 줄로 바꾸거나, 준비되지 않은 파드는 빠진다고 밝히는 것이 좋다.
- 53-helm.md 330줄 근처: 번호 없는 `helm rollback`이 실패한 리비전으로도 간다는 말이 없다. 349줄의 경고("번호를 골라 되돌릴 때 속기 쉽다") 옆에 한 문장이 있으면 좋다.

## 실습 환경에서 알릴 것

만든 것은 모두 치웠다(네임스페이스 `apx`, 도구 컨테이너의 `/tmp/apx`, `work/apx`, 컴포즈의 볼륨과 이미지). 노드에는 라벨도 테인트도 남지 않았다.

2026-12-28 23:00쯤 맥의 부하가 80까지 오르면서 API 서버가 `TLS handshake timeout`을 내고 컨트롤러 매니저가 한 번 다시 시작했다. 2분쯤 파드와 잡이 만들어지지 않았다. 그 사이의 출력은 쓰지 않았다. 같은 때 실습한 장(62장)이 있으면 다시 얻는 것이 좋다.

## 남긴 린트 항목과 이유

- table-long-cell(2절 "급할 때"): `kubectl create job stats-now --from=cronjob/field-stats`가 한계와 거의 같은 30자다. 24장과 같은 이름을 쓰려고 그대로 두었다.
