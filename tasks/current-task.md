# Current Task: 매일 아침 사과 이미지 자동 생성 및 저장 자동화 파이프라인 구축

## Ontology SSOT Reference
- `ontology/core.ttl`
- `ontology/domains/daily-apple-image.ttl`

> 구현 시 반드시 `CLAUDE.md`의 SSOT 원칙을 준수하여 위 온톨로지 파일의 클래스명·속성명·관계명을 토씨 하나 틀리지 않고 그대로 사용한다.

## 1. 목표 (Objective)
- 매일 오전 8시에 사과 이미지를 자동으로 생성하여 macOS 로컬 다운로드 폴더(`/Users/han/Downloads`)에 저장하는 무인 스케줄링 자동화 파이프라인을 구축한다.

## 2. 온톨로지 식별자 매핑 (SSOT)
- **Classes**
  - `ex:ScheduleTrigger` -> `ScheduleTrigger`: macOS 환경에서 매일 지정된 시각(08:00)에 작업을 실행하는 스케줄러 설정(`launchd` 우선)
  - `ex:ImageGenerator` -> `ImageGenerator`: 사과 이미지를 생성하는 실행 모듈(로컬 그래픽 렌더링 또는 이미지 생성 API 호출)
  - `ex:AppleImage` -> `AppleImage`: 생성되어 파일 시스템에 저장되는 결과 이미지 파일
  - `ex:StorageDirectory` -> `StorageDirectory`: 생성된 이미지가 저장되는 대상 로컬 디렉토리(`/Users/han/Downloads`)
- **Relations**
  - `ScheduleTrigger --(ex:triggers)--> ImageGenerator`
  - `ImageGenerator --(ex:produces)--> AppleImage`
  - `AppleImage --(ex:savedTo)--> StorageDirectory`
- **Properties**
  - `ScheduleTrigger.scheduleTime` (`ex:scheduleTime`): `dict` (매일 08:00 실행, `{"Hour": 8, "Minute": 0}`)
  - `ImageGenerator.promptOrSpec` (`ex:promptOrSpec`): `str` (사과 이미지 생성 기준 프롬프트 또는 렌더링 파라미터)
  - `AppleImage.fileName` (`ex:fileName`): `str` (중복 방지를 위한 날짜 포함 파일명, 예: `apple_YYYYMMDD.png`)
  - `AppleImage.format` (`ex:format`): `str` (`png` 또는 `jpg`, 기본값 `png`)
  - `StorageDirectory.path` (`ex:path`): `str` (고정 절대 경로 `/Users/han/Downloads`)

## 3. 비즈니스 규칙 (Constraints)
- 작업은 매일 오전 8시 00분(로컬 시스템 시간 기준)에 사용자 개입 없이 자동 실행되어야 한다.
- 저장 경로는 반드시 `/Users/han/Downloads`여야 하며, 해당 디렉토리에 쓰기 권한이 보장되어야 한다.
- 매일 생성되는 이미지가 이전 파일을 덮어쓰지 않도록 파일명에 실행 날짜(`YYYYMMDD`)를 포함해야 한다.
- 이미지 생성 또는 파일 저장 실패 시 원인 파악을 위해 오류 내용을 로그 파일(`logs/apple_generator.log`)에 기록해야 한다.
- macOS 절전 모드 해제 이후에도 누락 없이 안정적으로 실행되도록 `cron` 대신 `launchd`(`LaunchAgents`) 구성을 우선 적용한다.

## 4. 실행 과제 (Actionable Tasks)
- [ ] 사과 이미지를 생성하고 `/Users/han/Downloads/apple_YYYYMMDD.png` 경로에 저장하는 스크립트 구현 (`scripts/generate_apple_image.py`)
  - 온톨로지 SSOT 식별자(`ScheduleTrigger`, `ImageGenerator`, `AppleImage`, `StorageDirectory`, `triggers`, `produces`, `savedTo`, `scheduleTime`, `promptOrSpec`, `fileName`, `format`, `path`)를 코드에 정확히 반영할 것
  - 외부 API 키 없이도 안정적으로 동작하도록 로컬 그래픽 렌더링(예: Pillow/matplotlib/순수 Python PNG 생성 등 실행 환경에 맞는 방식)을 통해 실제 시각적 사과 이미지를 생성하여 저장할 것
- [ ] 실행 성공 및 오류 내역을 기록하는 로깅 로직 추가 (`logs/apple_generator.log`)
- [ ] 매일 오전 8시에 스크립트를 실행하도록 macOS `launchd` 설정 파일 작성 (`~/Library/LaunchAgents/com.han.daily.apple.plist`)
  - `StartCalendarInterval`에 `Hour: 8`, `Minute: 0` 설정
- [ ] `launchctl`로 스케줄러 등록 및 수동 테스트를 통해 `/Users/han/Downloads` 내 이미지 파일 정상 저장 검증

## 5. 완료 기준 (Definition of Done)
- 모든 클래스명·속성명·관계명이 `ontology/domains/daily-apple-image.ttl`과 정확히 일치할 것
- `scripts/generate_apple_image.py` 실행 시 `/Users/han/Downloads/apple_YYYYMMDD.png` 파일이 정상 생성되고 `logs/apple_generator.log`에 실행 이력이 기록될 것
- `~/Library/LaunchAgents/com.han.daily.apple.plist`가 생성 및 `launchctl`에 등록되어 매일 08:00 실행 스케줄이 활성화될 것
- 변경 사항이 GitHub에 커밋 및 푸시될 것
