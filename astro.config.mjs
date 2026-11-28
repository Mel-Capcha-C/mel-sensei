// @ts-check
import { defineConfig } from 'astro/config';
import mdx from '@astrojs/mdx';
import sitemap from '@astrojs/sitemap';
import expressiveCode from 'astro-expressive-code';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

export default defineConfig({
  // GitHub Pages project site: https://mel-capcha-c.github.io/mel-sensei/
  // With a custom domain later: set site to that domain and remove base.
  site: 'https://mel-capcha-c.github.io',
  base: '/mel-sensei',
  trailingSlash: 'always',
  integrations: [
    // Must come before mdx() so code blocks in MDX are highlighted too
    expressiveCode({
      themes: ['github-light', 'github-dark'],
      useDarkModeMediaQuery: false,
      themeCssSelector: (theme) => `[data-theme='${theme.type}']`,
      styleOverrides: {
        borderRadius: '8px',
        codeFontFamily: "'IBM Plex Mono', ui-monospace, monospace",
        codeFontSize: '0.88rem',
      },
    }),
    mdx(),
    sitemap(),
  ],
  markdown: {
    remarkPlugins: [remarkMath],
    rehypePlugins: [rehypeKatex],
  },
});
