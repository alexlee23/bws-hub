import { defineConfig } from 'astro/config';

// GitHub Pages: the deploy workflow sets SITE and BASE automatically.
// e.g. SITE=https://alexlee23.github.io  BASE=/bws-hub
export default defineConfig({
  site: process.env.SITE || 'https://alexlee23.github.io',
  base: process.env.BASE || '/bws-hub/',
  trailingSlash: 'ignore',
  build: { assets: 'assets' },
});
