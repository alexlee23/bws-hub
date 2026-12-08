import { ADSENSE } from '../site.config';
// AdSense 승인 후 게시자 ID를 site.config.ts에 넣으면 /ads.txt가 자동으로 만들어집니다.
export function GET() {
  const pub = ADSENSE.client.replace('ca-', '');
  const body = ADSENSE.client.startsWith('ca-pub-')
    ? `google.com, ${pub}, DIRECT, f08c47fec0942fa0\n`
    : '# AdSense publisher id not set yet\n';
  return new Response(body, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
}
