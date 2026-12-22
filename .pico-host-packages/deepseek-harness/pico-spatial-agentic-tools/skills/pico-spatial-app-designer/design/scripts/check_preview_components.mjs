import fs from 'node:fs/promises';
import { checkPreviewComponents } from './design-handoff.mjs';

const files = process.argv.slice(2);
if (files.length !== 1) {
  console.error('Usage: node check_preview_components.mjs <preview.html>');
  process.exitCode = 2;
} else {
  const issues = checkPreviewComponents(await fs.readFile(files[0], 'utf8'));
  console.log(
    JSON.stringify(
      {
        status: issues.length ? 'FAIL' : 'PASS',
        issues,
        scope:
          'Static SegmentControl parameters and planar TabBar shell placement only; rendered alignment and spacing require visual review.',
      },
      null,
      2,
    ),
  );
  process.exitCode = issues.length ? 1 : 0;
}
