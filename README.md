# BWS 연구 허브

벡위드-비데만 증후군(BWS, 11p15.5 메틸화·각인 이상)의 최신 논문, 신약·후성유전체 편집 동향, 국내 연구진 소식을 보호자의 시선으로 정리하는 무료 정적 사이트입니다.

## 구성
- `index.html`, `assets/` : 사이트 화면 (왼쪽 70% 피드, 오른쪽 30% 항상 열린 QnA 패널, 하단 애드센스 배너)
- `qna/qna.json` : 아버지의 연구 노트. 질문마다 `versions`에 새 답변을 추가하면 최신 버전이 표시됩니다.
- `scripts/collect.py` + `.github/workflows/collect.yml` : 매일 03:17(KST) PubMed·뉴스 자동 수집
- `.github/workflows/pages.yml` : main에 올라오면 GitHub Pages로 자동 배포

## 애드센스 켜기
승인 후 `index.html`의 AdSense 주석 두 곳을 풀고 `ca-pub-...`, `data-ad-slot`을 본인 값으로 바꾸고, 루트에 `ads.txt`를 추가합니다.

> 이 사이트는 의학적 조언이 아닙니다. 진단·치료는 반드시 전문의와 상의하세요.
