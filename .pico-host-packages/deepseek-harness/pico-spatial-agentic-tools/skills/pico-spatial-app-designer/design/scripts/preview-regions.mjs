/*
 * Copyright 2026 PICO Immersive Pte. Ltd.
 * SPDX-License-Identifier: Apache-2.0
 */

/* global globalThis */
import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash, randomUUID } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';
import { checkPreviewComponents, parsePreview } from './design-handoff.mjs';

import '../design-reference/runtime/components.js';
// Ship the standalone es-module-lexer 2.3.2 with the installed Skill.
import { parse as parseModule } from './vendor/es-module-lexer/lexer.mjs';
import { scriptEntries } from './preview-script-entries.mjs';
import { previewReadingContext } from './preview-reading-context.mjs';
import { readPreviewStyles } from './preview-styles.mjs';
import { runRegionQuery } from './preview-region-query.mjs';

import { loadPreviewImplementation } from '../../../spatial-design-to-app/scripts/preview-implementation.mjs';

const hash = (value) => createHash('sha256').update(value).digest('hex');
const version = 'preview-regions/v2';

const regionTags = new Set(
  'main nav aside article section dialog sui-planar-window sui-volume sui-subwindow sui-sheet sui-head-image-sheet sui-alert-dialog sui-basic-alert-dialog sui-attachment-panel sui-side-navigation'.split(
    ' ',
  ),
);
const nonLocal = /^(?:[a-z][\w+.-]*:|\/\/|#)/i;

const has = (object, key) => Object.hasOwn(object, key);
const readAlertSurface = globalThis[Symbol.for('pico.preview.alertSurface')];

function alertSurface(element) {
  try {
    return readAlertSurface((name) => element.attrs[name]);
  } catch (error) {
    throw new Error(`${element.name} ${element.attrs.id ?? nodeKey(element)}: ${error.message}`);
  }
}

function projectPath(input) {
  if (typeof input !== 'string' || !input.trim() || path.win32.isAbsolute(input))
    throw new Error('Expected a path inside the project, relative to its root.');
  const relative = path.posix.normalize(input.replaceAll('\\', '/'));
  if (
    relative === '.' ||
    relative === '..' ||
    relative.startsWith('../') ||
    relative.startsWith('/')
  )
    throw new Error(`Expected a path inside the project: ${input}`);
  return relative;
}

function inside(root, file) {
  const relative = path.relative(root, file);
  return relative !== '..' && !relative.startsWith(`..${path.sep}`) && !path.isAbsolute(relative);
}

async function readLocal(root, candidate) {
  try {
    const actual = await fs.realpath(path.resolve(root, candidate));
    if (!inside(root, actual)) throw new Error('resource escapes the project');
    const stat = await fs.stat(actual);
    if (!stat.isFile()) throw new Error('expected a file');
    return await fs.readFile(actual);
  } catch (error) {
    throw new Error(`${candidate}: ${error.message}`, { cause: error });
  }
}

function nodeKey(el) {
  return `n${el.index}`;
}

// A quoted URL can start an image-set option; strings inside type() or other
// nested functions describe the option and must not be resolved as files.
function imageSetReferences(css) {
  if (!/image-set\(/i.test(css)) return [];
  const references = [];
  const functions = [];
  let atOptionStart = false;
  const tokens = /"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'|[\w-]+\(|[\w-]+|[^\s]/g;
  for (const [token] of css.matchAll(tokens)) {
    if (token.endsWith('(')) {
      atOptionStart = /^(?:-webkit-)?image-set\($/i.test(token);
      functions.push(atOptionStart);
    } else if (token === ')') {
      functions.pop();
      atOptionStart = false;
    } else if (token === ',') {
      atOptionStart = functions.at(-1);
    } else {
      if (atOptionStart && (token.startsWith('"') || token.startsWith("'"))) {
        const url = token
          .slice(1, -1)
          .replace(
            /\\(?:\r\n|[\n\r\f])|\\([0-9a-f]{1,6})[ \t\r\n\f]?|\\(.)/gi,
            (_, hex, literal) => {
              if (!hex) return literal ?? '';
              const code = Number.parseInt(hex, 16);
              return code && code <= 0x10ffff && !(code >= 0xd800 && code <= 0xdfff)
                ? String.fromCodePoint(code)
                : '\uFFFD';
            },
          );
        references.push(url);
      }
      atOptionStart = false;
    }
  }
  return references;
}

function cssReferences(css) {
  const source = css.replace(/\/\*[\s\S]*?\*\//g, '');
  return [
    ...source.matchAll(
      /url\(\s*(?:"([^"]+)"|'([^']+)'|([^)]*?))\s*\)|@import\s+(?:"([^"]+)"|'([^']+)')/gi,
    ),
  ]
    .map((match) => match.slice(1).find((value) => value !== undefined))
    .concat(imageSetReferences(source));
}

function localReference(owner, value) {
  const decoded = decodeURIComponent(value.split(/[?#]/, 1)[0]);
  if (decoded.startsWith('/')) throw new Error(owner + ': use a project-relative URL for ' + value);
  return projectPath(path.posix.join(path.posix.dirname(owner), decoded));
}

function htmlParts(html, preview) {
  const blocks = [];
  const sheets = [];
  const markup = html
    .replace(/<!--[\s\S]*?-->/g, (comment) => comment.replace(/[^\r\n]/g, ' '))
    .replace(
      /<(style|script)\b((?:"[^"]*"|'[^']*'|[^'">])*)>([\s\S]*?)<\/\1\s*>|<link\b((?:"[^"]*"|'[^']*'|[^'">])*)>/gi,
      (markup, tag, attrs, text, linkAttrs, offset) => {
        // Use the same attribute parser as the layout index, with a non-raw-text tag.
        const parsed = parsePreview(`<div${attrs ?? linkAttrs}></div>`)[0]?.attrs ?? {};
        const conditions = parsed.media ? ['@media ' + parsed.media] : [];
        if (linkAttrs !== undefined) {
          const href = parsed.href?.trim();
          if (href && parsed.rel?.toLowerCase().split(/\s+/).includes('stylesheet')) {
            sheets.push({
              path: nonLocal.test(href) ? href : localReference(preview, href),
              line: 1,
              conditions,
            });
          }
          return markup;
        }
        const name = tag.toLowerCase();
        const start = offset + tag.length + attrs.length + 2;
        text = html.slice(start, start + text.length);
        blocks.push({
          tag: name,
          attrs: parsed,
          text,
          offset: start,
        });
        if (name === 'style') {
          sheets.push({
            path: preview,
            text,
            line: html.slice(0, start).split('\n').length,
            conditions,
          });
        }
        return '';
      },
    );
  return { blocks, elements: parsePreview(markup), sheets };
}

function scriptReferences(js, { dynamicOnly = false } = {}) {
  const [imports, , , fetches] = parseModule(js, undefined, 'fetch');
  return {
    modules: imports
      .filter((entry) => !dynamicOnly || entry.d >= 0)
      .map((entry) => entry.n)
      .filter((name) => name?.startsWith('./') || name?.startsWith('../')),
    json: fetches.filter((url) => /\.json$/i.test(url.split(/[?#]/, 1)[0])),
  };
}

function srcsetReferences(value) {
  const urls = [];
  while (value) {
    value = value.replace(/^[\s,]+/, '');
    const candidate = /^\S+/.exec(value)?.[0];
    if (!candidate) break;
    urls.push(candidate.replace(/,+$/, ''));
    value = value.slice(candidate.length);
    // Commas inside the URL (including data URLs) belong to that URL.
    if (!candidate.endsWith(',')) value = value.replace(/^[^,]*(?:,|$)/, '');
  }
  return urls;
}

function jsonBlock(blocks, id) {
  const matches = blocks.filter((block) => block.tag === 'script' && block.attrs.id === id);
  if (!matches.length) return {};
  if (matches.length !== 1 || matches[0].attrs.type !== 'application/json')
    throw new Error(`Expected one application/json block for ${id}`);
  const value = JSON.parse(matches[0].text);
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw new Error(`${id} must be a JSON object`);
  return value;
}

function iconUses(el) {
  if (!el.name.startsWith('sui-')) return [];
  const { attrs } = el;
  return [
    ...['icon', 'leading-icon', 'trailing-icon'].map((key) => [key, attrs[key]]),
    ...(attrs.icons ?? '').split(',').map((name) => ['icons', name.trim()]),
    ...(el.name === 'sui-icon' ? [['name', attrs.name ?? attrs.src]] : []),
  ].filter(([, value]) => value);
}

async function collectIcons(root, directory) {
  const found = new Map();
  async function walk(relative) {
    let entries;
    try {
      entries = await fs.readdir(path.join(root, relative), { withFileTypes: true });
    } catch (error) {
      if (error.code === 'ENOENT') return;
      throw error;
    }
    for (const entry of entries.sort((a, b) => a.name.localeCompare(b.name, 'en'))) {
      const candidate = path.posix.join(relative, entry.name);
      if (entry.isDirectory()) await walk(candidate);
      else if (entry.isFile() && /\.(?:svg|png|webp)$/i.test(entry.name)) {
        const name = path.parse(entry.name).name;
        const matches = found.get(name) ?? [];
        matches.push(candidate);
        found.set(name, matches);
      }
    }
  }
  const realDirectory = await fs.realpath(path.join(root, directory)).catch((error) => {
    if (error.code !== 'ENOENT') throw error;
  });
  if (realDirectory) {
    if (!inside(root, realDirectory)) throw new Error(`${directory}: assets escape the project`);
    await walk(directory);
  }
  return found;
}

function directory(elements) {
  const children = new Map();
  for (const el of elements) {
    if (!children.has(el.parent)) children.set(el.parent, []);
    children.get(el.parent).push(el);
  }
  const names = new Set();
  const ids = new Set();
  const selected = new Map();
  for (const el of elements) {
    const { attrs } = el;
    if (attrs.id) {
      if (ids.has(attrs.id)) throw new Error(`Duplicate Preview id: ${attrs.id}`);
      ids.add(attrs.id);
    }
    const authored = attrs['data-region'] || attrs['data-page'];
    if (authored) {
      if (names.has(authored)) throw new Error(`Duplicate Preview region name: ${authored}`);
      names.add(authored);
    }
    const kids = children.get(el) ?? [];
    const heading = kids.find((child) => /^h[1-6]$/.test(child.name))?.text.trim();
    const pageContainer = kids.filter((child) => child.attrs['data-page']).length >= 2;
    const repeated =
      kids.length >= 3 &&
      kids[0].attrs.class &&
      kids.every(
        (child) => child.name === kids[0].name && child.attrs.class === kids[0].attrs.class,
      );
    const table =
      el.name === 'table' && kids.some((child) => ['thead', 'tbody', 'tr'].includes(child.name));
    const group =
      table ||
      ['header', 'footer', 'form', 'fieldset', 'figure', 'sui-title-bar'].includes(el.name) ||
      (el.name === 'div' && (heading || repeated || pageContainer)) ||
      ['navigation', 'dialog'].includes(attrs.role);
    if (!authored && !regionTags.has(el.name) && !group) continue;
    selected.set(
      el,
      authored ||
        attrs['aria-label'] ||
        attrs['semantic-label'] ||
        attrs.id ||
        heading ||
        attrs.class ||
        el.name,
    );
  }

  // A region covers its entire subtree. Only inspect content outside those subtrees.
  function hasUnlistedContent(el) {
    if (selected.has(el) || ['head', 'meta', 'link', 'base'].includes(el.name)) return false;
    if (el.text.trim()) return true;
    const kids = children.get(el) ?? [];
    if (['html', 'body', 'div', 'span', 'sui-preview-stage'].includes(el.name)) {
      const ownContent = Object.keys(el.attrs).some(
        (name) =>
          name === 'role' ||
          name === 'tabindex' ||
          name === 'contenteditable' ||
          name.startsWith('on'),
      );
      if (!ownContent && (kids.length || !Object.keys(el.attrs).length))
        return kids.some(hasUnlistedContent);
    }
    return true;
  }
  const body = elements.find((el) => el.name === 'body');
  const roots = body
    ? [body]
    : (children.get(undefined) ?? []).filter(
        (el) => !['head', 'meta', 'link', 'base'].includes(el.name),
      );
  const noRegions = !selected.size;
  for (const root of roots) {
    if (noRegions || hasUnlistedContent(root)) selected.set(root, root.attrs.id || root.name);
  }
  if (!selected.size) throw new Error('No Preview content found.');

  const regions = [];
  const byElement = new Map();
  for (const el of elements) {
    if (!selected.has(el)) continue;
    const { attrs } = el;
    let parent = el.parent;
    while (parent && !byElement.has(parent)) parent = parent.parent;
    const region = {
      key: nodeKey(el),
      name: selected.get(el),
      tag: el.name,
      parent: byElement.get(parent)?.key ?? null,
      hidden: has(attrs, 'hidden') || attrs['aria-hidden'] === 'true',
      ...(attrs.for ? { owner: attrs.for } : {}),
    };
    regions.push(region);
    byElement.set(el, region);
  }
  return regions;
}

async function scan(root, preview, handoff, signal) {
  if (!/\.html?$/i.test(preview)) throw new Error('Preview must be an HTML file');
  if (!/\.(?:md|markdown)$/i.test(handoff))
    throw new Error('Functional handoff must be a Markdown file');
  const files = new Map();
  const uses = [];
  const queue = [preview, handoff];
  const previewBytes = await readLocal(root, preview);
  const markup = previewBytes.toString('utf8');
  const { blocks, elements, sheets } = htmlParts(markup, preview);
  if (elements.some(({ name, attrs }) => name === 'base' && has(attrs, 'href'))) {
    throw new Error(
      `${preview}: unsupported <base href>. Rewrite affected URLs relative to the Preview HTML file, then remove the base href and scan again.`,
    );
  }
  const declared = jsonBlock(blocks, 'preview-resources');
  const aliases = declared.icons ?? {};
  const declaredFiles = declared.files ?? [];
  const localResource = (value) =>
    typeof value === 'string' && value.trim() && !nonLocal.test(value.trim());
  if (
    !aliases ||
    typeof aliases !== 'object' ||
    Array.isArray(aliases) ||
    !Object.values(aliases).every(localResource) ||
    !Array.isArray(declaredFiles) ||
    !declaredFiles.every(localResource)
  )
    throw new Error('preview-resources requires local icons paths and a local files array');
  const sceneNotes = jsonBlock(blocks, 'scene-design-notes');
  for (const id of Object.keys(sceneNotes)) {
    if (!elements.some((el) => el.attrs.id === id))
      throw new Error(`Scene design notes refer to an unknown element: ${id}`);
  }
  const componentIssues = checkPreviewComponents(markup);
  if (componentIssues.length)
    throw new Error(componentIssues.map((issue) => `${issue.path}: ${issue.message}`).join('\n'));
  for (const el of elements) {
    if (
      el.name === 'sui-volume' &&
      !['width', 'height', 'depth'].every(
        (axis) => Number.isFinite(Number(el.attrs[axis])) && Number(el.attrs[axis]) > 0,
      )
    )
      throw new Error(
        `Volume ${el.attrs.id ?? nodeKey(el)} needs positive width, height and depth.`,
      );
    if (
      el.name === 'sui-attachment-panel' &&
      !['transparent', 'material'].includes(el.attrs.background)
    )
      throw new Error(
        `AttachmentPanel ${el.attrs.id ?? nodeKey(el)} needs transparent or material background.`,
      );
  }
  const icons = await collectIcons(root, path.posix.join(path.posix.dirname(preview), 'assets'));
  const reference = (owner, raw, kind, node = null) => {
    if (!raw?.trim()) return;
    const value = raw.trim();
    if (value.startsWith('#')) return;
    if (nonLocal.test(value)) {
      uses.push({
        owner,
        kind,
        node,
        external: value.startsWith('data:') ? 'inline data URL' : value,
      });
      return;
    }
    const target = localReference(owner, value);
    queue.push(target);
    uses.push({ owner, kind, node, path: target });
  };
  for (const file of [...declaredFiles, ...Object.values(aliases)])
    reference(preview, file, 'declared-resource');
  for (const el of elements) {
    const node = nodeKey(el);
    const attrs = el.attrs;
    if (el.name === 'iframe' && localResource(attrs.src)) {
      throw new Error(
        `${preview}: unsupported local iframe src "${attrs.src}". Put the embedded content in the main Preview HTML and scan again.`,
      );
    }
    if (el.name !== 'sui-icon') reference(preview, attrs.src, 'src', node);
    if (
      el.name === 'sui-alert-dialog' ||
      el.name === 'sui-date-picker-dialog' ||
      el.name === 'sui-spatial-popup' ||
      el.name === 'sui-icon-button' ||
      (el.parent?.name === 'sui-augment' && attrs.slot === 'content')
    ) {
      const { image } = alertSurface(el);
      if (image) reference(preview, image.src, 'surface-image', node);
    }
    for (const url of srcsetReferences(attrs.srcset ?? '')) reference(preview, url, 'srcset', node);
    if (el.name === 'object') {
      if (localResource(attrs.data)) {
        const target = localReference(preview, attrs.data.trim());
        const mediaType = (attrs.type ?? '').split(';', 1)[0].trim().toLowerCase();
        if (
          /\.x?html?$/i.test(target) ||
          mediaType === 'text/html' ||
          mediaType === 'application/xhtml+xml'
        ) {
          throw new Error(
            `${preview}: unsupported local HTML object data "${attrs.data}". Put the embedded content in the main Preview HTML and scan again.`,
          );
        }
      }
      reference(preview, attrs.data, 'data', node);
    }
    if (el.name === 'image' || el.name === 'use')
      reference(preview, attrs.href ?? attrs['xlink:href'], 'svg-reference', node);
    if (el.name === 'link' && /\b(stylesheet|icon)\b/i.test(attrs.rel ?? ''))
      reference(preview, attrs.href, 'link', node);
    reference(preview, attrs.poster, 'poster', node);
    for (const url of cssReferences(attrs.style ?? '')) reference(preview, url, 'inline-css', node);
    for (const [attribute, value] of iconUses(el)) {
      if (has(aliases, value)) {
        reference(preview, aliases[value], attribute, node);
      } else if (value.includes('/') || /\.(?:svg|png|webp)$/i.test(value)) {
        if (nonLocal.test(value))
          throw new Error(`${node} ${attribute}: deliver ${value} as a local artwork file`);
        reference(preview, value, attribute, node);
      } else {
        const candidates = icons.get(value) ?? [];
        if (candidates.length !== 1)
          throw new Error(
            `${node} ${attribute}: icon ${value} needs one exact delivered file under assets/ next to Preview; found ${candidates.length}`,
          );
        queue.push(candidates[0]);
        uses.push({ owner: preview, kind: attribute, node, path: candidates[0], catalog: value });
      }
    }
  }
  for (const { tag, attrs, text } of blocks) {
    if (tag === 'style')
      for (const url of cssReferences(text)) reference(preview, url, 'inline-css');
    if (tag === 'script') {
      reference(preview, attrs.src, 'script');
      const type = (attrs.type ?? '').trim().toLowerCase();
      const classic =
        !type ||
        /^(?:text|application)\/(?:x-)?(?:java|ecma)script$/.test(type) ||
        /^text\/(?:javascript1\.[0-5]|jscript|livescript)$/.test(type);
      if (!has(attrs, 'src') && (type === 'module' || classic)) {
        const { modules, json } = scriptReferences(text, { dynamicOnly: classic });
        for (const url of json) reference(preview, url, 'json-fetch');
        for (const url of modules) reference(preview, url, 'module');
      }
    }
  }
  for (const candidate of queue) {
    signal?.throwIfAborted();
    if (files.has(candidate)) continue;
    const bytes = candidate === preview ? previewBytes : await readLocal(root, candidate);
    files.set(candidate, bytes);
    if (/\.css$/i.test(candidate))
      for (const url of cssReferences(bytes.toString('utf8'))) reference(candidate, url, 'css');
    if (/\.[cm]?js$/i.test(candidate)) {
      const script = bytes.toString('utf8');
      const { modules, json } = scriptReferences(script);
      for (const url of modules) reference(candidate, url, 'module');
      for (const url of json) reference(preview, url, 'json-fetch');
    }
  }
  if (!files.get(handoff).toString('utf8').trim()) throw new Error('Functional handoff is empty');
  const index = {
    schemaVersion: version,
    preview,
    handoff,
    regions: directory(elements),
    files: [...files].map(([candidate, bytes]) => ({ path: candidate, sha256: hash(bytes) })),
    uses,
  };
  const current = { index, elements, files, sceneNotes, sheets, blocks };
  const scripts = scriptEntries(current);
  const reading = previewReadingContext(current, elements);
  const styles = readPreviewStyles(
    {
      sheets,
      files,
      allElements: elements,
      variableUsage: reading.variableUsage,
      resolve: (owner, url) => (nonLocal.test(url) ? null : localReference(owner, url)),
    },
    elements,
  );
  index.materials = {
    ids: Object.fromEntries(
      elements.filter((el) => el.attrs.id).map((el) => [el.attrs.id, nodeKey(el)]),
    ),
    scripts: Object.fromEntries(scripts.entries),
    scriptTargets: Object.fromEntries(scripts.targets),
    styles: styles.records,
    nodeStyles: Object.fromEntries(
      elements
        .filter((el) => Object.keys(styles.byNode.get(el)).length)
        .map((el) => [nodeKey(el), styles.byNode.get(el)]),
    ),
    readingGaps: reading.records,
  };
  return current;
}

export async function createPreviewIndex({ projectRoot, preview, handoff, signal }) {
  const root = await fs.realpath(projectRoot);
  const result = await scan(root, projectPath(preview), projectPath(handoff), signal);
  return result.index;
}

export async function verifyPreviewIndex({ projectRoot, preview, index, signal }) {
  if (index?.schemaVersion !== version)
    throw new Error(
      `Expected ${version}. Rescan the reviewed Preview to generate the current index.`,
    );
  if (projectPath(index.preview) !== projectPath(preview))
    throw new Error('Index points to a different Preview');
  const root = await fs.realpath(projectRoot);
  const current = await scan(root, projectPath(preview), projectPath(index.handoff), signal);
  if (JSON.stringify(current.index) !== JSON.stringify(index))
    throw new Error(
      'Preview region index is stale or modified. Rescan Preview and its dependencies.',
    );
  return current;
}

async function main() {
  const { positionals, values } = parseArgs({
    allowPositionals: true,
    options: Object.fromEntries(
      ['project', 'preview', 'handoff', 'out', 'index', 'session'].map((name) => [
        name,
        { type: 'string' },
      ]),
    ),
  });
  const root = await fs.realpath(values.project ?? process.cwd());
  if (positionals.length === 1 && positionals[0] === 'scan') {
    const preview = projectPath(values.preview);
    const handoff = projectPath(values.handoff);
    const out = projectPath(values.out);
    if (!/\.json$/i.test(out)) throw new Error('Index output must be a JSON file');
    const { index, files } = await scan(root, preview, handoff);
    if (files.has(out)) throw new Error('Index output would overwrite a Preview dependency');
    const parent = await fs.realpath(path.dirname(path.join(root, out)));
    if (!inside(root, parent)) throw new Error('Index output must remain inside the project');
    const destination = path.join(parent, path.basename(out));
    for (const candidate of files.keys()) {
      if ((await fs.realpath(path.join(root, candidate))) === destination)
        throw new Error('Index output would overwrite a Preview dependency');
    }
    // Publish a complete index even if a reader or Workflow gate starts during a rescan.
    const temporary = path.join(parent, `.${path.basename(out)}.${randomUUID()}.tmp`);
    try {
      await fs.writeFile(temporary, JSON.stringify(index, null, 2) + '\n', { flag: 'wx' });
      await fs.rename(temporary, destination);
    } finally {
      await fs.unlink(temporary).catch((error) => {
        if (error.code !== 'ENOENT') throw error;
      });
    }
    console.log(
      JSON.stringify({ index: out, regions: index.regions.length, files: index.files.length }),
    );
    return;
  }
  const [command, target] = positionals;
  if (
    !['tree', 'expand', 'size', 'read', 'read-full', 'reread', 'js', 'source'].includes(command) ||
    positionals.length !== (command === 'tree' ? 1 : 2)
  ) {
    throw new Error(
      'Use scan, tree, expand KEY, size KEY, read KEY, read-full KEY, reread KEY, js KEY or source HANDLE.',
    );
  }
  const indexPath = projectPath(values.index);
  const bytes = await readLocal(root, indexPath);
  const index = JSON.parse(bytes.toString('utf8'));
  const current = await verifyPreviewIndex({ projectRoot: root, preview: index.preview, index });
  const implementation = await loadPreviewImplementation();
  await runRegionQuery({
    current,
    implementation,
    command,
    target,
    session: values.session,
    root,
    indexPath,
    revision: hash(
      Buffer.concat([bytes, Buffer.from(implementation.identity + '/sized-reader-v1')]),
    ),
    resolve: (owner, url) => (nonLocal.test(url) ? null : localReference(owner, url)),
    alertSurface,
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  main().catch((error) => {
    console.error(error.message);
    process.exitCode = 1;
  });
}
