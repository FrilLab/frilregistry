import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtemp, readFile, readdir, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const cli = join(root, 'node_modules', 'friladd', 'bin', 'friladd.js');

function friladd(...args) {
  return execFileSync(process.execPath, [cli, ...args], { cwd: root, encoding: 'utf8' });
}

function run(...args) {
  return JSON.parse(friladd(...args, '--json')).data;
}

async function withProject(check) {
  const project = await mkdtemp(join(tmpdir(), 'friladd-example-'));
  try {
    await check(project);
  } finally {
    await rm(project, { recursive: true, force: true });
  }
}

assert.equal(friladd('--version').trim(), 'friladd 0.2.3');
execFileSync(process.execPath, ['examples/generated/build-registry.mjs', '--check'], { cwd: root });

const registries = new Map();
for (const directory of ['source', 'ui', 'asset', 'generated']) {
  const source = join(root, 'examples', directory);
  const path = join(source, 'registry.json');
  const manifest = JSON.parse(await readFile(path, 'utf8'));
  registries.set(directory, { source, path, manifest });
  const report = run('registry', 'verify', '--registry', path);
  assert.equal(report.itemCount, manifest.items.length, directory);
  assert.equal(report.fileCount, manifest.items.reduce((sum, item) => sum + item.files.length, 0), directory);
  console.log(`Verified ${directory}: ${report.itemCount} items, ${report.fileCount} files`);
}

async function checkFiles(project, directory, itemId) {
  const { source, manifest } = registries.get(directory);
  const item = manifest.items.find(item => (item.id ?? item.name) === itemId);
  for (const file of item.files) {
    assert.deepEqual(await readFile(join(project, file.target)), await readFile(join(source, file.source)), file.target);
  }
}

for (const [directory, item] of [['source', 'clamp'], ['ui', 'disclosure'], ['asset', 'blue-pixel']]) {
  await withProject(async project => {
    const selector = ['--registry', registries.get(directory).path, '--project', project];
    const plan = run('add', item, ...selector, '--dry-run');
    assert.equal(plan.dryRun, true);
    assert.deepEqual(await readdir(project), []);
    run('add', item, ...selector);
    await checkFiles(project, directory, item);
  });
}

await withProject(async project => {
  friladd('registry', 'add', 'example-helpers', registries.get('generated').path, '--project', project);
  friladd('registry', 'add', 'example-pixels', registries.get('asset').path, '--project', project);

  const packagePlan = run('add', 'example-helpers/class-names', '--project', project, '--dry-run');
  assert.equal(packagePlan.packages[0].name, 'clsx');
  assert.deepEqual(await readdir(project), ['.friladd.json']);
  run('add', 'example-helpers/class-names', '--project', project);
  await checkFiles(project, 'generated', 'class-names');

  const selection = ['add', 'example-helpers/pixel-badge', '--managed', '--project', project];
  const before = await readdir(project);
  const dependencyPlan = run(...selection, '--dry-run');
  assert.deepEqual(dependencyPlan.items.map(item => item.itemId), ['blue-pixel', 'pixel-badge']);
  assert.deepEqual(await readdir(project), before);

  const installed = run(...selection);
  assert.deepEqual(installed.items.map(item => item.itemId), ['blue-pixel', 'pixel-badge']);
  await checkFiles(project, 'generated', 'pixel-badge');
  await checkFiles(project, 'asset', 'blue-pixel');
  run('status', '--check', '--project', project);
});
console.log('Verified example dry runs, installed bytes, package requirements and dependency order');
