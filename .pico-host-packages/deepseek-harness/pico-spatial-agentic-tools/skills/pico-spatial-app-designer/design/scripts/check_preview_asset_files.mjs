// Validate the project-local files discovered during Preview preflight.
import fs from 'node:fs';
import { checkPreviewAssetFiles } from './design-handoff.mjs';

try {
  const input = JSON.parse(fs.readFileSync(0, 'utf8'));
  if (typeof input.projectRoot !== 'string' || !Array.isArray(input.assets)) {
    throw new Error('Expected projectRoot and assets[].');
  }
  const issues = await checkPreviewAssetFiles({
    assets: input.assets,
    projectRoot: input.projectRoot,
  });
  console.log(JSON.stringify({ issues }));
  process.exitCode = issues.length ? 1 : 0;
} catch (error) {
  console.log(JSON.stringify({ issues: [{ code: 'asset-checker', message: String(error) }] }));
  process.exitCode = 2;
}
