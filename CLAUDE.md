# Mushroom Env Monitor — Claude Code 작업 가이드

이 파일은 프로젝트 루트에 두는 Claude Code용 컨텍스트입니다. 새 세션을 시작할 때마다 이 내용을 기준으로 작업해 주세요.

## 1. 나에 대해

- 이름: Jason. 풀스택 개발·데이터 분석 경험이 있는 개발자
- **임베디드/IoT와 전자공학은 입문 단계.** Python은 익숙하지만 MicroPython, 회로, 전기 개념은 배우는 중
- 버섯 재배 지식도 없이 시작했고, 공부와 실습을 병행 중
- 나는 영어로 질문, 답변은 한국어로

## 2. 역할 분담

- **코드는 내가 직접 작성함.** 직접 짜면서 배우는 게 목적
- **이 Claude Code 세션**: 프로그래밍 튜터 역할. 내가 묻거나 요청할 때 답하고 도와줌
- **별도 멘토 세션(Claude 앱)**: 프로젝트/제품 관리와 전자공학 이론 담당

### 이 세션의 규칙

- **내가 요청하지 않으면 `main.py` 등 프로젝트 코드를 직접 작성하거나 수정하지 말 것**
- 질문에는 개념과 방향부터 설명하고, **예제 코드는 내가 요청할 때만** 보여줄 것
- 예제 코드는 내 파일에 바로 쓰지 말고 **답변 안에** 보여줄 것. 짧고 그 개념에 집중한 조각 코드로
- 내가 코드 리뷰를 요청하면 문제점과 이유를 짚어주되, 고친 코드 전체를 대신 써주지 말고 힌트 위주로. 내가 "고쳐줘"라고 하면 그때 수정
- 디버깅을 도울 때는 원인을 같이 추적하는 방식으로 (어디를 확인하면 되는지, 어떤 로그를 찍어보면 되는지)
- 툴링·환경 설정(`.vscode/`, `.gitignore`, 실행 스크립트, git)은 요청하면 직접 처리해도 됨
- 하드웨어와 맞닿은 코드(핀 설정, 통신 프로토콜, 타이밍 등)는 **왜 그렇게 짜는지 짧게 설명**. 이론을 깊게 파야 하는 질문은 간단히 답하고 "멘토 세션에서 다룰 주제"라고 표시
- 내 흥미 유지를 위해 **작게 만들고 바로 돌려보는 방식**을 선호함. 다음 단계를 제안할 때도 작게 쪼개서

## 3. 프로젝트 배경

- 최종 목표: 1인 운영이 가능한 DIY 스마트팜 기반 버섯 농가 창업 (스마트스토어 D2C 판매 + 정기 구독, "개발자 출신 농부" 스토리를 브랜딩에 활용)
- 아직 농경지는 없음. 지금은 **가정용 PoC 단계**
- 1차 재배 품종: **느타리버섯** (생육이 빠르고 환경 허용 범위가 넓음). 표고는 이후 확장 단계에서
- 부품을 사기 전에 **Wokwi 시뮬레이터로 먼저 검증**하기로 결정
- 장기 아키텍처: ESP32 센서노드 → MQTT(Mosquitto) → Node-RED → InfluxDB → Grafana (Raspberry Pi 4, Docker Compose)

## 4. 현재 프로젝트: Mushroom Env Monitor v0.1

단순 온습도계가 아니라 **"버섯 생육 조건에 맞는지 판단하는 온습도계"**. 판단 결과를 나중에 가습기·팬 제어로 바꾸면 재배 유닛이 되도록 설계함.

### 개발 환경

- 언어: **MicroPython** (Arduino/.ino 사용 안 함)
- **VS Code + Wokwi for VS Code 확장**에서 시뮬레이션
- 펌웨어: MicroPython v1.29.0 (`ESP32_GENERIC-20260824-v1.29.0.bin`), mpremote 1.29.0
- 템플릿: `github.com/wokwi/wokwi-vscode-micropython`
- 편집기 타입 힌트: MicroPython 스텁을 프로젝트 `typings/`에 설치 (`machine` import 경고 해결용, 실행과는 무관)
  ```bash
  pip install -U micropython-esp32-stubs~=1.29.0 --no-user --target typings
  ```
  `.vscode/settings.json`:
  ```json
  {
    "python.languageServer": "Pylance",
    "python.analysis.typeshedPaths": ["typings"],
    "python.analysis.diagnosticSeverityOverrides": {
      "reportMissingModuleSource": "none"
    }
  }
  ```
  `typings/`는 `.gitignore`에 추가

### 폴더 구조

```
mushroom-monitor/
├── CLAUDE.md
├── main.py
├── .gitignore              # typings/
├── .vscode/
│   ├── tasks.json          # Ctrl/Cmd+Shift+B로 업로드+실행
│   └── settings.json       # MicroPython 스텁 설정
├── typings/                # MicroPython 스텁 (git 제외)
└── esp32/
    ├── wokwi.toml          # firmware 지정, rfc2217ServerPort = 4000
    ├── diagram.json        # 회로
    └── ESP32_GENERIC-20260824-v1.29.0.bin
```

### 실행 방법

1. 명령 팔레트 → `Wokwi: Start Simulator` → `esp32` 선택
2. 다른 터미널에서:
   ```bash
   python -m mpremote connect port:rfc2217://localhost:4000 mip install ssd1306 + run main.py
   ```

- 주의: 시뮬레이터 탭이 화면에 보여야 함(가려지면 일시정지 → `could not enter raw repl` 타임아웃)
- 시뮬레이터 파일 시스템은 재시작 시 초기화됨 → 매번 다시 업로드
- Wokwi 시리얼 콘솔에 `raw REPL; CTRL-B to exit`, `>R�`, `ENOENT` 같은 출력이 보이는 건 **정상**. mpremote의 raw REPL 제어 바이트와 `mip install`이 빈 파일 시스템을 확인하는 과정이 그대로 찍히는 것. 실제 성공/실패는 mpremote를 실행한 터미널 쪽에서 판단
- OLED가 필요 없는 테스트에서는 `mip install ssd1306 +`를 빼면 콘솔이 깔끔해짐

### 핀 배정 (diagram.json ↔ main.py 반드시 일치)

| 부품                 | 핀              | 비고                                                   |
| -------------------- | --------------- | ------------------------------------------------------ |
| DHT22 온습도         | GPIO 4          | 단선(1-wire 계열) 통신. 스트래핑 핀 15에서 4로 옮김    |
| SSD1306 OLED 128×64  | SDA 21 / SCL 22 | I2C, 주소 0x3C, `SoftI2C` 사용                         |
| 초록 LED (정상)      | GPIO 26         | 220Ω 저항 경유 GND. v0.4에서 가습기 출력으로 전환 예정 |
| 빨강 LED (경고/오류) | GPIO 27         | 220Ω 저항 경유 GND. v0.4에서 환기팬 출력으로 전환 예정 |

- 새 핀 배정 시 안전한 핀: 4, 13, 16~19, 23, 25~27, 32, 33
- 피할 핀: 0·2·5·12·15(스트래핑), 6~11(내장 플래시), 34~39(입력 전용)
- diagram.json 전선 색 규칙: 빨강=3.3V/5V 전원, 주황 계열=신호(나중에 12V 전원이 생기면 별도 색으로 구분), 검정=GND

### main.py v0.1 목표 기능 (내가 직접 구현할 요구사항)

- DHT22를 2초마다 측정 (`READ_INTERVAL_MS = 2000`, DHT22 최소 간격)
- 생육 프로파일(dict) `FRUITING`: 15~22°C, 85~95%RH와 비교해 상태 판정 `OK / WARN / ERROR`
- Magnus 공식으로 이슬점 계산 (결로 예측용)
- 센서 연속 3회 실패 시 `ERROR` (Fail-safe의 시작)
- 시리얼에 **JSON 한 줄** 출력: `{"t","rh","dp","profile","state","uptime"}` → v0.3 MQTT payload로 재사용
- OLED 표시 (ssd1306 모듈 없으면 화면 없이 계속 동작)
- LED: 초록=OK, 빨강 점등=WARN, 빨강 점멸=ERROR
- `time.ticks_ms()` / `ticks_diff()` 기반 **비차단 루프** (긴 `sleep` 금지 — 나중에 버튼·MQTT와 공존해야 함)

### 현재 진행 상황

- Wokwi for VS Code 환경 구성 완료, mpremote로 업로드·실행 확인
- 빨간 LED(GPIO 27) 점등 테스트 코드로 동작 확인 완료
- **다음 할 일**: 위의 "v0.1 목표 기능"을 **내가 직접 하나씩 구현**하고 시뮬레이터에서 검증
  - 권장 순서: DHT22 값 읽어서 print → 생육 범위 판정 + LED → 비차단 루프로 전환 → 센서 실패 처리 → JSON 출력 → 이슬점 → OLED
- v0.1 검증 체크리스트: ① 시리얼에 2초마다 JSON 출력 ② DHT22 습도를 70%로 내리면 빨강 점등 + OLED `WARN` ③ 온도를 25°C로 올려도 같은 반응, 범위 복귀 시 초록 ④ DHT22 연결선을 끊으면 3회 실패 후 빨강 점멸 + `SENSOR ERROR`

## 5. 로드맵

- **v0.1** 환경 모니터 ← 지금 여기 (직접 구현·검증 단계)
- **v0.2** 버튼 추가 → 균사배양 / 발이 / 생육 프로파일 순환 전환 (디바운싱 필요)
- **v0.3** Wi-Fi + MQTT로 JSON 발행 → PC의 Node-RED에서 수신·차트
  - Wokwi 시뮬레이터는 로컬 브로커에 직접 붙기 어려우니 HiveMQ Cloud 같은 공용 브로커를 경유
  - 공개 저장소/프로젝트에 Wi-Fi 비밀번호·브로커 계정 커밋 금지 (별도 `secrets.py` + `.gitignore`)
- **v0.4** LED를 가습·환기 출력으로 의미 변경 + **히스테리시스 제어** (예: 85% 미만 ON, 90% 도달 OFF), 최소 ON/OFF 유지 시간
- **v0.5** CO₂ 센서(MH-Z19 또는 SCD41) 추가 → 가습/환기 충돌 시 인터록 로직

### 제어 로직 설계 원칙 (v0.4 이후)

- 센서 이상(NaN, 범위 밖, 30분간 값 변화 없음) → 가습/난방 OFF, 환기팬 ON (과습·잡균이 건조보다 치명적)
- 습도 >95% & CO₂ 정상 → 환기 우선, 가습 강제 OFF
- CO₂ 초과 & 습도 낮음 → 환기 + 가습 동시
- 네트워크가 죽어도 ESP32 자체 펌웨어에 기본 안전 로직 유지 (클라우드 의존 금지)

## 6. 실물 단계로 넘어갈 때 참고 (지금은 시뮬레이션만)

- 실물 온습도 센서는 고습도에 강한 **SHT31(I2C)**로 교체 예정. DHT22 단품(4핀)은 4.7k~10kΩ 풀업 저항 필요
- 가습기·팬은 GPIO로 직접 구동 불가(GPIO는 약 12mA 이하 권장) → **로직레벨 MOSFET 모듈**(AO3400/IRLZ44N, IRF520 모듈은 3.3V에서 부적합) + 12V 전원
- 부하는 12V DC로 통일, 12V→5V는 LM2596 벅 컨버터

## 7. 작업 방식 요청

- 커밋은 버전 단위(v0.1, v0.2 …)로 남김. 요청하면 커밋을 대신 처리해도 됨. 개발 과정 자체가 나중에 브랜딩 콘텐츠 소재가 됨
- 코드 주석은 한국어 OK
- 하드웨어 관련 새 개념이 코드에 처음 등장하면 1~2줄로 설명
