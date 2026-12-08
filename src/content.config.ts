import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const source = z.object({ label: z.string(), url: z.string().url() });

const articles = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/articles' }),
  schema: z.object({
    title: z.string(),
    category: z.enum(['basics', 'research', 'korea', 'care']),
    date: z.coerce.date(),
    summary: z.string(),
    pinned: z.boolean().default(false),
    sources: z.array(source).default([]),
  }),
});

const qna = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/qna' }),
  schema: z.object({
    question: z.string(),
    topic: z.string(),
    asked: z.coerce.date(),
    updated: z.coerce.date(),
    version: z.string(), // 현재 답변 버전, 예: 'v1.1'
    status: z.enum(['open', 'growing', 'settled']).default('open'),
    short: z.string(), // 패널에 보이는 한두 줄 요약 답변
    order: z.number().default(100),
  }),
});

export const collections = { articles, qna };
