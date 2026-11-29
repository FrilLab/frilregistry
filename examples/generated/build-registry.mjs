import { createHash } from 'node:crypto';
import { lstat, readdir, readFile, writeFile } from 'node:fs/promises';

const resources = new URL('resources/', import.meta.url);
const output = new URL('registry.json', import.meta.url);
const manifest = { schemaVersion: 2, id: 'org.example.helpers', name: 'example-helpers', items: [] };

for (const filename of (await readdir(resources)).sort()) {
  if (!filename.endsWith('.json')) continue;

  const item = JSON.parse(await readFile(new URL(filename, resources), 'utf8'));
  for (const file of item.files) {
    // This example stores its input files directly under files/.
    if (!/^files\/[a-z0-9][a-z0-9._-]*$/i.test(file.source)) {
      throw new Error(`Expected a file directly under files/: ${file.source}`);
    }
    const source = new URL(file.source, output);
    if (!(await lstat(source)).isFile()) throw new Error(`Expected a regular file: ${file.source}`);

    const bytes = await readFile(source);
    file.sha256 = createHash('sha256').update(bytes).digest('hex');
    file.size = bytes.length;
  }
  manifest.items.push(item);
}

const json = JSON.stringify(manifest, null, 2) + '\n';
if (process.argv.includes('--check')) {
  if (json !== await readFile(output, 'utf8')) {
    throw new Error('Generated registry is stale. Run node examples/generated/build-registry.mjs');
  }
} else {
  await writeFile(output, json);
}
