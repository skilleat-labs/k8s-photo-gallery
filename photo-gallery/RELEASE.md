# 사진첩 이미지 릴리스·검증 기록

## Docker Hub

저장소: [skilleat/k8s-photo-gallery](https://hub.docker.com/r/skilleat/k8s-photo-gallery)

| 태그 | 이미지 index digest | 플랫폼 |
|---|---|---|
| v1 | sha256:3e0ae99729dba417a2bf32778539314734fca2ce7179afef811e8a327c3eec75 | linux/amd64, linux/arm64 |
| v2 | sha256:3eb5a8f2ef42937aabbf2e975ce70dfbb67d0a7ccada48f785148cc4d127b662 | linux/amd64, linux/arm64 |

두 태그의 빌드와 push가 성공했고 원격 index를 다시 조회했다. 빈 Docker 인증 설정으로도 두 manifest를 조회해 공개 접근과 플랫폼 목록을 확인했다. 실제 CPU별 수강생 OS 전체 조합을 검증한 것은 아니다. 검증 데이터는 registry-verification.json에 있다.

실제 빌드는 Rancher Desktop의 Docker 엔진과 buildx를 사용했다. `.data`와 사용자가 올린 사진은 빌드에서 제외되며 Dockerfile은 앱·정적 샘플·관찰 도구만 복사한다. v2의 차이는 버전과 사진 배치이며 저장 스키마는 동일하다.

## 로컬 앱

7개 HTTP 테스트 통과: 업로드·목록·큰 이미지, 재시작과 v2 후 보존, 암호 거부와 허용, stateless 차단, 새 저장소에서 초기화, 잘못된 파일·과대 크기·경로 거부, 동시 업로드, 설정·정적 자산. JS 문법 검사 통과. 브라우저에서 사진 목록·큰 사진·업로드 폼과 업로드된 사진 표시, v1/v2 배치를 확인했다.

## 실제 Rancher Desktop 검증

- Rancher Desktop 1.25.0, Docker 29.9.2, Kubernetes v1.34.5+k3s1.
- 노드 Ready, local-path 기본 StorageClass, WaitForFirstConsumer, Delete 정책.
- 단독 Pod와 7개 Deployment 환경을 실제 생성해 실행 상태 확인.
- ConfigMap 제목이 실제 앱 응답에 반영되는지 확인.
- Secret 암호가 틀리면 HTTP 403, 올바르면 HTTP 201.
- emptyDir: 업로드 사진 1장 → Pod 교체 → 업로드 사진 0장.
- PVC: 업로드 사진 1장 → Pod 교체 → 1장 유지, 사진 ID와 이미지 내용 동일.
- 기록: cluster-verification.json.

초기 실행 검증에서 ConfigMap/Secret 데이터 key와 참조 누락을 발견해 매니페스트를 수정했다. 앱 이미지의 변경 없이 실습 파일을 고쳤고, 수정 후 실제 응답으로 재검증했다.

v2를 실제 Rancher Desktop 통합 프로젝트에 배포해 v1→v2 응답 변경과 업로드 사진 1장 보존, 동일 이미지 내용을 확인했다. v2-verification.json에 기록했다. 모든 오류 주입·복구와 두 배포 전략의 요청 로그까지 전부 촬영 완료한 것은 아니므로 해당 강의 녹화 전 각 절차를 확인한다.

## 남겨둔 리소스

사용자가 직접 이어서 확인할 수 있도록 photo-gallery-* 실습 namespace를 남겼다. 실습 데이터는 자체 제작 샘플을 업로드한 검증용 사진이다. 정리는 k8s/README.md의 명시적인 namespace 목록을 사용한다. PVC 삭제는 업로드 사진을 제거할 수 있으므로 보존 확인 후 수행한다. 로컬 Python `.data`의 사용자 업로드 사진은 건드리지 않았다.
