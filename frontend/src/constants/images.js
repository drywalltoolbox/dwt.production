/**
 * frontend/src/constants/images.js
 *
 * Centralized image constants.
 *
 * Product galleries must never emit environment-relative placeholder URLs such as
 * /no-image-placeholder.webp. Use the catalog's shared, bundled photo-coming-soon
 * artwork as the rendering fallback so every storefront surface shows the same
 * intentional image without persisting a placeholder URL as product media.
 */

import PHOTO_COMING_SOON_IMAGE from '../../../products/launch/media/media/Photo-Coming-Soon-Placeholder.webp';

export const PLACEHOLDER_IMAGE = PHOTO_COMING_SOON_IMAGE;

export function isCatalogPlaceholderImage(source) {
  const normalized = String(source || '').trim().toLowerCase().split(/[?#]/, 1)[0];
  return normalized.includes('photo-coming-soon-placeholder.webp')
    || normalized.includes('no-image-placeholder');
}
