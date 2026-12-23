// Keep historical brand identities intact while suppressing retired brands
// from customer-facing discovery surfaces.
export function isHiddenStorefrontBrand(brand) {
  const values = brand && typeof brand === 'object'
    ? [brand.slug, brand.key, brand.label, brand.name, brand.id]
    : [brand];
  return values.some((value) => /^asgard(?:[-_\s]+(?:tools|parts))?$/i.test(String(value || '').trim()));
}
