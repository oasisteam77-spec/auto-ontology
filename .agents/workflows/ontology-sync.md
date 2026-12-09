# Workflow: Auto Ontology & Claude Execution

## Steps
1. 사용자가 입력한 명세서를 분석해 `ontology/domains/<도메인명>.ttl`에 개념과 관계를 Turtle 형식으로 작성하고, `tasks/current-task.md`에 구체적인 구현 요구사항을 기록한다.
2. `git add ontology/ tasks/ && git commit -m "chore: update ontology and task" && git push origin main` 명령어로 GitHub에 최신 기준 데이터를 업로드한다.
3. 업로드 직후 로컬 터미널에서 아래 명령어를 실행하여 Claude Code가 무인으로 실제 작업(코드 구현, 스크립트 작성, 스케줄 등록 등)을 완료하게 한다:
   `claude -p "CLAUDE.md 규칙을 준수해 ontology/ 최신 정의와 tasks/current-task.md를 읽고, 요청된 기능을 실제로 구현한 뒤 변경 사항을 새 브랜치로 커밋하고 GitHub PR을 생성해 줘." --allowedTools "Bash,Edit,Write,Read"`
