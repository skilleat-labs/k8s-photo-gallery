# 사진첩 Kubernetes 실습 — Rancher Desktop

모든 명령은 `photo-gallery/`에서 실행합니다. Docker Hub v1/v2를 사용하고 `imagePullPolicy: IfNotPresent`입니다. context는 `rancher-desktop`으로 명시합니다. 게시·검증 기록은 [RELEASE.md](../RELEASE.md)에 있습니다.

## 상태별 시작 파일

| 상태 | 파일 | namespace | 목표 |
|---|---|---|---|
| P | 01-pod.yaml | photo-gallery-pod | 단독 사진첩 Pod |
| W | 02-deployment.yaml | photo-gallery-workload | stateless 복제본 3개 |
| S | 03-service.yaml | photo-gallery-service | 내부 이름·요청·포트 |
| C | 04a-configmap.yaml → 04-config.yaml | photo-gallery-config | ConfigMap과 참조 오류 |
| 암호 | 04b-secret-upload.yaml | photo-gallery-secret | 실제 업로드 암호 확인 |
| E | 05-emptydir.yaml | photo-gallery-emptydir | 새 Pod에서 업로드 사진 사라짐 |
| V | 06-pvc.yaml | photo-gallery-storage | 같은 PVC에서 업로드 사진 유지 |
| X | project/ 분할 또는 07-project.yaml | photo-gallery-project | 설정·암호·사진 보존 통합 |
| 전략 | 08-strategy-comparison.yaml | photo-gallery-rolling / photo-gallery-recreate | 실제 v1→v2 전략 비교 |

각 파일에 자기 namespace가 포함됩니다. apply는 PVC 데이터를 지우는 초기화가 아닙니다. 같은 이름을 재사용하면 이전에 올린 사진이 남을 수 있습니다. 독립 시작과 순차 촬영을 구분하세요.

## 기본 명령

```sh
kubectl --context rancher-desktop apply -f k8s/01-pod.yaml
kubectl --context rancher-desktop -n photo-gallery-pod wait --for=condition=Ready pod/gallery-pod --timeout=120s
kubectl --context rancher-desktop -n photo-gallery-pod get pod gallery-pod -o wide
kubectl --context rancher-desktop -n photo-gallery-pod port-forward pod/gallery-pod 8083:8080
```

브라우저 <http://127.0.0.1:8083>에서 사진을 크게 열어봅니다. stateless라 업로드는 비활성화됩니다. 실행 정보는 화면 아래에서 펼칩니다. Pod 삭제 후 자동 대체가 없는 것을 관찰하고, 같은 파일 apply로 다시 만듭니다.

## Deployment와 Service

```sh
kubectl --context rancher-desktop apply -f k8s/02-deployment.yaml
kubectl --context rancher-desktop -n photo-gallery-workload rollout status deployment/gallery-app --timeout=120s
kubectl --context rancher-desktop -n photo-gallery-workload get deploy,rs,pods
kubectl --context rancher-desktop -n photo-gallery-workload get pods -o custom-columns=NAME:.metadata.name,UID:.metadata.uid
kubectl --context rancher-desktop -n photo-gallery-workload delete pod <실제-Pod-이름>
kubectl --context rancher-desktop -n photo-gallery-workload scale deployment/gallery-app --replicas=2
```

Pod 이름은 바로 앞 실제 출력으로 바꿉니다. Service 내부 요청은 클러스터의 테스트 Pod에서 실행합니다.

```sh
kubectl --context rancher-desktop apply -f k8s/03-service.yaml
kubectl --context rancher-desktop -n photo-gallery-service rollout status deployment/gallery-app --timeout=120s
kubectl --context rancher-desktop -n photo-gallery-service run http-client --image=skilleat/k8s-photo-gallery:v1 --image-pull-policy=IfNotPresent --restart=Never --command -- python -c 'import urllib.request; print(urllib.request.urlopen("http://gallery-service/api/info",timeout=5).read().decode())'
kubectl --context rancher-desktop -n photo-gallery-service wait --for=jsonpath='{.status.phase}'=Succeeded pod/http-client --timeout=60s
kubectl --context rancher-desktop -n photo-gallery-service logs http-client
```

클라이언트를 재실행할 때는 해당 `http-client` Pod만 먼저 삭제합니다. 브라우저의 service port-forward는 특정 Pod에 임시 연결하는 경로이며 Service의 실제 분산 동작을 증명하는 도구가 아닙니다.

## ConfigMap과 Secret

```sh
kubectl --context rancher-desktop apply -f k8s/04a-configmap.yaml
kubectl --context rancher-desktop -n photo-gallery-config rollout status deployment/gallery-app --timeout=120s
kubectl --context rancher-desktop -n photo-gallery-config port-forward service/gallery-service 8083:80
```

ALBUM_TITLE·ALBUM_DESCRIPTION·ACCENT_COLOR를 화면과 비교합니다. 환경변수는 기존 프로세스에서 자동 갱신되지 않으므로 변경 전후와 새 Pod 이후를 나눠 확인합니다.

```sh
kubectl --context rancher-desktop -n photo-gallery-config patch configmap gallery-config --type=merge -p '{"data":{"ALBUM_DESCRIPTION":"새로운 여행의 순간들을 모아요"}}'
# 여기서 먼저 브라우저 조회
kubectl --context rancher-desktop -n photo-gallery-config rollout restart deployment/gallery-app
kubectl --context rancher-desktop -n photo-gallery-config rollout status deployment/gallery-app --timeout=120s
```

Secret의 실제 업로드 검증은 별도 파일을 사용합니다. 이 파일은 single replica + emptyDir로 업로드를 켜며, 사진 영속성은 보장하지 않습니다.

```sh
kubectl --context rancher-desktop apply -f k8s/04b-secret-upload.yaml
kubectl --context rancher-desktop -n photo-gallery-secret rollout status deployment/gallery-app --timeout=120s
kubectl --context rancher-desktop -n photo-gallery-secret port-forward service/gallery-service 8083:80
```

사진 업로드에서 잘못된 암호는 거부되고, 수업용 `gallery-classroom`은 허용되는지 확인합니다. 원문을 API나 로그로 출력하지 않습니다.

## emptyDir와 PVC 비교

```sh
kubectl --context rancher-desktop apply -f k8s/05-emptydir.yaml
kubectl --context rancher-desktop -n photo-gallery-emptydir rollout status deployment/gallery-app --timeout=120s
kubectl --context rancher-desktop -n photo-gallery-emptydir port-forward service/gallery-service 8083:80
```

직접 사진을 한 장 올려 제목과 ID를 기록합니다. 다른 터미널에서 Pod만 삭제하고 새로 연결하면 내 사진이 없어집니다. 기본 샘플 6장은 여전히 보일 수 있습니다.

```sh
kubectl --context rancher-desktop -n photo-gallery-emptydir delete pods -l app=photo-gallery
kubectl --context rancher-desktop apply -f k8s/06-pvc.yaml
kubectl --context rancher-desktop -n photo-gallery-storage rollout status deployment/gallery-app --timeout=120s
kubectl --context rancher-desktop -n photo-gallery-storage port-forward service/gallery-service 8083:80
```

이번에도 직접 사진을 올리고 Pod만 삭제합니다. 같은 PVC를 쓰는 새 Pod에서는 목록과 실제 이미지가 남아 있어야 합니다. old port-forward는 끊길 수 있으므로 종료 후 재실행합니다.

```sh
kubectl --context rancher-desktop -n photo-gallery-storage delete pods -l app=photo-gallery
kubectl --context rancher-desktop -n photo-gallery-storage get pvc,pods
kubectl --context rancher-desktop get pv
```

## 통합 프로젝트

C30에서는 `project/00-namespace.yaml`, `10-configmap.yaml`, `11-secret.yaml`, `20-pvc.yaml`, `30-deployment.yaml`을 순서대로 적용합니다. C31에서 `project/40-service.yaml`을 추가합니다. 독립 시작은 전체 파일을 사용합니다.

```sh
kubectl --context rancher-desktop apply -f k8s/07-project.yaml
kubectl --context rancher-desktop -n photo-gallery-project rollout status deployment/gallery-app --timeout=120s
kubectl --context rancher-desktop -n photo-gallery-project port-forward service/gallery-service 8083:80
```

제목·소개·업로드 암호·사진 목록과 크게 보기를 확인합니다. 사진을 직접 올리고 Pod 교체 후 다시 읽습니다. v2 배포 후에는 디자인 변화와 사진 유지 둘 다 봅니다.

```sh
kubectl --context rancher-desktop -n photo-gallery-project set image deployment/gallery-app app=skilleat/k8s-photo-gallery:v2
kubectl --context rancher-desktop -n photo-gallery-project rollout status deployment/gallery-app --timeout=120s
```

## RollingUpdate와 Recreate를 실제 요청으로 비교

08 파일은 stateless 3개 RollingUpdate와 stateless 1개 Recreate를 별도 namespace로 만듭니다. 저장 프로젝트와 분리해 전략만 비교합니다.

```sh
kubectl --context rancher-desktop apply -f k8s/08-strategy-comparison.yaml
kubectl --context rancher-desktop -n photo-gallery-rolling rollout status deployment/gallery-app --timeout=120s
kubectl --context rancher-desktop -n photo-gallery-recreate rollout status deployment/gallery-app --timeout=120s
```

한 터미널에서 실제 Service 응답을 기록하는 테스트 Pod를 실행합니다. JSON 로그에는 시각·버전·인스턴스 또는 오류가 나옵니다.

```sh
kubectl --context rancher-desktop -n photo-gallery-rolling run rollout-client --image=skilleat/k8s-photo-gallery:v1 --restart=Never --command -- python /app/tools/observe_rollout.py --requests 100 --interval 0.5
kubectl --context rancher-desktop -n photo-gallery-rolling logs -f rollout-client
```

다른 터미널에서 업데이트하고 Pod 변화도 관찰합니다.

```sh
kubectl --context rancher-desktop -n photo-gallery-rolling set image deployment/gallery-app app=skilleat/k8s-photo-gallery:v2
kubectl --context rancher-desktop -n photo-gallery-rolling get pods -w
```

같은 절차에서 namespace를 `photo-gallery-recreate`로 바꾸어 Recreate와 비교합니다. 최종 브라우저 화면은 각각 service port-forward로 확인합니다. v1·v2가 순서대로 번갈아 나온다고 보장하지 않으며, 짧은 교체 공백이 요청 간격 사이에 지나가면 실패가 로그에 안 잡힐 수도 있습니다. Pod 변화와 실제 응답을 함께 봅니다. Probe를 설정하지 않는 기본편이므로 RollingUpdate 무중단을 보장한다고 설명하지 않습니다.

## 오류와 복구

- `wrong-selector.json`: Service selector 오류. 정상 `03-service.yaml`로 복구.
- `wrong-port.json`: Service targetPort 오류. 정상 파일로 복구.
- `missing-config-key.json`: Deployment의 ConfigMap key 참조 오류. 정상 `04-config.yaml`로 복구.
- `invalid-command.json`: 정상 이미지에서 시작 명령 오류. command를 명시 제거하고 정상 Deployment를 적용.

```sh
kubectl --context rancher-desktop -n photo-gallery-workload patch deployment gallery-app --type=strategic -p '{"spec":{"template":{"spec":{"containers":[{"name":"app","command":null}]}}}}'
kubectl --context rancher-desktop apply -f k8s/02-deployment.yaml
```

원격 저장소에 없는 태그는 IfNotPresent에서 pull 오류가 될 수 있습니다. 단순 상태 이름만 외우지 말고 실제 Pod Events와 logs를 비교합니다.

## 마지막 정리

모든 사진 보존 실험이 끝난 뒤 대상 context와 namespace를 확인하고, 이 수업에서 만든 namespace만 삭제합니다. PVC도 함께 삭제되며 local-path 회수 정책에 따라 사진 데이터가 사라질 수 있습니다.

```sh
kubectl --context rancher-desktop get namespaces
kubectl --context rancher-desktop delete namespace photo-gallery-pod photo-gallery-workload photo-gallery-service photo-gallery-config photo-gallery-secret photo-gallery-emptydir photo-gallery-storage photo-gallery-project photo-gallery-rolling photo-gallery-recreate --ignore-not-found=true
```
