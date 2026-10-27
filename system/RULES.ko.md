> **Canonical: [`RULES.md`](RULES.md) (English).** This is a translation and may lag.
> Synced from commit: `476a9fa` (2026-10-27, 0.2.0 candidate).
> 이 문서는 번역본입니다. 규칙이 어긋나면 영어 정본이 우선합니다.

# RULES — Shared Brain Lite 운영 규칙

**기록되지 않은 작업은 다음 에이전트가 알 수 없다.**

## 시작 절차

1. 이 문서를 읽는다.
2. `system/context.md`를 읽는다.
3. `system/sessions/index.md` 꼬리 3~5줄을 읽는다.
4. `tasks/doing/` 파일명만 확인한다.
5. 현재 작업에 연결된 task·spec만 추가로 읽는다.

전체 저장소를 매번 통독하지 않는다.

`context.md`에는 현재 상태·다음 행동·중요한 제약·링크만 짧게 둔다. 경과는 연결된 문서에
남긴다. session은 그때의 사실이므로 옛 결론으로 행동하기 전에 현재 정본을 확인한다.

## 읽기 계층

| Tier | 읽는 시점 | 대상 |
|---|---|---|
| 0 | 모든 session | `context.md`, session index 꼬리, doing 파일명 |
| 1 | 작업 착수 | 해당 task, 연결된 spec |
| 2 | 필요할 때만 | ADR, knowledge, research, 과거 session |

## 작업 흐름

```text
inbox → planning/spec → tasks/backlog → tasks/doing → tasks/done
```

- inbox는 아이디어 캡처용이다. 바로 구현하지 않는다.
- 기능 구현 전 요구사항과 완료 조건을 Spec 또는 task에 적는다.
- task 착수 시 `doing/`으로 옮기고 `agent`, `started`를 채운다.
- 완료 시 `done/`으로 옮기고 `finished`, `closed_reason`, `result`를 채운다.
- 한 task에는 한 명의 활성 작성자만 둔다.
- task가 달라도 같은 프로젝트 영역과 공용 규칙 파일은 활성 작성자 한 명으로 조정한다.
  공유 상태를 다시 읽은 뒤 완료·폐기를 판단한다.

필드 이름과 허용값은 `system/conventions.md`에 전부 적혀 있다. 채우지 않으면
`brain-lint`가 거부하므로 추측하지 말고 표를 본다.

## 파일 생성

task와 session 파일은 손으로 새로 만들지 않는다.

```sh
python infra/new-task.py {slug} --title "제목"
python infra/new-session.py {slug} --agent {이름} --tags {태그} \
  --hook "index 한 줄 요약" --did "한 것" --next "다음"
# 생성되는 섹션 제목은 영어다: ## What was done / ## Decisions and why /
# ## Open and next / ## Cautions — lint가 그대로 검사한다(ADR-003).
```

생성 후 task 본문과 session 본문을 보강하는 것은 허용한다.

## Session 종료

다음 에이전트가 알아야 할 작업이면 session 요약을 남긴다.

- 미완 작업은 task에 둔다.
- 현재 상태 변화는 `system/context.md`에 반영한다.
- 재사용 가능한 교훈은 `knowledge/`에 승격한다.
- 사소한 문구 수정은 task와 session을 생략할 수 있다.
- Git 밖의 설치·제거·설정 변경은 적용 기기를 적는다. 저장소를 공유해도 기기 상태는
  공유되지 않는다.

## 적용 범위와 확장

이 규칙은 이 저장소에 적용한다. 다른 저장소의 작업은 그 저장소 자체 규칙을 따른다.
재사용 로직과 파일 형식은 도구 중립으로 둔다. 선택 어댑터는 에이전트 도구를 쓰되,
어댑터 없이도 셸에서 코어를 호출할 수 있어야 한다.

설정·문제 진단 시 `python infra/brain-check.py`를 실행한다. 매 session 필수 절차는 아니다.
실행 환경·Git·hook 연결·lint 결과를 변경 없이 보여준다. hook 파일이 같다는 사실은
실행 증거가 아니다. [업데이트·검증 절차](../UPGRADING.md)를 참고한다.

## Research 기록

연구·실험 기록은 `research/{project-slug}/`에 둔다. 관례와 템플릿은 `research/README.md`.

- 프로젝트마다 `overview.md` 하나를 두고, 나머지는 주제별로 쪼갠다.
- **정본 문서 하나를 지정**하고 결론은 거기에만 둔다. 실행 로그는 별도 문서다.
- research는 Tier 2다. 시작 절차에서 읽지 않는다 — 필요할 때만 연다.
- 원시 데이터·모델 가중치·비밀정보는 Git에 넣지 않는다. 위치만 적는다.

## 선택형 영역

`personal/`은 기본 기능이 없는 확장 지점이다. 사용자가 실제 사용 사례를 요청하기
전에는 파일 구조·자동화·데이터 포맷을 임의로 만들지 않는다.

## 금지

- Spec이나 완료 조건 없는 기능 구현
- task/session 파일을 생성기 없이 새로 만들기
- 검증하지 않은 결과를 완료로 기록
- 실제 개인정보·토큰·비밀정보를 공개 저장소에 기록
- 대용량 데이터나 모델 파일을 Git에 직접 저장
