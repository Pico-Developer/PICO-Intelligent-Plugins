/*
 * Copyright 2026 PICO Immersive Pte. Ltd.
 * SPDX-License-Identifier: Apache-2.0
 */

import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

// Shared by validation and every Gradle launcher: the nearest ancestor wrapper
// owns both the build invocation and its input tree (including sibling projects).
export async function resolveGradleRoot(target, signal) {
  let directory = await fs.realpath(target);
  for (;;) {
    signal?.throwIfAborted();
    try {
      if ((await fs.stat(path.join(directory, 'gradlew'))).isFile()) return directory;
    } catch (error) {
      if (error.code !== 'ENOENT') throw error;
    }
    const parent = path.dirname(directory);
    if (parent === directory) return null;
    directory = parent;
  }
}

if (process.argv[1] && (await fs.realpath(process.argv[1])) === fileURLToPath(import.meta.url)) {
  try {
    const [target, ...extra] = process.argv.slice(2);
    if (!target || extra.length) throw new Error('Usage: gradle-root.mjs <target>');
    console.log((await resolveGradleRoot(target)) ?? '');
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
