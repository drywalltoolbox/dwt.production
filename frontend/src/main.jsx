import './bootstrapRuntimeAssetBase.js';
import { StrictMode, useEffect } from 'react';
import { createRoot } from 'react-dom/client';
import { HelmetProvider } from 'react-helmet-async';
import '@fontsource-variable/geist/wght.css';
import '@fontsource-variable/geist/wght-italic.css';
import '@fontsource/barlow-semi-condensed/700-italic.css';

/* Canonical global order: utilities -> tokens -> layout foundation. */
import './index.css';
import './styles/storefront-tokens.css';
import './styles/responsive-foundation.css';

/* Shared feature and component authorities. */
import './styles/machined-design.css';
import './styles/hero-section.css';
import './styles/trusted-brands.css';
import './styles/home-hero.css';
import './styles/home-hero-desktop.css';
import './styles/storefront-shell.css';
import './styles/storefront-sections.css';
import './styles/storefront-product-card.css';
import './styles/storefront-drawer.css';
import './styles/storefront-cart-sheet.css';
import './styles/storefront-search-product-cards.css';
import './styles/storefront-visibility.css';
import './styles/cart-interaction-feedback.css';
import './styles/add-to-cart-button.css';
import './styles/loading-transitions.css';
import './styles/global-typography.css';

/* Shared timing/easing authority loads after feature appearance styles so
 * component geometry remains local while transition behavior stays global. */
import './styles/storefront-motion.css';

/* Shared cross-route responsive defaults; route CSS stays feature-scoped. */
import './styles/responsive-shared.css';
import './styles/side-sheet.css';

import { initializeGeminiStorefront } from './integrations/geminiStorefront.js';
import App from './App.jsx';
import ErrorBoundary from './components/system/AppErrorBoundary.jsx';
import GlobalMotionProvider from './components/motion/GlobalMotionProvider.jsx';
import { installRepairPackageSelectionRuntime } from './utils/repairPackageSelectionRuntime.js';

// Remove credential fields left by the retired browser WooCommerce client.
// WooCommerce authentication and administration now remain server-owned.
if (typeof window !== 'undefined') {
  try {
    window.localStorage.removeItem('woocommerce_config');
    window.sessionStorage.removeItem('woocommerce_config');
  } catch {
    // Browser storage may be unavailable in private or hardened contexts.
  }
}

// Note: the legacy schematicPageLabelRuntime / mobileSchematicNavRuntime
// global DOM/history runtimes were schematics-only compatibility shims for
// the old, now-removed frontend/src/pages/Schematics.jsx implementation.
// The /parts route (frontend/src/pages/SchematicsPage.jsx) owns replacement
// parts and schematic discovery through React state and React Router.
installRepairPackageSelectionRuntime();

// The hosted Gemini widget performs multiple third-party requests. Start its
// same-origin configuration/bootstrap after the browser has time to render
// the route and its primary product media.
if (typeof window !== 'undefined') {
  const startGemini = () => { void initializeGeminiStorefront(); };
  window.setTimeout(() => {
    if ('requestIdleCallback' in window) {
      window.requestIdleCallback(startGemini, { timeout: 1500 });
    } else {
      startGemini();
    }
  }, 2500);
}

function markAppMounted() {
  if (typeof document === 'undefined') return;

  // The server-rendered route content is a no-JavaScript fallback. Once React
  // has mounted, remove it instead of merely hiding it: keeping both trees in
  // the DOM duplicates headings, landmarks, and crawlable text.
  document.querySelector('[data-dtb-route-content]')?.remove();
  document.documentElement.setAttribute('data-dtb-app-mounted', 'true');
  document.getElementById('root')?.setAttribute('aria-busy', 'false');

  const bootUrl = new URL(window.location.href);
  if (bootUrl.searchParams.has('_boot')) {
    bootUrl.searchParams.delete('_boot');
    window.history.replaceState(window.history.state, '', bootUrl.pathname + bootUrl.search + bootUrl.hash);
  }

  // Tell the entry-bundle watchdog that React mounted successfully, then clear
  // any retry marker left by a prior failed entry bundle.
  try {
    window.sessionStorage.removeItem('dtb:boot-retry');
  } catch {
    // Session storage can be unavailable in strict/private browsing modes.
  }
}

function AppMountedMarker() {
  useEffect(() => {
    markAppMounted();
    return undefined;
  }, []);

  return null;
}

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <HelmetProvider>
      <GlobalMotionProvider>
        <ErrorBoundary>
          <AppMountedMarker />
          <App />
        </ErrorBoundary>
      </GlobalMotionProvider>
    </HelmetProvider>
  </StrictMode>,
);
