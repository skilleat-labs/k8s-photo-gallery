# 명령어를 설명하기 위한 공통 가이드

각 강의의 실행 블록 아래에 **구성별 뜻 → 결과에서 볼 부분 → 설명하며 말하기**를 넣었습니다. 구성표는 강사의 사전 이해를 돕는 자료이고, 영상에서는 필요한 설명 문장을 골라 말하면 됩니다. 반복되는 공통 옵션을 매번 전부 낭독할 필요는 없습니다.

## 명령을 읽는 순서

```text
도구 → 접속 대상 → 작업할 범위 → 동작 → 대상 → 세부 옵션
```

Docker와 kubectl은 옵션 위치가 조금 다릅니다. 위 순서는 모든 명령을 그대로 조립하는 문법이 아니라, 강사가 의미를 확인하는 순서입니다. 실행할 때는 강의의 완성된 명령을 사용합니다.

| 부분 | Docker 예시 | kubectl 예시 |
|---|---|---|
| 도구 | `docker`: 컨테이너 엔진에 요청 | `kubectl`: Kubernetes API 서버에 요청 |
| 접속 대상 | 2강에서 기본 엔진을 준비한 뒤 `docker` 사용 | `--context rancher-desktop`: 이 Kubernetes context를 사용 |
| 논리 범위 | 컨테이너 이름을 확인 | `-n photo-gallery-pod`: 이 Namespace를 사용 |
| 동작 | `run`, `ps`, `stop` | `apply`, `get`, `delete` |
| 대상 | 컨테이너 이름 또는 이미지 | 종류와 이름: `pod/gallery-pod` |
| 세부 옵션 | `-d`, `--name`, `-p` | `-f`, `-o wide`, `--timeout=120s` |

## Docker는 기본 명령부터 사용

강의에서는 `docker version`, `docker run`, `docker ps`처럼 기본 명령을 사용합니다. 2강에서 Rancher Desktop의 dockerd(moby) 엔진을 준비하고 연결을 확인합니다. 처음부터 여러 엔진 연결을 관리하는 방법을 외울 필요는 없습니다.

??? info "Docker 연결 대상이 다른 경우에만"

    `docker context use rancher-desktop`은 Rancher Desktop 엔진 연결을 기본으로 선택하는 명령입니다. `context`는 연결 설정, `use`는 선택을 뜻합니다. 선택은 이후 명령에도 유지되므로 매번 `--context`를 붙이지 않습니다. 다른 엔진의 컨테이너나 이미지를 옮기는 명령은 아닙니다.

    `docker context ls`는 연결 설정 목록을 보며, 별표는 기본 선택입니다. 이 목록만으로 엔진의 실제 실행을 확인할 수는 없으므로 `docker version`도 확인합니다. `DOCKER_HOST`·`DOCKER_CONTEXT` 환경변수를 따로 설정한 환경은 그 값이 연결 선택에 영향을 줄 수 있어 강사용 점검 대상입니다.

## Kubernetes context는 해당 실습에서 설명

Kubernetes context는 kubeconfig에서 클러스터·사용자·기본 Namespace를 묶어 선택하는 항목입니다. Docker 연결 설정과는 별개입니다. kubectl의 `--context rancher-desktop`은 이번 명령의 접속 대상을 명시하며 저장된 기본값은 바꾸지 않습니다. `kubectl config current-context`는 설정 파일에 저장된 기본 선택을 출력합니다.

**설명하며 말하기**

> 이제 쿠버네티스 명령을 보낼 대상을 확인하겠습니다. context는 클러스터와 접속 정보를 묶은 설정이에요. 여기서는 Rancher Desktop을 대상으로 지정할게요.

## 짧은 옵션과 긴 옵션

| 표현 | 뜻 |
|---|---|
| `-d` | Docker run의 detached: 백그라운드 실행 |
| `--name web-first` | 컨테이너 이름을 지정 |
| `-n 이름` | kubectl의 `--namespace 이름` |
| `-o wide` | kubectl 결과에 IP·NODE 등 추가 열 표시 |
| `-o yaml` | 현재 리소스를 YAML 형식으로 조회 |
| `-l app=photo-gallery` | 이름이 아니라 라벨 조건으로 대상 선택 |
| `-w` | 변화를 계속 관찰. Ctrl+C는 관찰만 종료 |
| `-A` | kubectl get에서 모든 Namespace 조회. 특정 `-n` 조회와 구분 |
| `--previous` | kubectl logs에서 해당 Pod 컨테이너의 이전 실행 로그 조회 |
| `--timeout=120s` | 최대 120초 기다림. 명령의 대기가 끝나도 리소스를 지우지 않음 |

`--옵션=값`과 `--옵션 값`은 이 강의의 해당 긴 옵션에서 모두 볼 수 있는 표기입니다. 옵션 이름이 같아 보여도 다른 프로그램에서 의미가 같다는 보장은 없습니다.

## 같은 글자라도 다른 뜻

| 표현 | 이 강의에서의 의미 |
|---|---|
| `docker run` | 새 컨테이너 생성·실행 |
| `kubectl run` | 새 Pod 생성. Deployment를 만드는 명령이 아님 |
| `docker start` | 멈춘 기존 컨테이너 다시 실행 |
| `docker rm -f` | 컨테이너 강제 제거 |
| `kubectl apply -f 파일` | YAML 파일 읽어 구성 반영 |
| `docker run -p 127.0.0.1:8081:8080` | 호스트 8081과 nginx 80 포트 게시 |
| `kubectl patch -p '{…}'` | 변경할 JSON 내용을 문자열로 전달 |
| `python -c '…'` | 문자열로 전달한 Python 코드 실행 |
| `kubectl logs -c 컨테이너이름` | Pod 안에서 로그를 볼 컨테이너 선택. Python의 -c와 다름 |

## 이미지·컨테이너·리소스 이름

| 표현 | 뜻 |
|---|---|
| `skilleat/k8s-photo-gallery:v1` | 계정/저장소:태그 형태의 이미지 주소 |
| `web-first` | Docker 컨테이너 이름. 이미지와는 별도 |
| `deployment/gallery-app` | gallery-app이라는 Deployment. 슬래시는 종류/이름 구분 |
| `app=skilleat/k8s-photo-gallery:v2` | set image에서 이름이 app인 컨테이너의 이미지를 변경 |
| `app=photo-gallery` | `-l` 뒤라면 라벨 조건. 같은 등호 표기라도 역할을 구분 |
| `deploy,rs,pods` | 조회할 리소스 종류를 쉼표로 나열. deploy는 Deployment, rs는 ReplicaSet |
| `<실제-Pod-이름>` | 앞 출력의 실제 이름으로 통째로 치환. 꺾쇠까지 그대로 입력하지 않음 |

## 포트는 요청의 어느 지점인지 구분

| 예시 | 읽는 방법 |
|---|---|
| Docker `-p 127.0.0.1:8081:80` | 내 컴퓨터의 루프백 주소 8081번 → nginx 컨테이너 80번 |
| `port-forward pod/gallery-pod 8083:8080` | 내 컴퓨터 8083번 → 선택한 Pod 8080번 |
| `port-forward service/gallery-service 8083:80` | 내 컴퓨터 8083번 → Service의 port 80을 기준으로 선택한 Pod의 targetPort에 연결 |
| `http://web-app:80/` | Docker 네트워크에서 컨테이너 이름으로 nginx 80번 요청 |
| `http://gallery-service/api/info` | 같은 Namespace의 Service DNS 이름으로 HTTP 기본 80번 요청 |

port-forward는 접속을 위한 임시 통로입니다. 실행 중인 터미널을 유지하고 다른 명령은 새 터미널에서 실행합니다. 연결을 끝내려면 Ctrl+C를 누릅니다. 선택된 Pod가 교체되면 다시 연결해야 할 수 있습니다. Service의 여러 Pod로 요청이 분산된다는 증거로 사용하지 않습니다.

## 셸과 Python은 어디서 실행될까?

컨테이너 기초에서는 `docker exec web-first ps`로 내부 프로세스를 확인합니다. docker ps는 컨테이너 목록, 뒤의 ps는 컨테이너 안의 프로세스 목록입니다. 이후 Kubernetes의 `kubectl exec … -- python -c '…'`에서는 Python이 지정한 컨테이너 안에서 실행됩니다.

- `--`: kubectl 옵션과 컨테이너 실행 명령을 나누는 구분자입니다.
- 작은따옴표: 안의 코드를 셸이 여러 인자로 쪼개거나 변형하지 않도록 묶습니다. Python 코드 일부가 아니라 셸의 인자 표기입니다.
- `;`: 따옴표 안에서는 Python 문장을 이어주는 기호입니다.
- `read()` / `read_bytes()`: 파일 또는 응답 내용을 읽습니다.
- `decode()`: 바이트를 글자로 바꿉니다.
- `print()`: 결과를 출력합니다.
- nginx 내부 ps에서 PID 1은 nginx 주 프로세스입니다. exec로 추가 실행한 ps 자체를 PID 1로 설명하지 않습니다.

`#`으로 시작하는 실습 블록의 줄은 설명용 주석입니다. 명령 실행 줄이 아닙니다. `k8s/01-pod.yaml` 같은 경로는 현재 터미널 폴더 기준이므로 저장소의 `photo-gallery` 폴더로 이동한 뒤 실행합니다. `cd photo-gallery`의 cd는 현재 작업 폴더를 바꾸는 명령입니다.

## 조회·변경·대기를 구분해서 설명

| 역할 | 명령 | 확인할 것 |
|---|---|---|
| 조회 | get, describe, logs, ps, version | 지금 무엇을 읽는지와 결과 필드 |
| 구성 변경 | apply, patch, set image, scale | 어떤 필드나 원하는 상태를 바꾸는지 |
| 실행 상태 변경 | run, start, stop, delete, rm | 새로 만드는지·멈추는지·제거하는지 |
| 기다리기 | wait, rollout status | 완료 조건과 최대 대기 시간 |
| 임시 연결 | port-forward | 로컬 접속 주소와 터미널 유지 여부 |

`apply` 성공은 요청 반영, `rollout status` 성공은 배포 진행 완료의 근거입니다. 실제 사진첩 접속·업로드·사진 보존은 별도로 확인합니다.

## 공식 참고 자료

[Docker context](https://docs.docker.com/engine/manage-resources/contexts/) · [Docker run](https://docs.docker.com/reference/cli/docker/container/run/) · [kubectl 빠른 참고](https://kubernetes.io/docs/reference/kubectl/quick-reference/) · [kubectl current-context](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_config/kubectl_config_current-context/)

## 이미지 주소를 다시 읽기

4강에서는 `nginx:alpine`을 `docker.io/library/nginx:alpine`으로 풀어 설명합니다. `docker.io`는 레지스트리, `library`는 공식 이미지 경로, `nginx`는 저장소, `alpine`은 태그입니다. `nginx`만 적으면 `latest` 태그가 기본으로 붙습니다. latest는 자동 최신 버전 검색이 아닙니다.

10강의 사진첩은 `docker.io/skilleat/k8s-photo-gallery:v1`입니다. 여기서는 공식 이미지의 library 대신 skilleat 계정 경로가 들어갑니다.

| 5~6강의 wget 표기 | 뜻 |
|---|---|
| `wget` | HTTP 요청 도구 |
| `-T 5` | 네트워크 작업 제한 시간 5초 |
| `-qO-` | `-q`(진행 메시지 줄이기)와 `-O -`(응답을 표준 출력으로)를 묶은 표기 |
| 이미지 뒤 `wget …` | 이미지 기본 명령 대신 이 확인 명령 실행 |

이 강의의 nginx:alpine에는 ps와 wget이 있습니다. 다른 이미지에 동일 도구가 항상 포함된다고 가정하지 않습니다.
