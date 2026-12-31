// A drawing callout is not a catalog identity until the schematic owner has
// explicitly resolved it. Never use unresolved source identifiers for lookup.
export function schematicPartLookupSku(part, projectedRouteIsComplete) {
  return part?.resolution_state === 'resolved' && !projectedRouteIsComplete
    ? part?.sku || null
    : null;
}

export function schematicPartReference(part) {
  if (part?.resolution_state !== 'resolved') {
    return { label: 'Diagram callout', value: part?.part_ref || '' };
  }
  if (part?.sku) return { label: 'SKU', value: part.sku };
  if (part?.mpn) return { label: 'Part number', value: part.mpn };
  return { label: 'Diagram callout', value: part?.part_ref || '' };
}

export function schematicPartStatus(part) {
  if (part?.resolution_state === 'not_sold') return 'Not sold online';
  if (part?.resolution_state !== 'resolved') return 'Part match not verified';
  if (part?.orderable === false || part?.available === false) return 'Not currently available online';
  return '';
}
