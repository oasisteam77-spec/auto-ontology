# Current Task: 팀 업무 관리 도메인 데이터 모델 구현

## Ontology SSOT Reference
- `ontology/core.ttl`
- `ontology/domains/task.ttl`

> 구현 시 반드시 `CLAUDE.md`의 SSOT 원칙을 준수하여 위 온톨로지 파일의 클래스명·속성명·관계명을 토씨 하나 틀리지 않고 그대로 사용한다.

## 1. 목표 (Objective)
- 팀 내 업무(`Task`)와 담당자(`Member`)를 관리하기 위한 도메인 모델을 정의하고, 이를 Python 데이터 모델(`src/models/task.py`)로 구현한다.

## 2. 온톨로지 식별자 매핑 (SSOT)
- **Classes**
  - `ex:Member` -> `Member`: 팀 내에서 업무를 배정받아 수행하는 담당자
  - `ex:Task` -> `Task`: 팀 내에서 관리 및 추적해야 하는 개별 업무 항목
  - `ex:TaskStatus` -> `TaskStatus`: 업무의 진행 상태를 나타내는 열거형(Enum) 개념 (`ex:PENDING`="대기", `ex:IN_PROGRESS`="진행중", `ex:COMPLETED`="완료")
- **Relations & Properties**
  - `Task --(ex:assignedTo)--> Member`: N:1 관계, 하나의 업무는 한 명의 담당자에게 배정됨
  - `Member.name` (`ex:name`): `str` (필수, 공백 불가)
  - `Member.email` (`ex:email`): `str` (필수, 유효한 이메일 형식, 고유값 - `owl:hasKey`)
  - `Task.title` (`ex:title`): `str` (필수, 공백 불가)
  - `Task.status` (`ex:status`): `TaskStatus` (필수, `대기` / `진행중` / `완료` 중 하나, 기본값 `대기`)
  - `Task.assignee` (`ex:assignee`, equivalent to `ex:assignedTo`): `Member` (필수, 배정된 담당자 객체 참조)

## 3. 비즈니스 규칙 (Constraints)
- 모든 `Task`는 반드시 한 명의 `Member`에게 배정되어야 한다.
- `Task.status`는 정의된 3가지 상태(`대기`, `진행중`, `완료`) 외의 값을 가질 수 없다.
- `Member.name`과 `Task.title`은 빈 문자열(또는 공백)일 수 없으며, `Member.email`은 올바른 이메일 형식을 준수해야 한다.
- `Member.email`은 고유값이어야 한다.

## 4. 실행 과제 (Actionable Tasks)
- [ ] `TaskStatus` Enum, `Member` 및 `Task` Python 데이터 모델 클래스 정의 (`dataclass` 또는 `Pydantic` 모델 활용)
- [ ] 속성 타입 힌팅 및 기본 유효성 검증 로직(필수값, 공백 불가, 이메일 형식, 상태값 제한 등) 구현
- [ ] 생성할 파일 경로: `src/models/task.py`

## 5. 완료 기준 (Definition of Done)
- 모든 클래스명(`Member`, `Task`, `TaskStatus`)과 속성·관계명(`name`, `email`, `title`, `status`, `assignee`, `assignedTo`)이 `ontology/domains/task.ttl`과 일치할 것
- 모든 비즈니스 규칙 및 제약 조건에 대한 검증 동작이 테스트로 확인될 것
