# Website design and development brief

## Agreed requirements

- Dedicated, symbol-led scientific interests immediately after the introductory divider and before About me; academic work has a collapsed parent with independently expandable presentations/conferences, coursework, technical skills and professional experience; recognition and leadership has nested honors/awards and leadership/organizations sections.
- Academic timeline under About, divided into past, present and future with planned milestones explicitly labeled. Project sections support downloadable code, inline source, figures, and supporting documentation where available.
- Single-page academic and research portfolio. Name as identity; no separate logo or non-academic hobbies.
- Research and computational projects have collapsible parent sections and independent, directly linkable expandable entries; the top Research & projects menu has nested categories driven by the same profile data.
- Left introduction and right professional portrait with an offset palette-accented frame; on narrow phones retain the portrait beside the name and place biography and actions across the full width below; sticky navigation with dropdowns; summaries remain visible and details expand.
- Approximate reference palette: black, purple, copper, amber and cream. Light and dark themes.
- Hybrid academic and scientific aesthetic, retaining the original typography and responsive layout. An SG initials favicon identifies browser tabs; the academic footer uses the existing professional links. Restrained gradient dividers, hover accents and native disclosure transitions respect reduced-motion preferences.
- A slim full-width decorative particle-collision banner below the navigation, and a selectable interactive gallery for electromagnetic induction, N-body and N-pendulum at the bottom before the footer. The induction visualization supports camera orbit, playback and model parameter controls; the mechanics demonstrations support playback and model settings. The induction film is a WebGL fallback and the collider poster is a reduced-motion fallback. Synthetic/idealized physical models, not measured events or comprehensive detector or circuit simulations.
- Horizontally looping filmstrip above interactive simulations, mixing scientific and personal photographs with brief captions, source links and license credits. Supports continuous right-to-left motion, arrows, touch scrolling, interaction pauses and reduced motion; image metadata lives in src/content/gallery.json.
- Level II interactive project demonstrations: N-body, N-pendulum and selected MATLAB work. Reuse the owner's numerical code where suitable; validate ports against original outputs.
- No comprehensive mathematical notes or chronological research log in the initial scope.
- Astro static site, HTML/CSS/JS, structured content, GitHub Pages, custom domain (not yet chosen/registered).
- Mobile, keyboard and reduced-motion support.

## Milestones

1. Foundation: source structure, initial visual layout and basic interactions.
2. Academic content: review portrait, biography, CV, research and assets with Shane.
3. Scientific media: prerender, optimize and integrate animation controls; source gallery with credits.
4. Interactive projects: review original code and implement validated browser demos.
5. Test and deploy: accessibility, performance, mobile, GitHub Pages and domain.
6. Maintenance: document workflows and confirm the owner can update content independently.
