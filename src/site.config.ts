// Datos del sitio.
export const SITE = {
  name: 'Mel Sensei',
  tagline: 'Ideas difíciles, explicadas paso a paso',
  description:
    'Cursos y presentaciones sobre estimación probabilística, robótica y más, con fórmulas, código y animaciones.',
  lang: 'es',
  // Marca el sitio como "datos de ejemplo" (muestra un aviso arriba). Poner en false al publicar.
  placeholder: false,
  author: {
    name: 'Mel Capcha',
    bio: 'Ingeniero Mecatrónico de la UNI apasionado por la robótica, la música y la lectura.',
  },
  links: [
    { label: 'GitHub', href: 'https://github.com/Mel-Capcha-C' },
    { label: 'LinkedIn', href: 'https://www.linkedin.com/in/mel-kluivert-russel-capcha-chanca-123a301b3' },
    { label: 'YouTube', href: 'https://www.youtube.com/@melkc8892' },
    { label: 'Instagram', href: 'https://www.instagram.com/mel.capcha' },
  ],
  email: 'mel.capcha.c@uni.pe',
  upcoming: [
    { title: 'Japonés para principiantes', description: 'Hiragana, katakana y gramática N5, con furigana y audio.' },
  ],
};

export const url = (path: string) => `${import.meta.env.BASE_URL.replace(/\/$/, '')}${path}`;
