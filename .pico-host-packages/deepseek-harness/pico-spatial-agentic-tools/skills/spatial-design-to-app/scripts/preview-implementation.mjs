/*
 * Copyright 2026 PICO Immersive Pte. Ltd.
 * SPDX-License-Identifier: Apache-2.0
 */

import fs from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const contractVersion = 'preview-implementation/v1';

// Derived reading guidance. Preview indexes remain source facts, not a second authored spec.
export async function loadPreviewImplementation() {
  const referenceRoot = new URL('../app-reference/', import.meta.url);
  const catalogUrl = new URL('catalog.json', referenceRoot);
  const bytes = await fs.readFile(catalogUrl);
  const catalog = JSON.parse(bytes.toString('utf8'));
  const catalogSha256 = createHash('sha256').update(bytes).digest('hex');
  const references = new Map();
  const reference = (key, files) => {
    if (!Array.isArray(files) || !files.length)
      throw new Error(`Missing implementation references for ${key}`);
    references.set(key, { key, read: files });
    return key;
  };
  const classify = (el) => {
    const family = catalog.components[el.name];
    if (family) {
      const entry = catalog.families[family];
      const nativeComponents = catalog.componentNative?.[el.name] ?? entry?.nativeComponents;
      if (
        !Array.isArray(entry?.nativeComponents) ||
        !Array.isArray(nativeComponents) ||
        !nativeComponents.length ||
        nativeComponents.some((name) => !entry.nativeComponents.includes(name))
      )
        throw new Error(`Invalid native component mapping for ${el.name}`);
      return {
        policy: 'native-required',
        family,
        nativeComponents,
        reference: reference(family, entry.read),
      };
    }
    const special = catalog.previewNodes?.[el.name];
    if (special?.policy === 'native-container')
      return {
        ...special,
        reference: reference(
          `container:${special.container}`,
          catalog.containers[special.container],
        ),
      };
    if (special) return special;
    if (el.name.startsWith('sui-'))
      return {
        policy: 'unresolved',
        reason: 'No catalog mapping. Resolve before replacing with custom UI.',
      };
    if (
      ['html', 'head', 'meta', 'link'].includes(el.name) ||
      (el.name === 'title' && el.parent?.name === 'head')
    )
      return {
        policy: 'preview-only',
        reason: 'HTML document metadata or wrapper; classify children independently.',
      };
    if (['img', 'image', 'use', 'object', 'video', 'audio', 'source'].includes(el.name))
      return {
        policy: 'resource-content',
        reference: reference('resources', [
          'common/resource-loading.md',
          'common/ResourceExamples.kt',
        ]),
      };
    return {
      policy: 'compose-content',
      reference: reference('composition', [
        'common/layout.md',
        'common/custom-content.md',
        'common/state-and-actions.md',
      ]),
    };
  };
  return {
    identity: `${contractVersion}:${catalogSha256}`,
    context: {
      contractVersion,
      catalog: fileURLToPath(catalogUrl),
      catalogSha256,
      referenceRoot: fileURLToPath(referenceRoot),
      rules: [
        'Policies apply per node, never to an entire subtree. Recurse through custom content and native slots.',
        'Use mapped native components; read the referenced README and Kotlin examples before implementation. Multiple nativeComponents are candidates within the family, not a requirement to call all of them.',
        'Preserve each resource use at its owning node, attribute/slot and itemIndex. A delivered file or import alone is not implementation evidence.',
        'Attributes are source facts, not inferred navigation or backend behavior. Read scripts and functional notes; inspect dynamic states when needed.',
        'Before leaving a region, trace native calls, resource wiring and state/actions in the actual implementation. Explain unresolved mappings or substitutions.',
      ],
    },
    classify,
    resourceReference: () =>
      reference('resources', ['common/resource-loading.md', 'common/ResourceExamples.kt']),
    references,
  };
}

export function resourceUses(el, uses) {
  const icons = (el.attrs.icons ?? '')
    .split(',')
    .map((value, itemIndex) => ({ reference: value.trim(), itemIndex }))
    .filter((entry) => entry.reference);
  let iconIndex = 0;
  return uses.map((use) => {
    const source =
      use.kind === 'icons'
        ? icons[iconIndex++]
        : {
            reference:
              el.attrs[use.kind] ??
              (use.kind === 'name'
                ? (el.attrs.name ?? el.attrs.src)
                : use.kind === 'svg-reference'
                  ? (el.attrs.href ?? el.attrs['xlink:href'])
                  : undefined),
          };
    return { ...use, ...source };
  });
}
