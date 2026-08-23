# 아이닉 선풍기 — Home Assistant 통합

아이닉 스마트 선풍기(iSC01, iSC02)를 Home Assistant에서 로컬 제어하는 HACS 커스텀 통합입니다.

클라우드 로그인은 사용하지 않습니다. `device_id`, `local_key`, `IP`를 직접 입력합니다.

## 지원 기기

| 모델 | 풍속 단계 | 비고 |
|------|-----------|------|
| iSC01 | 10단 | 구형 매핑은 옵션에서 조정 |
| iSC02 | 10단 | Tuya spec `fan_speed_percent` 1~10 |

## 설치

### HACS

1. HACS → 통합 → 우측 상단 메뉴 → **사용자 지정 저장소**
2. URL: `https://github.com/WindowsHyun/inic_fan`, 카테고리: **통합**
3. HACS에서 `iNIC Fan` 설치
4. Home Assistant 재시작

### 수동 설치

`custom_components/inic_fan/` 폴더를 HA의 `config/custom_components/`에 복사 후 재시작.

## 설정

**설정 → 기기 및 서비스 → 통합 추가 → iNIC Fan**

| 항목 | 설명 | 예시 |
|------|------|------|
| 기기 ID / 가상 ID | Tuya device_id | Tuya IoT Platform에서 확인 |
| 로컬 키 | Tuya local_key | 16자 문자열 |
| IP 주소 | 선풍기 LAN IP | 공유기 DHCP 목록에서 확인 |
| 기기 이름 | HA 표시 이름 | `iNIC Fan` |
| 풍속 단계 수 | iSC01=10, iSC02=10 | `10` |
| 프로토콜 버전 | 기기별 확인 | `3.3` 또는 `3.5` |

> 공유기에서 선풍기에 고정 IP를 할당하세요. IP 바뀌면 통합도 끊깁니다.

## local_key 확인

### tinytuya wizard

```bash
pip install tinytuya
python -m tinytuya wizard
```

### 앱/기기에서 추출

루팅된 Android, 에뮬레이터, Frida 등으로 iNIC 앱의 Tuya `local_key`를 추출해야 합니다.

## 지원 기능

- 전원 켜기/끄기
- 풍속 조절 (%)
- 모드: 일반(normal) / 자연풍(nature) / 수면(sleep) / 3D 입체회전(3Dmode)
- 좌우 회전 각도: 해제 / 60° / 90° / 120° / 150°
- 상하 회전: 아니오 / 예
- 꺼짐 예약 타이머: 취소(cancel) / 1시간(1h) / 2시간(2h) / 4시간(4h)

## 데이터 포인트 (DP) 기본값

기기에 따라 DP 번호가 다를 수 있습니다. 동작하지 않으면 **통합 카드 → 구성(Configure)**에서 수정하세요.

| 기능 | 기본 DP |
|------|---------|
| 전원 | 1 |
| 모드 (일반/자연풍/수면/3Dmode) | 2 |
| 풍속 | 3 |
| 수평 회전 각도 | 7 |
| 꺼짐 타이머 | 22 |

## 트러블슈팅

- 연결 실패: HA와 선풍기가 같은 네트워크에 있어야 합니다.
- 제어 실패: `local_key`, IP, 프로토콜 버전(`3.3`/`3.4`/`3.5`)을 확인하세요.
- DP 불일치: 통합 카드 → 구성에서 DP 번호를 조정하세요.
