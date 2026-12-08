import type { APIContext } from 'astro';

export function GET({ site }: APIContext) {
  const base = (site ?? new URL('https://alexlee23.github.io')).href.replace(/\/$/, '');
  const prefix = import.meta.env.BASE_URL.replace(/\/$/, '');
  return new Response(`User-agent: *\nAllow: /\n\nSitemap: ${base}${prefix}/sitemap.xml\n`, {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
}
