# Hosting and deployment

The Astro build is static; GitHub Pages hosts only the generated `dist/` directory.
The repository remains under the owner's GitHub account. No external server,
database or hosting subscription is required for this public portfolio.

## Initial release

1. Obtain the owner's explicit approval to make the website publicly accessible,
   including the downloadable CV, academic email and permitted research materials.
2. Review and merge the website pull request into `main` after the checks pass.
3. In the repository, open **Settings → Pages**. Under **Build and deployment**,
   set **Source** to **GitHub Actions**. The deployment workflow is already supplied.
4. In **Actions**, select **Deploy academic website to GitHub Pages**, choose
   **Run workflow**, select the `main` branch, and run it.
5. Wait for the build, tests, integrity audit and deployment to succeed.
6. Open the deployment URL from the workflow or Pages settings. The initial
   project URL is https://shanegilbertie.github.io/Personal-Website/.
7. Follow `docs/QA.md` to review the live site on phones and desktops.

The deployment workflow is manual and only runs from `main`; pushes and pull
requests cannot publish automatically. Repeat step 4 after merging approved
updates. Automatic deployment can be enabled separately if the owner requests it.

## Connecting a personal domain later

The owner chooses and registers the domain through a registrar of their choice.
Use GitHub's official instructions to verify the domain, enter the desired custom
domain in **Settings → Pages**, and configure the required DNS records. The exact
records depend on whether the owner chooses an apex domain or a subdomain.

Update `astro.config.mjs`: set `site` to the confirmed HTTPS custom domain and
remove the repository `base` (the website will be hosted at the domain root).
Rebuild, run the audit, and deploy the updated configuration. Confirm HTTPS,
redirects, images, downloads, and deep links at the new address.

Official references:
- https://docs.astro.build/en/guides/deploy/github/
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site
