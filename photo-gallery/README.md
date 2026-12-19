# 나의 작은 사진첩 — Kubernetes 입문 실습 앱

사진 올리기·목록·크게 보기 기능을 가진 독립 이미지 갤러리입니다. 기본 샘플과 직접 올린 사진을 구분해 실행·배포·설정·저장소를 배웁니다.

## 바로 실행

이 폴더에서 실행합니다. 현재 컴퓨터에는 Pillow가 준비되어 있습니다.

```sh
./start.sh
```

<http://127.0.0.1:8080>에서 사진을 올려보세요. `examples/first-photo.jpg`를 써도 됩니다. Python 3.10 이상을 권장하며 Pillow가 없는 환경에서는 먼저 다음과 같이 설치합니다.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
./start.sh
```

기본 start.sh는 persistent 모드이고 `.data/photos.db`에 업로드 사진 바이트와 제목을 함께 저장합니다. Ctrl+C 후 같은 폴더에서 재실행하면 직접 올린 사진도 남습니다. 기본 수신 주소는 로컬 루프백입니다.

### v2 디자인 비교

```sh
./start.sh --preview-version v2 --port 8082
```

<http://127.0.0.1:8082>에서 v2의 큰 첫 사진과 새로운 배치를 확인합니다. 같은 `.data`를 쓰므로 같은 사진으로 비교할 수 있습니다. 이 명령은 화면 확인용 로컬 미리보기이며 Kubernetes 이미지 교체의 증거로 쓰지 않습니다. 실제 v2 이미지는 빌드된 VERSION이 v2입니다.

### 설정과 사진 추가 암호

```sh
ALBUM_TITLE='우리 가족 사진첩' ALBUM_DESCRIPTION='함께한 순간들을 모아요' ACCENT_COLOR='#b36c42' UPLOAD_PASSWORD='gallery-classroom' ./start.sh
```

암호를 설정하면 사진 업로드 폼에 입력칸이 나타납니다. 잘못된 암호는 거부하고 올바른 값만 받습니다. 실습용 공유 암호 기능이며 사용자 로그인 시스템은 아닙니다. 원문은 화면·API·로그에 표시하지 않습니다. 개인 계정 비밀번호는 쓰지 않습니다.

Windows PowerShell:

```powershell
$env:STORAGE_MODE="persistent"
$env:ALBUM_TITLE="우리 가족 사진첩"
python app.py
```

## 두 가지 모드

| 모드 | 동작 | 강의에서 쓰는 곳 |
|---|---|---|
| stateless | 기본 샘플 조회·크게 보기, 업로드 비활성 | 컨테이너·Pod·복제·배포 전략 |
| persistent 앱 모드 + emptyDir | 업로드 가능, 새 Pod에서는 추가 사진 사라짐 | 임시 볼륨 수명 |
| persistent 앱 모드 + PVC | 같은 PVC의 새 Pod에서 추가 사진 유지 | 사진 영속 저장·통합 |

기본 샘플 6장은 이미지에 포함된 자체 제작 일러스트입니다. 새 Pod에서 샘플이 보인다는 사실은 업로드 사진이 보존됐다는 증거가 아닙니다. 반드시 직접 올린 사진의 제목·목록·실제 큰 이미지로 확인합니다.

## Docker Hub 이미지

- `skilleat/k8s-photo-gallery:v1`: 3열 사진 목록.
- `skilleat/k8s-photo-gallery:v2`: 첫 사진을 크게 강조하는 새 배치.
- Linux amd64·arm64를 빌드해 같은 태그로 제공합니다. 게시 digest와 검증 상태는 [릴리스 기록](RELEASE.md)을 참고합니다.

Rancher Desktop에서 Container Engine을 **dockerd(moby)**로 선택합니다. 이후 Docker 명령은 `docker run`, `docker ps`처럼 입력합니다. 다른 엔진을 쓰던 환경만 `docker context use rancher-desktop`으로 기본 연결을 한 번 맞춥니다.

```sh
docker pull skilleat/k8s-photo-gallery:v1
docker run --rm --name gallery-demo -p 127.0.0.1:8081:8080 skilleat/k8s-photo-gallery:v1
```

위 실행은 stateless입니다. 사진을 직접 올리려면 이름 있는 볼륨을 사용합니다.

```sh
docker volume create photo-gallery-data
docker run --rm --name gallery-store -p 127.0.0.1:8081:8080 -e STORAGE_MODE=persistent -v photo-gallery-data:/data skilleat/k8s-photo-gallery:v1
```

사진을 올리고 종료한 뒤 같은 볼륨을 붙인 v2로 실행하면 데이터와 디자인을 비교할 수 있습니다. 로컬 Python `.data`와 Docker 볼륨, Kubernetes PVC는 서로 다른 저장소입니다.

## 강의 연결

- [Rancher Desktop 설치·환경 안내](rancher-desktop.md)
- [단계별 Kubernetes·배포 전략 실습](k8s/README.md)
- [사진첩 35강 커리큘럼](https://skilleat-labs.github.io/k8s-photo-gallery/)
- [35강 수정 대본](https://skilleat-labs.github.io/k8s-photo-gallery/)

## 앱 계약

| 항목 | 용도 |
|---|---|
| ALBUM_TITLE | 사진첩 제목 |
| ALBUM_DESCRIPTION | 소개 문구 |
| ACCENT_COLOR | #RRGGBB 강조색 |
| APP_ENV | 접힌 실습 정보의 환경 표시 |
| UPLOAD_PASSWORD | 사진 추가 시 확인하는 실습용 암호 |
| STORAGE_MODE | stateless / persistent |
| DATA_DIR | photos.db 저장 디렉터리 |
| POD_NAME / POD_UID | Downward API로 전달하는 실행 식별 정보 |
| VERSION | 이미지 빌드에 포함되는 v1/v2 |

`GET /api/info`는 제목·버전·실행 정보와 암호 사용 여부를 반환합니다. `GET /api/photos`는 기본/업로드 사진을 구분한 목록이며 조회는 쓰기를 하지 않습니다. `POST /api/photos`는 multipart의 `photo`, `title`, `password`를 받습니다. 업로드 이미지는 검증 후 JPEG로 변환해 SQLite에 저장합니다. JPG·PNG·WebP 한 장 최대 8MB이며 삭제 기능은 넣지 않았습니다.

## 테스트

```sh
python3 -m unittest discover -s tests -v
node --check static/app.js
```

로컬 HTTP 테스트는 업로드·목록·이미지 조회·암호 거부·재시작과 v2 보존·임시 저장소 교체·stateless·잘못된 파일·동시 업로드를 검증합니다. 실제 클러스터 검증 결과는 cluster-verification.json과 RELEASE.md에 기록합니다.
