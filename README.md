# 사진첩으로 배우는 쿠버네티스

나의 작은 사진첩을 실행하고 배포하면서 배우는 Kubernetes 입문 실습입니다. Rancher Desktop의 dockerd(moby) 엔진을 사용합니다.

**[35강 가이드 열기](https://skilleat-labs.github.io/k8s-photo-gallery/)** · **[30강 편성 대시보드](https://skilleat-labs.github.io/k8s-photo-gallery/assets/course-dashboard-30.html)** · [Docker Hub 이미지](https://hub.docker.com/r/skilleat/k8s-photo-gallery)

## 강의 기획실

[문제에서 시작하는 기획 캔버스](https://skilleat-labs.github.io/k8s-photo-gallery/assets/course-planning-canvas.html)에서 대상·문제·학습 후 변화를 자유롭게 검토할 수 있습니다. 기존 목차는 참고 자료입니다.

## 시작하기

1강은 사진첩 결과 미리보기입니다. 2~6강은 nginx:alpine으로 설치·컨테이너와 이미지 개념·이미지 주소·포트·정지와 복구를 배우고, 7~9강에서 Kubernetes를 준비합니다. 10강부터 사진첩을 Kubernetes에 실제 배포합니다.

- [2강: Rancher Desktop 설치와 첫 실행](https://skilleat-labs.github.io/k8s-photo-gallery/section-01/c02/)
- [사진첩 앱 실행 방법](photo-gallery/README.md)
- [Kubernetes 실습 매니페스트](photo-gallery/k8s/README.md)

## 구성

- `docs/`: 섹션별 대본·실습 명령·퀴즈. 현재 강사용 촬영 메모도 포함합니다.
- `photo-gallery/`: 앱 소스·Dockerfile·샘플 이미지·Kubernetes 실습 파일
- `mkdocs.yml`: 가이드 구성
- `.github/workflows/pages.yml`: main 변경 시 Pages 자동 게시

녹음·영상·개인 업로드 사진은 포함하지 않습니다. 예제 Secret 값은 강의용 값입니다.

## 가이드 로컬 실행

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m mkdocs serve
```

```sh
python -m mkdocs build --strict
```

가이드 전체 빌드를 확인했습니다. 모든 강의의 실습을 이번 게시에서 재실행한 것은 아닙니다. 2~6강을 nginx로 개편했으며 나머지 강의의 말투와 촬영 리허설 검토는 이어집니다.
