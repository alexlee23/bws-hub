export const url = (path = '') => {
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  return `${base}/${path.replace(/^\//, '')}`;
};

export const CATEGORY: Record<string, { label: string; desc: string }> = {
  research: { label: '해외연구·신약 동향', desc: '해외 논문, 후성유전체 편집과 치료 연구' },
  korea: { label: '국내 연구', desc: '국내 병원·연구팀의 BWS 연구' },
  basics: { label: '질환 기초', desc: '11p15.5 각인과 메틸화, 쉽게 풀기' },
  care: { label: '보호자 가이드', desc: '검사 일정과 돌봄 실전 팁' },
};

export const fmt = (d: Date) =>
  `${d.getFullYear()}.${String(d.getMonth() + 1).padStart(2, '0')}.${String(d.getDate()).padStart(2, '0')}`;

// 환우 단체 지원·행사 소식 (scripts/kord.py, scripts/soaam.py 가 data/support.json 에 쌓음)
import supportData from '../data/support.json';
export type SupportItem = {
  id: string; slug: string; title: string; headline: string; lead: string;
  kind: 'apply' | 'result' | 'survey' | 'policy' | 'info'; kind_label: string;
  hot: boolean; score: number; date: string; deadline: string; board_name: string; source: string;
  fields: Record<string, string>; tips: string[]; files: { name: string; url: string }[]; url: string;
  source_key?: string;
};
// 출처 단체: 목록 필터와 배지에 씁니다. 새 단체를 붙이면 여기에 한 줄 추가하세요.
export const SUPPORT_SOURCES: Record<string, { short: string; name: string; home: string }> = {
  kord: { short: '희귀질환연합회', name: '한국희귀·난치성질환연합회', home: 'https://www.kord.or.kr/bbs/board.php?bo_table=0601' },
  soaam: { short: '백혈병소아암협회', name: '한국백혈병소아암협회', home: 'https://childhoodcancer.or.kr/notice/' },
};
export const sourceKey = (s: SupportItem) => s.source_key || s.id.split(':')[0];
export const SUPPORT: SupportItem[] = ((supportData as { items?: SupportItem[] }).items ?? []).slice().sort(
  (a, b) => (b.date || '').localeCompare(a.date || ''),
);
