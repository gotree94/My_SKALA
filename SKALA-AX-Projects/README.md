# SKALA AX 프로젝트 작업공간

SKALA AX(AI 전환) 프로젝트 아이디어를 하나씩 정리하고 구현하기 위한 작업 공간입니다.

## 폴더 구조
```text
SKALA-AX-Projects/
  README.md            # 작업공간 안내
  project-list.md      # 전체 프로젝트 목록(사람이 보기 쉬운 문서)
  project-list.csv     # 전체 프로젝트 목록(상태 관리용 CSV)
  progress.md          # 진행 로그
  TEMPLATE.md          # 개별 프로젝트 문서 템플릿
  projects/            # 프로젝트별 작업 폴더
    AX-001-.../
      README.md
```

## 진행 방식 (한 번에 하나씩)
1. `project-list.md`에서 다음에 진행할 프로젝트를 선택합니다.
2. `projects/` 아래에 해당 프로젝트 폴더를 만들고(없으면 생성), `TEMPLATE.md`를 복사해 `README.md`로 작성합니다.
3. 문제 정의, 범위, 입력/출력, AI 접근 방식, 데모 시나리오를 정리합니다.
4. 프로토타입/구현을 진행합니다.
5. 간단한 테스트/검증 시나리오로 결과를 확인합니다.
6. 완료되면 `project-list.csv`와 `project-list.md`의 상태를 `done`으로 바꾸고 `progress.md`에 기록합니다.

## 상태 값
- `backlog`: 미착수
- `in_progress`: 진행 중
- `blocked`: 보류(의사결정/데이터/의존성 대기)
- `done`: 완료

## 현재 기준
- 총 프로젝트: **133개**
- 마스터 목록: [project-list.md](project-list.md)
- 관리용 목록: [project-list.csv](project-list.csv)
