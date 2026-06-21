# 아이닉 선풍기 — Home Assistant 통합

아이닉 스마트 선풍기(iSC01, iSC02)를 Home Assistant에서 제어하는 HACS 커스텀 통합입니다.

**두 가지 설정 방법 지원**: 클라우드 자동 연동 또는 직접 입력(device_id + local_key + IP)

## 지원 기기

| 모델 | 풍속 단계 | 3D 진동 |
|------|-----------|---------|
| iSC01 | 10단 | ✓ |
| iSC02 | 4단 | ✓ |

## 설치

### HACS (권장)

1. HACS → 통합 → 우측 상단 메뉴 → **사용자 지정 저장소**
2. URL 입력, 카테고리: **통합** → 추가
3. HACS에서 "iNIC Fan" 검색 → 설치
4. Home Assistant 재시작

### 수동 설치

`custom_components/inic_fan/` 폴더를 HA의 `config/custom_components/`에 복사 후 재시작.

---

## 설정

**설정 → 기기 및 서비스 → 통합 추가 → iNIC Fan**

### 방법 1: 클라우드 자동 연동

iNIC 앱 이메일 + 비밀번호로 로그인 → 기기 자동 조회.

**1단계 — 로그인**

| 항목 | 설명 |
|------|------|
| 서버 지역 | 한국 → **America** |
| 이메일 | iNIC 앱 로그인 이메일 |
| 비밀번호 | iNIC 앱 비밀번호 |
| 국가 코드 | `82` (한국 기본값) |

**2단계 — 기기 선택**

| 항목 | 설명 |
|------|------|
| 기기 | 드롭다운에서 선풍기 선택 |
| IP 주소 | 자동 감지 시 빈칸, 실패 시 직접 입력 |
| 풍속 단계 수 | iSC01 → `10`, iSC02 → `4` |
| 프로토콜 버전 | 보통 `3.3` |

---

### 방법 2: 직접 입력 (클라우드 연동이 안 될 때)

**device_id**, **local_key**, **IP 주소**를 직접 입력합니다.

#### device_id / local_key 확인 방법

**방법 A — tinytuya 위저드 (권장)**

같은 네트워크에 선풍기가 있을 때:

```bash
pip install tinytuya
python -m tinytuya wizard
```

위저드가 Tuya IoT Platform 계정을 요청합니다:
1. [iot.tuya.com](https://iot.tuya.com) 에서 무료 계정 생성
2. **클라우드 → 프로젝트 생성** → 기기 연동
3. 위저드 지시를 따르면 `device_id`, `local_key`, `IP` 자동 추출

**방법 B — ADB 추출 (루팅된 Android 또는 에뮬레이터)**

루팅된 Android 기기에서 아래 명령으로 자격증명을 추출할 수 있습니다:

```bash
# 1. ADB 연결 후
adb shell am dumpheap $(adb shell pidof com.inic.robot) /data/local/tmp/heap.hprof
adb pull /data/local/tmp/heap.hprof

# 2. Python으로 분석
python3 -c "
import struct, re
data = open('heap.hprof', 'rb').read()
null_pos = data.index(b'\x00')
pos = null_pos + 13
strings = []
while pos < len(data) - 9:
    tag = data[pos]; pos += 5
    length = struct.unpack('>I', data[pos:pos+4])[0]; pos += 4
    if tag == 0x01 and length > 4:
        try: strings.append(data[pos+4:pos+length].decode('utf-8', errors='replace'))
        except: pass
    pos += length
# device_id: 22자 영숫자
# local_key: 16자 소문자 hex
for s in strings:
    if re.match(r'^[0-9a-z]{16}$', s): print('key?', s)
    if re.match(r'^[a-z0-9]{22}$', s): print('devid?', s)
"
```

**방법 C — 공유기 DHCP + tinytuya 스캔**

IP 주소는 공유기 관리 화면에서 `SL-INIC` 또는 Tuya 관련 기기를 찾으면 됩니다.

```bash
python -c "import tinytuya; print(tinytuya.deviceScan())"
```

#### 직접 입력 단계

| 항목 | 설명 |
|------|------|
| 기기 ID | 22자 영숫자 (device_id) |
| 로컬 키 | 16자 문자열 (local_key) |
| IP 주소 | 선풍기 LAN IP (빈칸이면 자동 탐색) |
| 기기 이름 | HA에 표시될 이름 |
| 풍속 단계 수 | iSC01 → `10`, iSC02 → `4` |
| 프로토콜 버전 | 보통 `3.3` |

> **팁**: 공유기에서 선풍기 MAC 주소에 고정 IP를 할당하면 IP 변경 문제를 방지할 수 있습니다.

---

## 지원 기능

- 전원 켜기/끄기
- 풍속 조절 (%)
- 모드: 일반 / 자연풍 / 수면
- 수평 · 수직 진동
- 어린이 잠금

---

## 데이터 포인트 (DP) 기본값

기기에 따라 DP 번호가 다를 수 있습니다. 동작하지 않을 경우 **통합 카드 → 구성(Configure)**에서 수정하세요.

| 기능 | 기본 DP |
|------|---------|
| 전원 | 1 |
| 모드 | 2 |
| 풍속 | 3 |
| 수평 진동 | 8 |
| 수직 진동 | 9 |
| 어린이 잠금 | 12 |

---

## 트러블슈팅

- **연결 실패**: HA와 선풍기가 같은 네트워크(2.4GHz)에 있어야 합니다.
- **기기 목록 비어있음**: iNIC 앱에서 기기가 정상 등록되어 있는지 확인하세요.
- **상태 업데이트 안 됨**: 폴링 주기 30초. 즉시 갱신은 기기 카드의 새로고침 버튼 사용.
- **DP 불일치**: 통합 카드 → 구성에서 DP 번호를 조정하세요.
