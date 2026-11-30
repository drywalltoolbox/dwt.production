export async function load(url, context, nextLoad) {
  if (/\.(?:webp|png|jpe?g|svg)(?:\?.*)?$/i.test(url)) {
    return { format: 'module', shortCircuit: true, source: 'export default "test-asset";' };
  }
  return nextLoad(url, context);
}
