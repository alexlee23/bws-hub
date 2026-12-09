// 사이트 전체 설정. 여기만 고치면 됩니다.
export const SITE = {
  title: '예솔 BWS 연구노트',
  subtitle: '벡위드-비데만 증후군(BWS) · 11p15.5 각인 · 신약과 후성유전체 편집 소식',
  // 검색 결과 제목에 함께 보일 표기
  titleSuffix: '벡위드-비데만 증후군(BWS) 정보',
  description:
    '벡위드-비데만 증후군(BWS, 베크위트-위드만 증후군, Beckwith-Wiedemann syndrome, 질병코드 Q87.3)을 키우는 아빠가 정리하는 11p15.5 메틸화·각인 기초, 연구 동향, 국내 연구진 소식과 연구 질문 노트.',
  lang: 'ko',
};

// Google AdSense
// 승인 후 'ca-pub-' 로 시작하는 게시자 ID와 광고 단위(slot) 번호를 넣으세요.
// 비워 두면 광고 스크립트를 불러오지 않고 자리만 표시합니다.
export const ADSENSE = {
  client: 'ca-pub-4262504291252219',
  bottomSlot: '6787324956', // bws-hub-footer (반응형 디스플레이)
};

// 이 질환이 한국에서 불리는 여러 이름.
// 사람마다 다르게 검색하기 때문에, 검색엔진이 어떤 표기로도 이 사이트를 찾게 하려고 모아 둡니다.
// (출처: 질병관리청 희귀질환 헬프라인, 서울아산병원 질환백과, 세브란스병원 희귀질환센터,
//  한국희귀·난치성질환연합회 환우회 등에서 실제로 쓰는 표기)
export const ALIASES = [
  '벡위드-비데만 증후군',
  '벡위드비데만증후군',
  '베크위드-비데만 증후군',
  '베크위드 비데만 증후군',
  '베크위트-비데만 증후군',
  '베크위트비데만증후군',
  '베크위트-위드만 증후군',
  '베크위드-위드만 증후군',
  '베크위드 위드만 증후군',
  'BWS 증후군',
  'BWS',
  'Beckwith-Wiedemann syndrome',
  'Beckwith Wiedemann',
  'BWSp',
  'EMG 증후군',
  'Q87.3',
];

// 방명록(/guestbook/). Supabase 무료 플랜을 씁니다.
// 1) supabase.com 에서 프로젝트를 만들고
// 2) Settings → API 의 Project URL 과 anon public 키를 여기에 붙여 넣으세요.
// 3) db/guestbook.sql 을 SQL Editor 에 붙여 넣고 Run 하세요.
// 비워 두면 방명록 페이지에 '준비 중' 안내만 보입니다.
// anon 키는 공개되어도 되는 키입니다(브라우저에 노출되는 것이 정상).
export const GUESTBOOK = {
  url: 'https://vouoxklaxtgnbuprrfsb.supabase.co',
  anonKey: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZvdW94a2xheHRnbmJ1cHJyZnNiIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTY4MzM2MDUsImV4cCI6MjExMjQwOTYwNX0.wNS20VDUgKHi133FJrTbPpuHbD_hisO2zvFrGkwAszY',
};
