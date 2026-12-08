import type { APIContext } from 'astro';
import { getCollection } from 'astro:content';

export async function GET({ site }: APIContext) {
  const base = (site ?? new URL('https://alexlee23.github.io')).href.replace(/\/$/, '');
  const prefix = import.meta.env.BASE_URL.replace(/\/$/, '');
  const abs = (p: string) => `${base}${prefix}/${p.replace(/^\//, '')}`;

  const articles = await getCollection('articles');
  const qna = await getCollection('qna');
  const { SUPPORT } = await import('../lib');

  const pages = [
    { loc: abs(''), pri: '1.0' },
    { loc: abs('names/'), pri: '0.9' },
    { loc: abs('checkup/'), pri: '0.9' },
    { loc: abs('record/'), pri: '0.9' },
    { loc: abs('guestbook/'), pri: '0.7' },
    { loc: abs('qna/'), pri: '0.8' },
    { loc: abs('support/'), pri: '0.8' },
    { loc: abs('about/'), pri: '0.5' },
    { loc: abs('privacy/'), pri: '0.3' },
    ...articles.map((a) => ({ loc: abs(`articles/${a.id}/`), pri: '0.8' })),
    ...qna.map((q) => ({ loc: abs(`qna/${q.id}/`), pri: '0.7' })),
    ...SUPPORT.map((s) => ({ loc: abs(`support/${s.slug}/`), pri: '0.6' })),
  ];

  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${pages.map((p) => `  <url><loc>${p.loc}</loc><priority>${p.pri}</priority></url>`).join('\n')}
</urlset>
`;
  return new Response(body, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
