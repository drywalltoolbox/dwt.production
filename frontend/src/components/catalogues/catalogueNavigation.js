export function catalogueSpread(pageIndex, pageCount, orientation) {
  const index = Math.max(0, Math.min(pageIndex, pageCount - 1));
  if (orientation !== 'landscape' || index === 0) return [index];
  const start = index % 2 === 1 ? index : index - 1;
  return start + 1 < pageCount ? [start, start + 1] : [start];
}

export function catalogueSpreads(pageCount, orientation) {
  const spreads = [];
  for (let index = 0; index < pageCount;) {
    const spread = catalogueSpread(index, pageCount, orientation);
    spreads.push(spread);
    index += spread.length;
  }
  return spreads;
}

export function spreadLabel(spread) {
  return spread.length === 1 ? String(spread[0] + 1) : (spread[0] + 1) + '–' + (spread[1] + 1);
}

export function parsePageJump(value, pageCount) {
  const match = /^\s*(\d+)(?:\s*[-–]\s*(\d+))?\s*$/.exec(value);
  if (!match) return null;
  const first = Number(match[1]);
  const last = match[2] ? Number(match[2]) : first;
  return Number.isSafeInteger(first) && Number.isSafeInteger(last) &&
    first >= 1 && last >= first && last <= pageCount ? first : null;
}
