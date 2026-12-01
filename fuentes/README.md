# Material fuente

Aquí van los documentos de partida de cada curso: PDF de clases, apuntes y las
transcripciones a Markdown que se hacen de ellos. **No se suben a GitHub** (`.gitignore`
ignora todo excepto este archivo), porque el repositorio es público y el material puede
tener derechos de autor.

```
fuentes/
├── filtro-bayes/      Tema 3.1 y 3.2 (PDF) + tema3p2_bayes_filter.md
├── filtro-kalman/     Tema 3.3 y 3.4 (PDF) + tema3p3_expectations_gaussian.md
└── <nuevo-curso>/     PDF + <tema>.md
```

Flujo recomendado con Claude Code:

1. Copia los PDF a `fuentes/<curso>/` (desde tu PC: `scp -P 22022 *.pdf root@143.95.191.188:/home/mel/data/claude/mel-sensei/fuentes/<curso>/`).
2. Pide una transcripción a Markdown una sola vez. Las sesiones siguientes leen el `.md`,
   que ocupa mucho menos contexto que las páginas del PDF como imágenes.
3. En otro PC, copia esta carpeta a mano si la necesitas: no viaja con `git clone`.
