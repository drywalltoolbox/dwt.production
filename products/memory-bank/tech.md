# Drywall Toolbox — technology orientation

## Production context

The launched customer site is `https://drywalltoolbox.com/`; treat it as the production target. The repository describes the intended current storefront and backend architecture, but a repository commit is not proof that every file is deployed. Confirm the production build and active backend when an operational decision depends on them. `/staging/` is a separate environment and `build:staging` is not the production build.

## Frontend

The tracked [frontend package](../../frontend/package.json) declares React 19, React Router 7, Webpack 5, Tailwind CSS 4, Framer Motion 11, DOMPurify, Lucide and Base UI. Dependency declarations describe the build, not proof of deployment or active use on every page. Inspect the lockfile, webpack configuration and implementation for current versions, output paths, aliases and runtime behavior.

Run frontend commands from `frontend/` after following the project's setup requirements:

```bash
npm run dev
npm run build
npm run build:staging
npm run lint
```

The package scripts define the actual build steps, including asset generation and contract checks. The production and staging scripts use distinct environment settings. Inspect them before changing deployment or configuration; build completion is not deployment or runtime verification.

## Backend and integrations

WordPress and WooCommerce run the commerce backend; DTB custom behavior is in tracked MU plugins and theme integration. WordPress REST and the WooCommerce Store API provide relevant interfaces. Action Scheduler executes asynchronous backend work; provider adapters live in the relevant DTB modules. Check the active module, route registration and configuration before relying on a specific endpoint, authentication method, provider, webhook or version.

## Configuration and operations

Do not put secrets, WooCommerce consumer keys or sensitive payment fields in frontend code. Public build configuration is not a secret store. Environment settings, payment availability, live versions and integration connectivity are runtime facts: verify them through the appropriate connected system when needed. Staging may share live commerce data.

GitHub is the source repository. Site deployment and live WordPress state are separate from source changes; inspect the current workflow or managed deployment mechanism for the relevant target. A merge, a deployment and a verified runtime are three different outcomes.

## Sources and review

Derived from [frontend/package.json](../../frontend/package.json), [AGENTS.md](../../AGENTS.md) and the [MU-plugin loader](../../drywalltoolbox/wp/wp-content/mu-plugins/00-dtb-loader.php), reviewed against commit `f9e054e0756f9d8743f16fcb47974542a9542e1f` on 2026-12-27. The connected WordPress site identified its URL as `https://drywalltoolbox.com`; its build-info endpoint did not expose a configured source workspace or a deployed commit. Production frontend and backend versions were not independently verified in this review. Revisit when build tooling, backend composition or deployment boundaries change.
