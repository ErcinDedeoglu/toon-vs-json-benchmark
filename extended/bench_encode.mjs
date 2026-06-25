// Encode every extended dataset to TOON.
import * as toon from '@toon-format/toon';
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const files = readdirSync(ROOT + '/data_ext').filter((f) => f.endsWith('.json') && f !== 'manifest.json');
for (const f of files) {
  const id = f.replace(/\.json$/, '');
  const data = JSON.parse(readFileSync(ROOT + '/data_ext/' + f, 'utf8'));
  writeFileSync(ROOT + '/out_ext/' + id + '__toon.txt', toon.encode(data));
  console.log('toon', id);
}
console.log('TOON ENCODE DONE');
