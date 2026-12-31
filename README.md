# Shane Gilbertie — Personal Website

A single-page academic and research portfolio built with Astro. This is an initial development prototype; academic content and scientific media require review before publication.

## Local development

Requirements: Git, Node.js (see the engine in package.json), and npm.

```bash
npm ci
npm run dev
```

Open the URL printed by Astro. To build and preview the generated site:

```bash
npm run build
npm run preview
```

## Project organization

- `src/pages/index.astro`: page composition.
- `src/components`: navigation and expandable sections.
- `src/content/profile.json`: editable draft content; no layout code needed for basic updates.
- `src/styles/site.css`: appearance, responsive layout and color themes.
- `docs/DESIGN.md`: agreed project scope and roadmap.
- `docs/ASSETS.md`: content and media collection checklist.

The initial configuration targets the GitHub Pages project path `/Personal-Website`. When the custom domain is confirmed, adjust the Astro site and base settings and activate deployment separately. No live site has been published by this branch.
