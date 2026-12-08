import { getCollection } from 'astro:content';
import { SUPPORT } from '../lib';

// 구글 서치 콘솔에 제출하는 사이트맵. 글·질문·지원 소식이 늘면 빌드 때 자동으로 갱신됩니다.
export async function GET({ site }: { site: URL }) {
  const base = new URL(import.meta.env.BASE_URL, site).href.replace(/\/$/, '');
  const loc = (p: string) => `${base}/${p}`.replace(/\/+$/, '/') ;
  const articles = await getCollection('articles');
  const qna = await getCollection('qna');
  const paths = [
    '',
    'about/',
    'privacy/',
    'qna/',
    'support/',
    ...articles.map((a) => `articles/${a.id}/`),
    ...qna.map((q) => `qna/${q.id}/`),
    ...SUPPORT.map((s) => `support/${s.slug}/`),
  ];
  const body =
    '<?xml version="1.0" encoding="UTF-8"?>\n' +
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    paths.map((p) => `  <url><loc>${loc(p)}</loc></url>`).join('\n') +
    '\n</urlset>\n';
  return new Response(body, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
