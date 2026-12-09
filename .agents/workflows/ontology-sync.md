# Workflow: Auto Ontology Sync & Implementation (Zero-Cost)

## Trigger
사용자가 명세서를 입력했을 때 실행.

## Steps
1. **온톨로지 갱신:**
   - 기존 `ontology/core.ttl`을 읽고 네임스페이스(`ex:`)와 네이밍 규칙(CamelCase)을 파악한다.
   - 명세서의 '핵심 엔티티'와 '관계'를 Turtle(`.ttl`) 형식으로 변환해 `ontology/domains/<도메인명>.ttl`에 반영한다.
2. **작업 지시서 기록:**
   - 명세서의 '실행 과제'를 `tasks/current-task.md`에 기록한다.
3. **실제 작업 구현 (SSOT 준수):**
   - `CLAUDE.md`의 규칙을 엄격히 준수하여 `tasks/current-task.md`의 작업을 직접 구현한다.
   - 모든 클래스명, 속성명, 관계명은 방금 갱신한 `ontology/` 파일의 식별자와 토씨 하나 틀리지 않고 일치시킨다.
4. **GitHub PR 자동 생성 (GitHub MCP 사용):**
   - 새 브랜치 `auto/ontology-impl-<YYYYMMDD-HHMM>`를 생성한다.
   - 변경된 `ontology/`, `tasks/`, 결과물 파일(`src/` 등)을 모두 커밋하고 푸시한다.
   - PR 제목에 `[AUTO-ONTOLOGY]` 태그를 붙이고, 라벨 `auto-merge`를 추가해 PR을 생성한다.
