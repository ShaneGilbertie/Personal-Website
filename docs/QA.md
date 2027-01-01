# Website release checks

Run these steps before merging a website update or publishing:

```sh
npm ci
npm test
npm run build
python tools/audit_site.py
npm run preview
```

The audit checks local links, anchors, image alt attributes, ARIA references,
download files, ZIP integrity, PDF signatures, and social-preview metadata.
It does not verify external destinations, web rendering, or full accessibility.

## Browser review

- [ ] Open the preview in Chrome or Edge and Firefox; check Safari on an available Apple device.
- [ ] Check desktop, tablet, and phone layouts, including both color themes.
- [ ] Use Tab, Enter, and Escape to test navigation, nested menus, and section disclosure controls.
- [ ] Test the automatic photo gallery and reduced-motion preferences.
- [ ] Rotate and adjust the particle collision; test solenoid direction and visibility.
- [ ] Test N-body and N-pendulum controls, including resets and changes to parameters.
- [ ] Open the CV, presentation, plots, source downloads and external research links.
- [ ] Check that the contact details and research descriptions are approved for public use.
- [ ] Inspect the browser console for errors and confirm WebGL fallback works where needed.

The canonical and Open Graph URLs use the configured Astro site and base path.
Update those settings and rerun the checks if a custom domain is adopted.
Deployment and domain configuration require owner approval.
