# Current Task: 팀 업무 관리 도메인 데이터 모델 구현

## Ontology SSOT Reference
- `ontology/core.ttl`
- `ontology/domains/task-management.ttl`

## 1. 목표 (Objective)
- 팀 내 업무(`Task`)와 담당자(`Member`)의 구조 및 관계를 정의하고, 이를 기반으로 Python 데이터 모델을 구현한다.

## 2. 온톨로지 식별자 매핑 (SSOT)
- **Classes**
  - `ex:Member` -> `Member`
  - `ex:Task` -> `Task`
  - `ex:TaskStatus` -> `TaskStatus` (`ex:PENDING`="대기", `ex:IN_PROGRESS`="진행중", `ex:COMPLETED`="완료")
- **Properties & Relations**
  - `Task --(ex:assignedTo / ex:assignee)--> Member` (N:1, 필수)
  - `Member.name`: `str`, 필수, 공백 또는 빈 문자열 불가 (`ex:name`)
  - `Member.email`: `str`, 필수, 유효한 이메일 형식 (`ex:email`)
  - `Task.title`: `str`, 필수, 공백 또는 빈 문자열 불가 (`ex:title`)
  - `Task.status`: `TaskStatus` (`대기` / `진행중` / `완료`), 필수, 기본값 `TaskStatus.PENDING` (`ex:status`)
  - `Task.assignee`: `Member`, 필수 (`ex:assignee`, equivalent to `ex:assignedTo`)

## 3. 비즈니스 규칙 (Constraints)
- 모든 업무(`Task`)는 반드시 한 명의 담당자(`Member`)에게 배정되어야 한다.
- 업무의 상태(`Task.status`)는 정의된 3가지 상태(`대기`, `진행중`, `완료`) 외의 값을 가질 수 없다.
- 담당자의 이름(`Member.name`)과 업무 제목(`Task.title`)은 공백이거나 비어 있을 수 없다.
- 담당자의 이메일(`Member.email`)은 유효한 이메일 형식을 만족해야 한다.

## 4. 실행 과제 (Actionable Tasks)
- [x] `TaskStatus` 열거형(`Enum`) 및 `Member`, `Task` Python 데이터 모델 클래스 정의 (타입 힌트 및 필수 제약 조건 검증 로직 포함)
- [x] 생성할 파일 경로: `src/models/task.py`
