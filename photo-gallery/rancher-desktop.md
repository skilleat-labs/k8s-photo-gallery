# Rancher Desktop 실습 환경

주 도구는 Rancher Desktop으로 통일합니다. 컨테이너 엔진은 **dockerd(moby)**, Kubernetes는 활성화합니다. containerd/nerdctl 경로를 본 영상에 섞지 않습니다.

## 준비 순서

1. [공식 설치 안내](https://docs.rancherdesktop.io/getting-started/installation/)에서 OS·CPU에 맞는 설치 파일을 받습니다. Windows는 WSL 준비 조건도 확인합니다.
2. Rancher Desktop을 실행하고 Container Engine에서 dockerd(moby)를 선택합니다.
3. Kubernetes를 활성화하고 다운로드·초기 시작이 완료될 때까지 기다립니다.
4. 아래에서 Docker 기본 엔진을 한 번 선택하고 엔진·노드·기본 저장소를 확인합니다. 다른 도구를 함께 사용하지 않고 이미 연결됐다면 context 선택은 생략할 수 있습니다.

```sh
docker context use rancher-desktop
docker version
kubectl --context rancher-desktop get nodes -o wide
kubectl --context rancher-desktop get storageclass
```

[엔진 공식 설명](https://docs.rancherdesktop.io/ui/preferences/container-engine/general/)에 따르면 moby는 Docker API/CLI, containerd는 nerdctl 경로를 제공합니다. 엔진을 전환하면 이미지·워크로드가 동일하게 보이지 않을 수 있어 촬영 중 바꾸지 않습니다.

## 이번 환경에서 확인한 값

- 설치한 Rancher Desktop: 1.25.0.
- Docker 엔진: 29.9.2, Rancher Desktop context.
- Kubernetes: v1.34.5+k3s1, 노드 Ready.
- 기본 StorageClass: local-path / rancher.io/local-path.
- binding mode: WaitForFirstConsumer.
- reclaim policy: Delete.

이 값은 이번 컴퓨터의 실제 출력이며 모든 수강생 OS 조합의 검증 완료를 뜻하지 않습니다. 촬영에 사용하는 버전과 지원 범위는 이 값을 기준으로 기록하고 설치 문서와 맞춥니다.

## 이미지

수강생은 Docker Hub에서 이미지를 받습니다. Kubernetes 매니페스트도 `skilleat/k8s-photo-gallery:v1`과 `:v2`, `IfNotPresent`를 사용합니다. 강사의 로컬 이미지 저장소를 수강생이 공유할 필요가 없습니다.

## 저장소

local-path는 학습용 로컬 환경의 저장소입니다. PVC를 사용한 Pod 교체와 노드/클러스터 삭제를 같은 보장으로 설명하지 않습니다. 기본 StorageClass가 없으면 PVC 생성·바인딩을 먼저 점검합니다. WaitForFirstConsumer이면 소비 Pod 배치를 기다릴 수 있습니다. 사진 보존 확인 전에 PVC나 namespace를 삭제하지 않습니다.
