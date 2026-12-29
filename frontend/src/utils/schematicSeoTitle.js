/** Build the same concise schematic title as the server-rendered route. */
export function buildSchematicSeoTitle(brand, tool, variant = null) {
  const sku = String(variant?.sku || '').trim();
  const label = String(variant?.label || '').trim();
  let name = String(tool || '').trim();
  const maker = String(brand || '').trim();
  if (maker && name.toLowerCase().startsWith(`${maker.toLowerCase()} `)) {
    name = name.slice(maker.length).trim();
  }
  if (sku) {
    name = name.replace(/\s*\([a-z0-9-]*x{2,}[a-z0-9-]*\)/gi, '');
    const escapedSku = sku.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    name = name.replace(new RegExp(`(?<![a-z0-9])\\(?${escapedSku}\\)?(?![a-z0-9])`, 'gi'), '');
  }
  name = name.trim()
    .replace(/\s+Parts(?:\s+Diagram)?$/i, '')
    .replace(/\s+Parts (?:Schematic )?Diagram(?:\s*&\s*Schematic)?$/i, '').trim();
  return [maker, sku || label, name, 'Parts Diagram'].filter(Boolean).join(' ');
}

/** Build a schematic description without repeating a maker already in the tool name. */
export function buildSchematicSeoDescription(brand, tool) {
  const maker = String(brand || '').trim();
  let name = String(tool || '').trim();
  if (maker) {
    const escapedMaker = maker.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    name = name.replace(new RegExp(`^(?:${escapedMaker}\\s+)+`, 'i'), '');
  }
  const subject = [maker, name].filter(Boolean).join(' ');
  return `View the ${subject} parts diagram, identify numbered callouts, and open linked replacement parts.`;
}
