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

// 배경 갤러리(/gallery/): 이 사이트를 위해 새로 그린 풍경 그림들. 파일은 public/bg/ 에 있습니다.
// 맨 앞 그림이 기본 배경입니다. 방문자가 고른 그림은 그 사람 브라우저에만 기억됩니다.
export const BACKGROUNDS = [
  { id: 'hills', title: '초록 언덕 산책', desc: '연이 날고, 아빠와 아이가 손잡고 오솔길을 걷는 맑은 날.' },
  { id: 'sea', title: '파도 위의 서퍼들', desc: '푸른 파도를 타는 작은 서퍼들과 모래사장의 가족.' },
  { id: 'snow', title: '눈 덮인 산', desc: '하얀 산비탈에 굽이굽이 길을 내는 작은 스키어들.' },
  { id: 'canola', title: '노란 꽃밭 자전거', desc: '끝없이 펼쳐진 노란 꽃밭 사이 길을 달리는 자전거.' },
  { id: 'dunes', title: '노을 진 모래 언덕', desc: '큰 해가 지는 모래 언덕을 줄지어 오르는 사람들.' },
  { id: 'camp', title: '호숫가 별빛 캠핑', desc: '보랏빛 하늘 아래 텐트와 모닥불, 둘러앉은 가족.' },
  { id: 'autumn', title: '단풍 숲길', desc: '알록달록한 나무 사이로 우산을 같이 쓰고 걷는 길.' },
  { id: 'picnic', title: '큰 나무 아래 소풍', desc: '커다란 나무 그늘 아래 돗자리, 언덕에서 연 날리는 아이.' },
  { id: 'field-sunrise', title: '해돋이 색면', desc: '노랑·살구·다홍 색이 번지듯 쌓인, 아침 햇살처럼 따뜻한 추상 그림.' },
  { id: 'field-dawn', title: '새벽 하늘 색면', desc: '분홍·연노랑·하늘색이 부드럽게 겹친, 고요한 새벽 같은 추상 그림.' },
] as const;
