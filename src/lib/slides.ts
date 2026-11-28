// Turns a slides Markdown file into reveal.js sections at build time.
// Format: slides separated by a line with only `---`; speaker notes start at a line `Note:`.
import { unified } from 'unified';
import remarkParse from 'remark-parse';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import remarkRehype from 'remark-rehype';
import rehypeKatex from 'rehype-katex';
import rehypeStringify from 'rehype-stringify';

const processor = unified()
  .use(remarkParse)
  .use(remarkGfm)
  .use(remarkMath)
  .use(remarkRehype, { allowDangerousHtml: true })
  .use(rehypeKatex)
  .use(rehypeStringify, { allowDangerousHtml: true });

const toHtml = async (md: string) => String(await processor.process(md));

export interface Slide {
  html: string;
  notes: string | null;
}

export async function renderSlides(body: string): Promise<Slide[]> {
  const chunks = body
    .split(/^---\s*$/m)
    .map((c) => c.trim())
    .filter(Boolean);
  return Promise.all(
    chunks.map(async (chunk) => {
      const i = chunk.search(/^Note:/m);
      const main = i === -1 ? chunk : chunk.slice(0, i);
      const notes = i === -1 ? null : chunk.slice(i + 'Note:'.length).trim();
      return { html: await toHtml(main), notes: notes ? await toHtml(notes) : null };
    }),
  );
}
