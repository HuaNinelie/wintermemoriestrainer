import fs from 'fs';
import path from 'path';
import vm from 'vm';

const DEFAULT_ROOT = 'D:/Program Files (x86)/Steam/steamapps/common/Winter Memories';
const CANDIDATES = [
  process.env.WINTER_ROOT,
  DEFAULT_ROOT,
  'C:/Program Files (x86)/Steam/steamapps/common/Winter Memories',
  'C:/Program Files/Steam/steamapps/common/Winter Memories',
  'D:/SteamLibrary/steamapps/common/Winter Memories',
  'E:/SteamLibrary/steamapps/common/Winter Memories',
].filter(Boolean);

function findRoot() {
  for (const root of CANDIDATES) {
    if (
      fs.existsSync(path.join(root, 'www/save')) &&
      fs.existsSync(path.join(root, 'www/js/libs/lz-string.js'))
    ) {
      return root;
    }
  }
  return null;
}

const GAME_ROOT = findRoot();
if (!GAME_ROOT) {
  console.error('Winter Memories install directory not found.');
  process.exit(1);
}
const LZ_PATH = path.join(GAME_ROOT, 'www/js/libs/lz-string.js');
const SAVE_DIR = path.join(GAME_ROOT, 'www/save');

vm.runInThisContext(fs.readFileSync(LZ_PATH, 'utf8'));

const WANTED = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 15, 134, 136, 137, 138, 139, 140, 158, 221, 222, 223, 224, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 435, 436, 437, 438, 439, 440];
const out = {};

for (let slot = 1; slot <= 16; slot++) {
  const file = path.join(SAVE_DIR, `file${slot}.rpgsave`);
  if (!fs.existsSync(file)) continue;
  try {
    const raw = fs.readFileSync(file, 'utf8');
    const data = JSON.parse(LZString.decompressFromBase64(raw));
    const vars = data.variables && data.variables._data && data.variables._data['@a'];
    if (!Array.isArray(vars)) continue;
    out[slot] = {
      length: vars.length,
      values: {},
    };
    for (const id of WANTED) {
      out[slot].values[id] = typeof vars[id] === 'number' ? vars[id] : null;
    }
  } catch {
    // Ignore unreadable slots.
  }
}

process.stdout.write(JSON.stringify(out));
