/Users/han/auto-ontology/.agents/workflows/ontology-sync.md 파일을 아래 내용으로 덮어써서 저장하고 git push origin main 해줘.

# Workflow: Auto Ontology & Claude Execution

## Steps
1. 사용자가 입력한 명세서를 바탕으로 `ontology/domains/<도메인명>.ttl`에 개념과 관계를 작성하고, `tasks/current-task.md`에 구체적인 구현 요구사항을 기록한다.
2. `git add ontology/ tasks/ && git commit -m "chore: update ontology and task" && git push origin main` 명령어로 GitHub에 최신 기준 데이터를 업로드한다.
3. 업로드 직후 터미널에서 아래 명령어를 실행하여 Claude Code가 무인으로 실제 작업과 스케줄링 설정을 완료하게 한다:
   `claude -p "CLAUDE.md 규칙을 준수해 ontology/ 최신 정의와 tasks/current-task.md를 읽고, 요청된 기능(스크립트 작성, Mac 자동 스케줄 등록 등)을 실제로 구현 및 실행한 뒤 변경 사항을 GitHub에 커밋해 줘." --allowedTools "Bash,Edit,Write,Read"`
