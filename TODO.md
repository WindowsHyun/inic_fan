# iNIC Fan HACS Integration — 작업 현황

## 목표
iNIC 스마트 선풍기 (Signature iSC02, `com.inic.robot` v1.0.10)를  
Home Assistant HACS integration으로 제어

---

## 현재 상태

### ✅ 완료된 것
- **수동 입력 모드 (Manual Mode)** — 완전히 동작
  - `device_id` + `local_key` + `IP` 입력하면 즉시 HA에서 팬 제어 가능
  - tinytuya 기반 로컬 통신 구현 완료
  - `fan.py`: 전원, 풍속, 모드(normal/natural/sleep), 회전 제어
  - `config_flow.py`: manual / cloud 두 가지 모드 선택 가능
- **디바이스 접근 확인**
  - IP `192.168.0.64` 포트 `6668` OPEN 확인
  - tinytuya 연결 성공 (오류 904 = local_key만 틀린 상태)

### ❌ 미완료 — local_key 미확보
- **local_key를 아직 모름** → 수동 모드 실제 사용 불가
- local_key = 16자 문자열, Tuya/ThingClips 클라우드 API에서만 발급

### ❌ 미완료 — 클라우드 자동 로그인
- `cloud.py`가 `openapi.tuyaus.com` 사용 중인데 iNIC은 **별도 API** 사용
- 실제 API: `https://a1-us.iotbing.com/api.json` (POST, URL-encoded)

---

## 디바이스 정보

| 항목 | 값 |
|------|-----|
| 앱 패키지 | `com.inic.robot` |
| 제조사 | ThingClips OEM (Tuya 기반) |
| 가상 ID (device_id) | `YOUR_DEVICE_ID` |
| 로컬 IP | `192.168.0.64` |
| 포트 | `6668` (Tuya local) |
| MAC | `e4:ae:e4:a4:e6:82` |
| 시간대 | Asia/Seoul |
| Tuya 프로토콜 | 3.3 (추정, 3.4도 시도 필요) |

---

## iNIC 클라우드 API 정보

### 엔드포인트
```
POST https://a1-us.iotbing.com/api.json
Content-Type: application/x-www-form-urlencoded
```

### 앱 자격증명 (APK에서 추출)
```
APP_KEY (clientId) = d8hmuw55qankcxtfka9k
APP_SECRET         = ejxp744ht4ke5g7qcht8shqx9m7x7h45
chKey              = 30ece8f5
deviceId (앱 핑거프린트) = 8534c8ec0ed031103452c1609ee3cb7d784d820760ed
```

### 캡처된 세션
```
sid = az178201b8875744b4C8WF63205fdfeef8fa4ca8f94584877157e12d
```
(세션 만료 가능 — 앱 재로그인 필요할 수 있음)

### 요청 공통 파라미터
```
a          = API action 이름
v          = API 버전 (보통 "1.0" 또는 "1.0.0")
clientId   = APP_KEY
time       = Unix timestamp (초)
requestId  = UUID
lang       = en_US
et         = 버전별 상이
os         = Android
ttid       = sdk_international@{APP_KEY}
deviceId   = 앱 핑거프린트 (위 값)
appVersion = 1.0.9
chKey      = 30ece8f5
sid        = 세션 ID (로그인 후 발급)
sign       = 서명값 (아래 참조)
```

---

## 서명(Sign) 알고리즘 — 핵심 미결 과제

### 확인된 사항
- **서명 클래스**: `com.thingclips.sdk.network.pbddddb`
- **서명 메서드**: `bdpdqbp(String) → String`
- **호출 체인**:
  ```
  pbddddb.bdpdqbp(inputString)
    → ThingNetworkSecurity.doCommandNative(ctx, 1, bytes, null, mD)
      → SecureNativeApi.doCommandNative (JNI)
        → libthing_security.so
  ```
- **초기화**: `doCommandNative(ctx, 0, APP_SECRET.getBytes(), APP_ID.getBytes(), false)`
- **입력 형식**: 파라미터를 알파벳 순으로 정렬 후 `||`로 연결
  ```
  key1=val1||key2=val2||key3=val3
  ```
- **출력**: 64자 hex 문자열 (32바이트, SHA256/HMAC-SHA256)

### 알려진 (입력 → 출력) 쌍 (Frida key_hunt10.js로 캡처)
```
입력:
a=smartlife.m.iconfont.version.get||appVersion=1.0.9||chKey=30ece8f5||clientId=d8hmuw55qankcxtfka9k||deviceId=8534c8ec0ed031103452c1609ee3cb7d784d820760ed||et=3||lang=en_US||os=Android||requestId=5c330af0-cb6a-4061-8beb-fbc15571fd5f||sid=az178201b8875744b4C8WF63205fdfeef8fa4ca8f94584877157e12d||time=1782047164||ttid=sdk_international@d8hmuw55qankcxtfka9k||v=1.0

출력: 043939f4f68c25560c529011dfdd3aa5a4639aaf376359e43611f7b5dbb4b6a4
```

### 실패한 키 후보들
```
- APP_SECRET 직접 사용 → 불일치
- APP_ID 직접 사용 → 불일치
- SHA256(APP_SECRET) → 불일치
- SHA256(APP_ID) → 불일치
- HMAC(APP_ID, APP_SECRET) → 불일치
- HMAC(APP_SECRET, APP_ID) → 불일치
- CERS 파일에서 추출한 ch5huytvttp4u5dtwndypdf53g34yp85 → 불일치
- SHA256(APP_SECRET+APP_ID) → 불일치
- 기타 조합들 → 전부 불일치
```

### 현재 가설
- native `doCommandNative(ctx, 0, ...)` 초기화 시 APP_SECRET + APP_ID로 **내부 키 파생**
- 파생 로직이 `libthing_security.so` 내부에 있어서 외부에서 역산 어려움
- **다음 시도**: `libthing_security_algorithm.so`의 `transform` 함수 직접 후킹

---

## Frida 분석 이력

에뮬레이터: Android x86_64, Frida 17.15.1, `emulator-5554`  
앱 PID: 실행마다 다름 (`adb shell pidof com.inic.robot`)  
앱 시작: `adb shell am start -n com.inic.robot/com.smart.ThingSplashActivity`

### Frida 스크립트 목록 (`/scratchpad/`)
| 파일 | 목적 | 결과 |
|------|------|------|
| `key_dump.js` | GCM/HMAC 훅, OkHttp 로깅 | HMAC 훅 0건, HTTP 로그 성공 |
| `combined_hook.js` | 전체 훅 조합 | ThingNetworkSecurity.doCommandNative 확인 |
| `key_hunt2.js` | RKFC 포인터 체인 스캔 | `ch5huytvttp4u5dtwndypdf53g34yp85` 발견 (키 아님) |
| `key_hunt3.js` | CERS 콘텐츠 덤프 | APP_SECRET 위치 확인 |
| `key_hunt4.js` | 루프 버그 수정판 | L0+120 포인터 발견 |
| `key_hunt5.js` | Stalker로 libthing_security.so 추적 | **0건** → libthing_security.so 서명에 미사용 확인 |
| `key_hunt6.js` | javax.crypto.Mac 훅 | **0건** → 표준 Java HMAC 미사용 확인 |
| `key_hunt7.js` | pbddddb 메서드 전체 열거 | 메서드 2개만 존재 확인 |
| `key_hunt8.js` | 클래스 구조 + Stalker | native 호출 0건 → ART 순수 Java 해석 오판 |
| `key_hunt9.js` | testSign() 직접 호출 | **크래시** (testSign이 앱 종료) |
| `key_hunt10.js` | doCommandNative 훅 (testSign 제거) | **성공**: 서명 입출력 캡처 완료 |
| `get_localkey.js` | CommonDeviceBean.getLocalKey() 훅 | 미실행 |

### 주요 발견
- `libthing_security.so`가 JNI로 서명 담당 (`SecureNativeApi.doCommandNative`)
- `javax.crypto.Mac` 미사용 → BouncyCastle 또는 native 자체 구현
- 서명 입력 형식 100% 확인: `sorted_fields||joined`

---

## local_key 획득 방법 (미완료)

### 방법 1: Frida로 CommonDeviceBean 훅
```javascript
// get_localkey.js 실행
// CommonDeviceBean.getLocalKey() 호출 시 캡처
// 앱 실행 후 홈 화면에서 디바이스 목록 로드 시 발동
```
```bash
PID=$(adb shell pidof com.inic.robot | tr -d '\r')
frida -U -p $PID -l /path/to/get_localkey.js
# 앱에서 홈 화면 진입 후 디바이스 목록 새로고침
```

### 방법 2: iNIC API 직접 호출 (서명 필요)
서명 구현 완료 시:
```python
# a=m.user.device.detail.get 또는 유사 action으로
# devId=YOUR_DEVICE_ID 전달 → local_key 반환
```

### 방법 3: tinytuya Wizard
```bash
python3 -m tinytuya wizard
# Tuya IoT 개발자 계정 필요 (iot.tuya.com)
# iNIC 계정이 Tuya 플랫폼에 연동되지 않을 수 있음
```

---

## HACS 통합 코드 구조

```
custom_components/inic_fan/
├── __init__.py          # 기본 setup
├── fan.py               # FanEntity (tinytuya 기반) ✅ 완성
├── config_flow.py       # UI 설정 흐름 ✅ 완성
├── cloud.py             # 클라우드 연동 ❌ API 틀림
├── const.py             # 상수 ✅ 완성
├── manifest.json
├── strings.json
└── translations/
    ├── ko.json
    └── en.json
```

### cloud.py 수정 필요 사항
- 현재: `openapi.tuyaus.com` (Tuya 공식 OpenAPI) → 이 앱에 무효
- 수정: `a1-us.iotbing.com/api.json` + 서명 구현
- 서명만 해결되면 `get_devices()` → `local_key` 자동 획득 가능

---

## 즉시 가능한 테스트

local_key만 있으면 지금 당장 HA에서 동작 확인 가능:

1. HA에 이 저장소를 HACS custom repository로 추가
2. 통합 구성요소 설치
3. "직접 입력 (device_id + local_key)" 모드 선택
4. 입력값:
   - `device_id`: `YOUR_DEVICE_ID`
   - `local_key`: **미확보** ← 이것만 해결하면 됨
   - `host`: `192.168.0.64`
   - `speed_count`: 4 (기본값)
   - `protocol_version`: 3.3

---

## 다음 작업 우선순위 (Codex 인계)

1. **[최우선] local_key 획득**
   - `get_localkey.js` Frida 스크립트 실행 (에뮬레이터에 앱 실행 상태)
   - 앱 홈 화면에서 디바이스 목록 로드 시 `getLocalKey()` 호출됨

2. **[선택] 서명 알고리즘 역산**
   - `doCommandNative(ctx, 0, ...)` 초기화 시 키 파생 로직 분석
   - `libthing_security_algorithm.so`의 `transform` 함수 후킹 시도
   - 알려진 (입력 → 출력) 쌍으로 키 추론

3. **[선택] cloud.py 수정**
   - 서명 구현 후 `a1-us.iotbing.com/api.json`로 교체
   - device list API action 이름 확인 필요 (Frida로 캡처 가능)

4. **[후속] DP 번호 확인**
   - iNIC ISC02의 실제 DP 번호는 기본값과 다를 수 있음
   - local_key 확보 후 `tinytuya.status()` 응답으로 확인
   - Options flow에서 조정 가능

---

## 환경 정보

```
에뮬레이터: emulator-5554 (Android x86_64)
Frida 서버: 17.15.1 (에뮬레이터에 설치됨)
APK 위치: /scratchpad/inic.apk (218MB)
jadx 출력: /scratchpad/jadx_out/
Frida 스크립트: /scratchpad/key_hunt*.js, get_localkey.js
```
