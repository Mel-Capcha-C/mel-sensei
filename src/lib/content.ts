import { getCollection, type CollectionEntry } from 'astro:content';

const showDrafts = import.meta.env.DEV;

export async function getCourses() {
  const courses = await getCollection('cursos', (c) => showDrafts || c.data.status === 'publicado');
  return courses.sort((a, b) => a.data.order - b.data.order);
}

export async function getLessons(courseId: string) {
  const lessons = await getCollection(
    'lecciones',
    (l) => l.data.course.id === courseId && (showDrafts || !l.data.draft),
  );
  return lessons.sort((a, b) => a.data.order - b.data.order);
}

export const lessonSlug = (lesson: CollectionEntry<'lecciones'>) => lesson.id.split('/')[1];

export const formatMinutes = (min: number) =>
  min < 60 ? `${min} min` : `${Math.floor(min / 60)} h ${min % 60 ? `${min % 60} min` : ''}`.trim();

export const formatDate = (d: Date) =>
  d.toLocaleDateString('es', { year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' });
