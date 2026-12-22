/*
 * Copyright 2026 PICO Immersive Pte. Ltd.
 * SPDX-License-Identifier: Apache-2.0
 */

/* global globalThis -- browser callbacks or the shared Preview contract. */

// Shared markup and resource checks for Preview authoring.
import fs from 'node:fs/promises';
import path from 'node:path';
import './preview-components.js';

export const { segmentProps, validate: validateComponentProps } = globalThis.PicoPreviewComponents;

/** Preview parameter and shell placement errors are actionable during design and admission. */
export function checkPreviewComponents(preview) {
  return parsePreview(preview).flatMap((el) => {
    const issues = validateComponentProps(el.name, el.attrs).map((failure) =>
      issue(
        'preview-component-prop',
        `#${el.attrs.id || el.name}.${failure.property}`,
        failure.message,
      ),
    );
    if (el.name === 'sui-tab-bar') {
      for (let parent = el.parent; parent; parent = parent.parent) {
        if (parent.name !== 'sui-planar-window') continue;
        issues.push(
          issue(
            'preview-tab-bar-placement',
            `#${el.attrs.id || el.name}`,
            `TabBar must be outside sui-planar-window #${parent.attrs.id || parent.name}, in an attachment wrapper above the window. The for attribute identifies the owner but does not position the Web component.`,
          ),
        );
        break;
      }
    }
    return issues;
  });
}

const object = (value) => value !== null && typeof value === 'object' && !Array.isArray(value);
const text = (value) => typeof value === 'string' && value.trim().length > 0;
const localPath = (value) => value.replaceAll('\\', '/');
const issue = (code, location, message) => ({ level: 'error', code, path: location, message });

// Tokenize authored markup only. No scripts, CSS evaluation or component shadow internals.
// Browser audit is responsible for browser-repaired HTML and CSS-defined grouping.
export function decodePreviewText(value) {
  const named = { amp: '&', quot: '"', apos: "'", lt: '<', gt: '>', nbsp: '\u00a0' };
  return value.replace(/&(#(?:x[\da-f]+|\d+)|amp|quot|apos|lt|gt|nbsp);/giu, (_, entity) => {
    if (!entity.startsWith('#')) return named[entity.toLowerCase()];
    const hex = entity[1].toLowerCase() === 'x';
    const point = Number.parseInt(entity.slice(hex ? 2 : 1), hex ? 16 : 10);
    return point > 0 && point <= 0x10ffff && !(point >= 0xd800 && point <= 0xdfff)
      ? String.fromCodePoint(point)
      : '\ufffd';
  });
}

export function parsePreview(preview) {
  const markup = preview
    .replace(/<!--[\s\S]*?-->/gu, '')
    .replace(/<(script|style|title)\b[^>]*>[\s\S]*?<\/\1\s*>/giu, '')
    .replace(
      /(<textarea\b[^>]*>)([\s\S]*?)(<\/textarea\s*>)/giu,
      (_, open, value, close) => open + value.replaceAll('<', '&lt;') + close,
    );
  const elements = [],
    stack = [];
  const voids = new Set(
    'area base br col embed hr img input link meta param source track wbr'.split(' '),
  );
  let previousEnd = 0;
  for (const tag of markup.matchAll(/<(\/?)([a-z][\w-]*)\b((?:"[^"]*"|'[^']*'|[^'">])*)>/giu)) {
    if (stack.length && previousEnd < tag.index) {
      const text = markup.slice(previousEnd, tag.index);
      stack.at(-1).text += text;
      stack.at(-1).content.push(text);
    }
    previousEnd = tag.index + tag[0].length;
    const name = tag[2].toLowerCase();
    if (tag[1]) {
      const index = stack.findLastIndex((el) => el.name === name);
      if (index >= 0) stack.length = index;
      continue;
    }
    // Honor common optional end tags in authored HTML. The DOM audit remains
    // authoritative for complex browser repair such as table foster parenting.
    const closeOpen = (names, boundaries = []) => {
      for (let i = stack.length - 1; i >= 0; i--) {
        if (boundaries.includes(stack[i].name)) return;
        if (names.includes(stack[i].name)) {
          stack.length = i;
          return;
        }
      }
    };
    if (
      /^(?:address|article|aside|blockquote|div|dl|fieldset|footer|form|h[1-6]|header|hr|main|nav|ol|p|pre|section|table|ul)$/.test(
        name,
      )
    )
      closeOpen(['p']);
    if (name === 'li') closeOpen(['li'], ['ul', 'ol']);
    if (['dt', 'dd'].includes(name)) closeOpen(['dt', 'dd'], ['dl']);
    if (name === 'tr') closeOpen(['tr'], ['table']);
    if (['td', 'th'].includes(name)) closeOpen(['td', 'th'], ['tr', 'table']);
    if (name === 'option') closeOpen(['option'], ['select', 'datalist']);
    const attrs = {};
    for (const attr of tag[3].matchAll(
      /([^\s=/>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/gu,
    )) {
      const key = attr[1].toLowerCase();
      // HTML retains the first duplicate attribute; browser audit checks rendered facts.
      if (!own(attrs, key)) attrs[key] = decodePreviewText(attr[2] ?? attr[3] ?? attr[4] ?? '');
    }
    const el = { name, attrs, parent: stack.at(-1), index: elements.length, text: '', content: [] };
    el.parent?.content.push(el.index);
    elements.push(el);
    if (!voids.has(name) && !/\/\s*$/.test(tag[3])) stack.push(el);
  }
  return elements;
}

const own = (object, key) => Object.hasOwn(object, key);

export async function checkPreviewAssetFiles({ assets, projectRoot }) {
  const issues = [];
  if (!Array.isArray(assets)) {
    return [issue('asset-file', '$.assets', 'Expected assets[].')];
  }
  let realRoot;
  try {
    realRoot = await fs.realpath(projectRoot);
  } catch (error) {
    return [issue('asset-root', projectRoot, String(error))];
  }
  for (const [index, asset] of assets.entries()) {
    const location = `$.assets[${index}].src`;
    if (!object(asset) || !text(asset.src) || asset.src.includes('://')) {
      issues.push(issue('asset-file', location, 'Expected a delivered local file path.'));
      continue;
    }
    const label = `${asset.id ?? index} (${asset.src})`;
    try {
      const resolved = await fs.realpath(path.resolve(realRoot, localPath(asset.src)));
      const relative = path.relative(realRoot, resolved);
      if (relative === '..' || relative.startsWith(`..${path.sep}`) || path.isAbsolute(relative)) {
        issues.push(
          issue(
            'asset-outside-target',
            location,
            `Evidence escapes target: asset ${label} resolves to ${resolved}. Copy the original resource into the project and update its Preview reference.`,
          ),
        );
      } else if (!(await fs.stat(resolved)).isFile()) {
        issues.push(issue('asset-file', location, `Asset ${label} is not a file: ${resolved}.`));
      }
    } catch (error) {
      issues.push(issue('asset-file', location, `Asset ${label} is unavailable: ${String(error)}`));
    }
  }
  return issues;
}
