// Encode the dataset to TOON using the official reference implementation.
import * as toon from '@toon-format/toon';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const data = JSON.parse(readFileSync(ROOT + '/data/data.json', 'utf8'));
const out = toon.encode(data);
writeFileSync(ROOT + '/data/toon.txt', out);
console.log('-> wrote data/toon.txt (' + out.length + ' chars)');
