const fs = require('node:fs');
const path = require('node:path');

const outputRoot = path.resolve(__dirname, '..', '..', 'dist');
const indexPath = path.join(outputRoot, 'index.html');
const privateIndexPath = path.join(outputRoot, 'private-index.html');

if (!fs.existsSync(indexPath)) {
  throw new Error('Cannot prepare the private route shell because dist/index.html is missing.');
}

const publicShell = fs.readFileSync(indexPath, 'utf8');
const robotsMetaPattern = /(<meta\s+name="robots"[^>]*content=")[^"]+("[^>]*>)/i;
if (!robotsMetaPattern.test(publicShell)) {
  throw new Error('Cannot prepare the private route shell because the public robots metadata is missing.');
}

const privateShell = publicShell.replace(robotsMetaPattern, '$1noindex, follow$2');
if (privateShell === publicShell) {
  throw new Error('The private route shell did not receive distinct noindex metadata.');
}

fs.writeFileSync(privateIndexPath, privateShell, 'utf8');
process.stdout.write('Prepared dist/private-index.html with noindex, follow metadata.\n');
