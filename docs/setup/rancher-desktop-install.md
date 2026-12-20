# Rancher Desktop 설치 가이드

2강의 상세 설치 보충 자료입니다. 내 운영체제 부분을 따라 설치하고, 끝나면 [2강](../section-01/c02.md)으로 돌아오세요.

[공식 다운로드 페이지](https://rancherdesktop.io/) · [공식 OS별 설치 요구사항](https://docs.rancherdesktop.io/getting-started/installation/)

## 설치 순서

1. 아래에서 내 OS에 맞는 준비 사항을 확인합니다.
2. 공식 페이지에서 설치 파일을 받고 설치합니다.
3. 컨테이너 엔진은 **dockerd (moby)**를 선택하고 준비 완료까지 기다립니다.
4. 새 터미널에서 `docker version`의 Client·Server 출력을 확인합니다.

Kubernetes 기능은 뒤의 Kubernetes 실습에서 사용합니다. 지금은 별도 Kubernetes 설정을 진행하지 않아도 됩니다. 이미 켜져 있다면 그대로 두고 컨테이너 엔진 준비부터 확인합니다.

## Mac

### 1. 설치 파일 고르기

Apple 메뉴 → **이 Mac에 관하여**에서 칩 또는 프로세서를 확인합니다.

| 내 컴퓨터 | 선택할 파일 |
|---|---|
| Apple M 계열 칩 | macOS Apple Silicon용 |
| Intel 프로세서 | macOS Intel용 |

지원 OS 버전은 공식 설치 요구사항에서 확인합니다. 현재 공식 안내의 macOS 최소 버전은 13이며, 이후 바뀔 수 있으므로 설치할 버전의 안내를 확인하세요.

### 2. 설치하고 실행하기

1. 공식 페이지에서 맞는 DMG를 받습니다.
2. DMG를 열고 Rancher Desktop을 응용 프로그램 폴더로 옮깁니다.
3. 응용 프로그램 폴더에서 Rancher Desktop을 실행합니다.
4. 첫 실행 안내를 확인하고 필요한 설정을 진행합니다.
5. 엔진은 **dockerd (moby)**를 선택합니다. 초기 준비가 끝날 때까지 기다립니다.

## Windows — 가상화와 WSL 준비부터 확인

### 1. 지원 환경 확인

최신 Rancher Desktop의 공식 Windows 요구사항을 먼저 확인하세요. 현재 공식 안내는 최신 업데이트가 적용된 Windows 11 또는 Windows Server 2025를 명시합니다. WSL 자체의 지원 OS와 Rancher Desktop의 지원 OS는 구분해서 확인합니다.

### 2. 가상화가 켜져 있는지 확인

작업 관리자 → **성능 → CPU**에서 **가상화: 사용**인지 확인합니다.

사용 안 함이면 컴퓨터를 재시작해 BIOS/UEFI에서 CPU 가상화를 활성화합니다. 설정 이름은 제조사에 따라 Intel Virtualization Technology·VT-x·AMD-V·SVM 등으로 표시될 수 있습니다. 진입 방법과 설정 위치는 PC 제조사 안내를 확인하세요.

가상화가 꺼져 있으면 WSL 2가 정상 실행되지 않을 수 있으므로, 앱 재설치보다 이 항목을 먼저 확인합니다. [Microsoft의 WSL 문제 해결 안내](https://learn.microsoft.com/windows/wsl/troubleshooting)를 참고하세요.

### 3. WSL 설치

이미 WSL 2가 준비되어 있다면 설치 명령을 반복하지 말고 상태를 확인합니다. 처음 준비하는 경우 **PowerShell을 관리자 권한으로 실행**하고 다음 명령을 입력합니다.

```powershell
wsl --install
```

| 구성 | 뜻 |
|---|---|
| `wsl` | Windows의 Linux 실행 환경을 관리하는 명령 |
| `--install` | 필요한 WSL 기능과 기본 Linux 배포판 설치 |

안내에 따라 설치한 다음 컴퓨터를 재시작합니다. Microsoft의 기본 설치는 Ubuntu 배포판도 설치합니다. 초기 실행 안내가 나오면 화면의 안내에 따라 진행합니다.

[Microsoft 공식 WSL 설치 안내](https://learn.microsoft.com/windows/wsl/install)

### 4. WSL 상태 확인

재부팅 후 PowerShell에서 확인합니다.

```powershell
wsl --status
wsl --version
```

| 명령 | 확인할 내용 |
|---|---|
| `wsl --status` | 기본 배포판·기본 WSL 버전 등 현재 설정 |
| `wsl --version` | 설치된 WSL과 커널 구성 요소의 버전 |

업데이트가 필요하면 다음 명령을 실행하고, 재부팅 안내가 나오면 따라주세요.

```powershell
wsl --update
```

`--update`는 WSL 구성 요소를 갱신합니다. 구형 WSL에서 옵션을 인식하지 못하거나 설치가 실패하면 공식 문제 해결 안내를 확인합니다. 기본 WSL 버전이 1로 표시되는 환경은 공식 WSL 2 설정 안내에 따라 준비한 뒤 다음 단계로 진행하세요.

### 5. Rancher Desktop 설치

1. 공식 다운로드 페이지에서 지원되는 Windows 설치 파일을 받습니다.
2. 설치 프로그램을 실행하고 라이선스·권한 안내를 확인합니다.
3. 설치가 끝나면 Rancher Desktop을 실행합니다.
4. 컨테이너 엔진은 **dockerd (moby)**를 선택합니다.
5. 초기 다운로드와 실행 준비가 끝날 때까지 기다립니다.

## Linux

1. 공식 설치 안내에서 내 배포판과 CPU 지원 여부를 확인합니다.
2. 가상화 지원과 `/dev/kvm` 접근 조건을 준비합니다. 필요한 권한 설정은 공식 Linux 설치 안내를 따릅니다.
3. 배포판에 맞는 DEB·RPM·AppImage 등의 공식 설치 방법으로 설치합니다.
4. Rancher Desktop을 실행하고 **dockerd (moby)**를 선택합니다.

[Linux 공식 설치 절차](https://docs.rancherdesktop.io/getting-started/installation/#linux)

## 설치 완료 확인

터미널을 새로 열어 실행합니다. Mac·Linux는 터미널, Windows는 PowerShell에서 확인할 수 있습니다.

```sh
docker version
```

`docker`는 컨테이너 명령 도구, `version`은 버전 정보 조회입니다. **Client와 Server가 모두 표시되면** 명령 도구가 컨테이너 엔진에 연결된 상태입니다. Client만 나오고 연결 오류가 있으면 아직 준비가 끝난 것이 아닙니다.

| 증상 | 확인할 순서 |
|---|---|
| docker 명령을 찾지 못함 | 앱 설치·명령 도구 경로 설정 확인 → 터미널 다시 열기 |
| Server 연결 오류 | Rancher Desktop 실행 → dockerd(moby) 선택 → 준비 완료 여부 확인 |
| Windows에서 Linux 환경 실행 실패 | CPU 가상화 → WSL 설치·업데이트 → 재부팅 순서 확인 |
| 다른 Docker 도구를 쓰던 환경 | 2강의 “처음 한 번 연결 선택” 도움말 확인 |

이 가이드는 공식 설치 절차를 기반으로 정리했습니다. 강사의 실제 확인 환경은 Mac이며, Windows·Linux 모든 조합을 직접 설치 검증한 자료는 아닙니다. 화면 이름과 지원 조건은 설치 버전에 따라 달라질 수 있습니다.

[설치가 끝났다면 2강으로 돌아가기](../section-01/c02.md)
