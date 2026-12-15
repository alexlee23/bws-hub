# BWS 연구 허브 (bws-hub)

벡위드-비데만 증후군(BWS, 11p15.5 각인·메틸화 이상) 정보 사이트. 보호자가 공부한 내용을 한국어로 정리하고, PubMed·뉴스를 매일 자동으로 모읍니다. GitHub Pages로 무료 운영합니다.

## 구성

| 폴더 | 내용 |
|---|---|
| `src/content/articles/` | 사이트 글(마크다운). 질환 기초, 연구 동향, 국내 연구진, 보호자 가이드 |
| `src/content/qna/` | 아빠의 연구 질문(마크다운). 답변은 버전(v1.0 → v1.1)으로 자랍니다 |
| `src/` | Astro 사이트 (레이아웃, 사이드 QnA 패널, 스타일) |
| `scripts/collect.py` | PubMed·구글 뉴스 자동 수집기 → `data/papers.json`, `data/news.json` |
| `data/` | 수집 결과. 매일 봇이 커밋합니다 |
| `.github/workflows/` | `collect.yml`(매일 새벽 수집), `pages.yml`(빌드 후 Pages 배포) |

## 글 추가하기

`src/content/articles/` 에 `.md` 파일을 하나 만들면 첫 화면에 카드가 생깁니다.

```markdown
---
title: "글 제목"
category: basics      # basics | research | korea | care
date: 2026-12-08
summary: "카드에 보일 한두 줄 요약"
sources:
  - label: "출처 이름 (PMID 12345678)"
    url: "https://pubmed.ncbi.nlm.nih.gov/12345678/"
---

본문을 마크다운으로 씁니다.
```

## 연구 질문 추가·갱신하기

`src/content/qna/` 에 `.md` 파일을 만들면 오른쪽 패널에 바로 나타납니다. 답을 고칠 때는 `version`과 `updated`를 올리고 본문 맨 아래 "버전 기록"에 무엇이 바뀌었는지 한 줄 남기세요.

```markdown
---
question: "던지는 질문"
topic: "주제 꼬리표"
asked: 2026-12-08
updated: 2026-12-08
version: "v1.0"
status: growing       # open | growing | settled
short: "패널에 보일 한두 줄 답"
order: 10             # 작을수록 위에 표시
---
```

## Google AdSense

`src/site.config.ts` 의 `ADSENSE` 에 게시자 ID와 광고 단위 번호를 넣으면 하단 배너가 켜지고 `/ads.txt` 도 자동으로 만들어집니다. 비워 두면 광고 자리만 점선으로 표시됩니다.

```ts
export const ADSENSE = {
  client: 'ca-pub-XXXXXXXXXXXXXXXX',
  bottomSlot: '0000000000',
};
```

승인 확률을 높이려면 글이 어느 정도 쌓인 뒤, 개인 도메인을 연결해서 신청하는 편이 낫습니다.

## 배포

`main` 에 푸시하거나 수집 워크플로가 끝나면 `pages.yml` 이 Astro를 빌드해 GitHub Pages에 올립니다. 저장소 Settings → Pages → Source 를 **GitHub Actions** 로 두면 됩니다. 주소는 `https://<사용자>.github.io/bws-hub/` 입니다.

## 로컬에서 보기

```bash
npm install
npm run dev      # http://localhost:4321/bws-hub/
```

## 주의

이 사이트는 의학적 조언이 아닙니다. 모든 글은 공개 논문을 정리한 것이며 출처를 함께 적습니다. 검사와 치료는 반드시 주치의와 상의하세요.

## 지원·행사 소식 (한국희귀·난치성질환연합회, 한국백혈병소아암협회)
- `scripts/kord.py`: 매일 밤 수집 작업에서 kord.or.kr 공지사항·복지뉴스·유관기관소식을 읽고, 운영 공지(기부금 영수증·선거 등)는 빼고 의료비·생계비 지원, 행사, 설문, 제도 변화 공고만 점수로 골라 `data/support.json`에 쌓습니다.
- 사이트가 빌드될 때 공고마다 `/support/<게시판>-<번호>/` 게시글(대상·기간·지원 내용·문의 요약, 마감 D-day, 보호자 체크 포인트, 첨부파일, 원문 링크)이 만들어지고, 첫 화면과 `/support/` 목록에 표시됩니다.
- `scripts/soaam.py`: 한국백혈병소아암협회(childhoodcancer.or.kr) 공지사항에서 입원키트·가발·치료비·장학·공연 초대 같은 신청 공고를 같은 방식으로 골라 같은 파일에 쌓습니다 (게시글 주소 `/support/soaam-<번호>/`). 대부분 소아암·희귀혈액질환 진단 아동이 대상이라 게시글에 그 점을 표시합니다.
- 새 단체를 붙이려면 `soaam.py`처럼 `collect(fetch, known_ids)`를 가진 파일을 만들고 `scripts/collect.py`에서 부른 뒤, `src/lib.ts`의 `SUPPORT_SOURCES`에 한 줄 추가합니다.
- 고르는 기준(제외 단어, 가족에게 유용한 단어, 게시판별 문턱)은 `scripts/kord.py`·`scripts/soaam.py` 맨 위 설정값만 고치면 됩니다. 본문은 통째로 복사하지 않고 항목만 요약합니다.
