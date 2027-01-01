# Shane Gilbertie — Personal Website

A single-page academic and research portfolio built with Astro. Public deployment requires the owner’s approval.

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
- `docs/QA.md`: release checks.
- `docs/DEPLOYMENT.md`: hosting, domain connection and update instructions.

The initial configuration targets the GitHub Pages project path `/Personal-Website`. The manual GitHub Actions workflow runs tests, builds and audits the website before deployment from `main`. See `docs/DEPLOYMENT.md` for the initial release and custom domain setup.
