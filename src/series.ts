// 연재(시리즈) 목록. 회차표는 여기만 고치면 연재 페이지와 글 안내 상자에 함께 반영됩니다.
// 글이 올라가면 그 글 머리말(frontmatter)에 series: { key: 'bws-guide', no: 회차 } 를 넣으세요.
// 아직 안 올라간 회차는 '예정'으로 보입니다.
export type SeriesEpisode = { no: number; title: string; question: string };
export type Series = { key: string; name: string; desc: string; cadence: string; episodes: SeriesEpisode[] };

export const SERIES: Record<string, Series> = {
  'bws-guide': {
    key: 'bws-guide',
    name: 'BWS 부모 가이드',
    desc: '태어난 날부터 어른이 될 때까지, 보호자가 차례대로 마주하는 질문을 최근 5년 연구로 하나씩 풀어 갑니다.',
    cadence: '매주 1편',
    episodes: [
      { no: 1, title: '신생아 저혈당과 고인슐린혈증', question: '태어나자마자 혈당이 떨어지는 이유와, 언제 더 걱정해야 할까?' },
      { no: 2, title: '임신 중 신호와 출생 직후: 제대탈장', question: '산전 초음파에서 무엇이 보이고, 배꼽 탈장은 어떻게 치료할까?' },
      { no: 3, title: '큰 혀와 함께 먹고 숨쉬기', question: '수술 말고 지켜보는 길은 언제 가능하고, 수면무호흡은 어떻게 확인할까?' },
      { no: 4, title: 'AFP 수치 읽는 법', question: '아기 때 원래 높은 AFP, 어떤 변화가 신호일까?' },
      { no: 5, title: '한쪽이 더 큰 몸: 다리 길이 차이', question: '다리 길이는 어떻게 재고, 치료는 언제 생각할까?' },
      { no: 6, title: '신장과 소변 검사', question: '종양 말고도 신장에서 살펴야 할 것은 무엇일까?' },
      { no: 7, title: '부모의 마음: 죄책감·두려움과 함께 걷기', question: '"내 탓일까", "재발하면 어쩌지" 하는 마음은 어떻게 다룰까? 아이의 발달·학교생활과 부모·형제의 마음 건강까지.' },
      { no: 8, title: '국내 지원 제도 신청 순서', question: '산정특례와 희귀질환 의료비 지원은 어떻게 신청할까?' },
      { no: 9, title: '다음 아이와 형제자매', question: '동생에게도 생길까? 재발 위험과 산전 검사' },
      { no: 10, title: '어른이 된 BWS', question: '사춘기 키와 성인기 건강, 연구는 무엇을 말할까?' },
    ],
  },
};
