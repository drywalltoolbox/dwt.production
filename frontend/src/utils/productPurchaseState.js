export function getProductPurchaseState({ isOutOfStock, isPurchasable = true, needsVariation, hasCompleteSelection, hasMatchingVariation, variationsLoading }) {
  if (isOutOfStock) return { label: 'Out of Stock', allowed: false };
  if (needsVariation && !hasCompleteSelection) return { label: 'Select Options', allowed: false };
  if (needsVariation && !hasMatchingVariation) {
    return { label: variationsLoading ? 'Checking options…' : 'Unavailable', allowed: false };
  }
  if (!isPurchasable) return { label: 'Unavailable', allowed: false };
  return { label: 'Add to Cart', allowed: true };
}
