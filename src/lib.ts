export const url = (path = '') => {
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  return `${base}/${path.replace(/^\//, '')}`;
};

export const CATEGORY: Record<string, { label: string; desc: string }> = {
  basics: { label: '질환 기초', desc: '11p15.5 각인과 메틸화, 쉽게 풀기' },
  research: { label: '연구·신약 동향', desc: '후성유전체 편집과 치료 연구' },
  korea: { label: '국내 연구진', desc: '국내 병원·연구팀의 BWS 연구' },
  care: { label: '보호자 가이드', desc: '검사 일정과 돌봄 실전 팁' },
};

export const fmt = (d: Date) =>
  `${d.getFullYear()}.${String(d.getMonth() + 1).padStart(2, '0')}.${String(d.getDate()).padStart(2, '0')}`;
