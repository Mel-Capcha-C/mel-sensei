import { defineCollection, reference, z } from 'astro:content';
import { glob } from 'astro/loaders';

const BASE = './src/content/cursos';
const stripOrder = (name: string) => name.replace(/\.(md|mdx)$/, '').replace(/^\d+-/, '');

// One course = one folder: src/content/cursos/<slug>/curso.md
const cursos = defineCollection({
  loader: glob({
    pattern: '*/curso.md',
    base: BASE,
    generateId: ({ entry }) => entry.split('/')[0],
  }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      description: z.string(),
      level: z.enum(['Introductorio', 'Intermedio', 'Avanzado']),
      language: z.string().default('es'),
      tags: z.array(z.string()).default([]),
      cover: image().optional(),
      coverAlt: z.string().optional(),
      status: z.enum(['borrador', 'publicado']).default('borrador'),
      order: z.number().default(100),
      prerequisites: z.array(z.string()).default([]),
    }),
});

// Lessons: src/content/cursos/<slug>/lecciones/NN-<lesson>.mdx  → id "<slug>/<lesson>"
const lecciones = defineCollection({
  loader: glob({
    pattern: '*/lecciones/*.{md,mdx}',
    base: BASE,
    generateId: ({ entry }) => {
      const [course, , file] = entry.split('/');
      return `${course}/${stripOrder(file)}`;
    },
  }),
  schema: z.object({
    title: z.string(),
    course: reference('cursos'),
    order: z.number(),
    duration: z.number().describe('Minutos'),
    optional: z.boolean().default(false).describe('Lección opcional (más formal); se marca en el temario'),
    description: z.string().optional(),
    objectives: z.array(z.string()).min(1),
    prerequisites: z.array(z.string()).default([]),
    slides: reference('diapositivas').optional(),
    video: z
      .object({
        src: z.string(),
        poster: z.string().optional(),
        title: z.string(),
        caption: z.string().optional(),
      })
      .optional(),
    materials: z
      .array(z.object({ title: z.string(), file: z.string(), description: z.string().optional() }))
      .default([]),
    updated: z.coerce.date(),
    draft: z.boolean().default(false),
  }),
});

// Slides: src/content/cursos/<slug>/diapositivas/NN-<lesson>.md  → id "<slug>/<lesson>"
const diapositivas = defineCollection({
  loader: glob({
    pattern: '*/diapositivas/*.md',
    base: BASE,
    generateId: ({ entry }) => {
      const [course, , file] = entry.split('/');
      return `${course}/${stripOrder(file)}`;
    },
  }),
  schema: z.object({
    title: z.string(),
  }),
});

export const collections = { cursos, lecciones, diapositivas };
