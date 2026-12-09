# Workflow: Auto Ontology Sync & Dispatch

## Trigger
사용자가 `handoff-spec.md` 포맷의 명세서를 입력했을 때 실행.

## Steps
1. **온톨로지 갱신:**
   - 기존 `ontology/core.ttl`을 읽고 네임스페이스(`ex:`)와 네이밍 규칙(CamelCase)을 파악한다.
   - 명세서의 '핵심 엔티티'와 '관계'를 Turtle(`.ttl`) 형식으로 변환해 `ontology/domains/<도메인명>.ttl`에 반영한다.
2. **작업 지시서 생성:**
   - 명세서의 'Claude 실행 과제'를 바탕으로 `tasks/current-task.md`를 작성한다.
   - 반드시 참조해야 할 온톨로지 파일 경로와 완료 기준(Definition of Done)을 명시한다.
3. **GitHub PR 자동 생성 (GitHub MCP 사용):**
   - 새 브랜치 `auto/ontology-<YYYYMMDD-HHMM>`를 생성한다.
   - 변경된 `ontology/`와 `tasks/` 파일을 커밋하고 푸시한다.
   - PR 제목에 `[AUTO-ONTOLOGY]` 태그를 붙이고, 라벨 `auto-merge`를 추가해 PR을 생성한다.
