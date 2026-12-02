/*
 * Copyright 2026 PICO Immersive Pte. Ltd.
 * SPDX-License-Identifier: Apache-2.0
 */

import fs from 'node:fs/promises';
import path from 'node:path';
import { createHash, randomUUID } from 'node:crypto';
import { resourceUses } from '../../../spatial-design-to-app/scripts/preview-implementation.mjs';

const json = JSON.stringify;
const chars = (text) => [...text].length;
const key = (el) => 'n' + el.index;
const hash = (text) => createHash('sha256').update(text).digest('hex');
const size = (value) => chars(json(value)) + 1;
const groupTags = new Set([
  'header',
  'footer',
  'form',
  'fieldset',
  'figure',
  'table',
  'sui-title-bar',
  'sui-side-navigation',
  'sui-subwindow',
  'sui-sheet',
  'sui-alert-dialog',
]);
const layoutTags =
  /^(?:html|body|div|main|section|article|aside|nav|header|footer|sui-planar-window|sui-preview-stage|sui-subwindow)$/;
const textFile = /\.(?:html?|css|[cm]?js|json|svg|md|markdown)$/i;

function append(map, k, item) {
  if (!map.has(k)) map.set(k, []);
  map.get(k).push(item);
}

const voidTag = /^(area|base|br|col|embed|hr|img|input|link|meta|param|source|track|wbr)$/;
function opening(el) {
  const attrs = Object.entries(el.attrs).map(([name, value]) =>
    value === ''
      ? name
      : name +
        '="' +
        value.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('«', '&#171;') +
        '"',
  );
  return '<' + [el.name, ...attrs].join(' ') + '>';
}

// Factor repeated sibling markup only when the template and every invocation are smaller.
function packedHtml(owner, elements, seen) {
  const templates = {};
  function serialize(el) {
    if (seen.has(key(el))) return '<already-read key="' + key(el) + '"/>';
    const parts = el.content.map((x) =>
      typeof x === 'number' ? serialize(elements[x]) : x.replaceAll('«', '&#171;'),
    );
    const groups = new Map();
    el.content.forEach((x, i) => {
      if (typeof x !== 'number' || parts[i].includes('«')) return;
      const tokens = parts[i].split(/(?<==)"([^"]*)"|(?<=>)([^<>]+)(?=<)/gu);
      const shape = [],
        values = [];
      for (let j = 0; j < tokens.length; j += 3) {
        shape.push(tokens[j]);
        if (j + 1 < tokens.length) {
          const attr = tokens[j + 1] !== undefined;
          shape.push(attr ? '"' : '');
          values.push(attr ? tokens[j + 1] : tokens[j + 2]);
        }
      }
      append(groups, json(shape), { i, values });
    });
    for (const [signature, rows] of groups) {
      if (rows.length < 2) continue;
      const shape = JSON.parse(signature),
        fields = [],
        id = 'T' + Object.keys(templates).length;
      let template = shape[0];
      rows[0].values.forEach((v, j) => {
        const variable = rows.some((r) => r.values[j] !== v);
        const value = variable ? '«' + fields.length + '»' : v;
        if (variable) fields.push(j);
        template += shape[2 * j + 1] + value + shape[2 * j + 1] + shape[2 * j + 2];
      });
      const calls = rows.map((r) => '«' + id + json(fields.map((j) => r.values[j])) + '»');
      if (size({ [id]: template }) + size(calls) >= size(rows.map((r) => parts[r.i]))) continue;
      templates[id] = template;
      rows.forEach((r, j) => {
        parts[r.i] = calls[j];
      });
    }
    return opening(el) + parts.join('') + (voidTag.test(el.name) ? '' : '</' + el.name + '>');
  }
  const html = serialize(owner);
  return { ...(Object.keys(templates).length ? { templates } : {}), html };
}
function compactRule(rule) {
  let text =
    rule.selector +
    '{' +
    rule.declarations
      .map((d) => d.property + ':' + d.value + (d.important ? '!important' : ''))
      .join(';') +
    '}';
  for (const condition of [...rule.conditions].reverse()) text = condition + '{' + text + '}';
  return text;
}

function catalog({ current, implementation, resolve, alertSurface }) {
  const { elements, index, files, sceneNotes } = current;
  const children = new Map(),
    byId = new Map(),
    byKey = new Map(),
    uses = new Map();
  for (const el of elements) {
    append(children, el.parent, el);
    byKey.set(key(el), el);
  }
  for (const [id, k] of Object.entries(index.materials.ids)) byId.set(id, byKey.get(k));
  for (const use of index.uses) if (use.node) append(uses, use.node, use);
  const boundaries = new Map(index.regions.map((region) => [byKey.get(region.key), region]));
  const listed = new Map();
  const rootFor = (el) => {
    for (let p = el; p; p = p.parent) if (boundaries.has(p)) return p;
  };
  for (const el of boundaries.keys()) append(listed, rootFor(el.parent), el);
  const materials = index.materials;
  const rules = new Map(
    materials.styles.filter((r) => r.role === 'style-rule').map((r) => [r.value.id, r.value]),
  );
  const hints = [
    ...materials.styles.filter((r) => r.role === 'style-unresolved'),
    ...materials.readingGaps,
  ];
  const scripts = {
    entries: new Map(Object.entries(materials.scripts)),
    targets: new Map(Object.entries(materials.scriptTargets)),
  };
  const gaps = new Map(hints.map((hint, i) => ['hint-' + i, hint]));
  const lookup = (target) => {
    const el = target.startsWith('#')
      ? byId.get(target.slice(1))
      : (byKey.get(target) ?? byKey.get(index.regions.find((r) => r.name === target)?.key));
    if (!el) throw new Error('Unknown Preview region or HTML ID: ' + target);
    return el;
  };
  const sources = [...files.keys()].filter((p) => /\.(?:css|[cm]?js|json)$/i.test(p));
  const inline = new Map();
  for (const [i, block] of current.blocks.entries()) {
    if (!block.text.trim() || !['script', 'style'].includes(block.tag)) continue;
    const handle = 'inline-' + block.tag + '-' + i;
    inline.set(handle, block);
    sources.push(handle);
  }
  function source(handle) {
    if (inline.has(handle)) {
      const block = inline.get(handle);
      return { file: index.preview, start: block.offset, text: block.text };
    }
    const js = scripts.entries.get(handle);
    if (js)
      return {
        file: js.file,
        start: js.start,
        end: js.end,
        code: files.get(js.file).toString('utf8').slice(js.start, js.end),
        dependencies: js.dependencies,
        dataCandidates: js.targets.filter((id) => id.startsWith('#') && byId.has(id.slice(1))),
      };
    if (rules.has(handle)) return rules.get(handle);
    if (gaps.has(handle)) return gaps.get(handle).value;
    if (files.has(handle) && textFile.test(handle))
      return { file: handle, text: files.get(handle).toString('utf8') };
    throw new Error('Unknown indexed source: ' + handle);
  }
  const candidates = new Map();
  function relatedScripts(el) {
    if (candidates.has(el)) return candidates.get(el);
    const ids = new Set();
    const targets = Object.keys(el.attrs).map((name) => '[' + name + ']');
    if (el.attrs.id) targets.unshift('#' + el.attrs.id);
    for (const target of targets) for (const id of scripts.targets.get(target) ?? []) ids.add(id);
    for (const child of children.get(el) ?? []) for (const id of relatedScripts(child)) ids.add(id);
    candidates.set(el, ids);
    return ids;
  }
  function scriptHint(el) {
    const count = relatedScripts(el).size;
    return count
      ? { candidates: count, open: 'js ' + key(el) }
      : { candidates: 0, fallback: 'Check application scripts and the functional handoff.' };
  }
  function packet(owner, seen) {
    const ancestors = [],
      records = [],
      css = {},
      native = {},
      bindings = {},
      supplied = new Set(),
      active = new Set(),
      styleIds = new Set(),
      refs = new Set(),
      links = new Set();
    let content = false;
    function include(el) {
      active.add(key(el));
      const style = materials.nodeStyles[key(el)];
      for (const rule of style?.rules ?? []) styleIds.add(rule.id);
      for (const variable of style?.variables ?? []) if (variable.rule) styleIds.add(variable.rule);
      const policy = implementation.classify(el);
      if (!seen.has('tag:' + el.name)) {
        native[el.name] = el.name.startsWith('sui-') ? policy : (policy.reference ?? policy.policy);
        if (policy.reference) refs.add(policy.reference);
        supplied.add('tag:' + el.name);
      }
      const resources = resourceUses(el, uses.get(key(el)) ?? []);
      if (resources.length) {
        bindings[key(el)] = { element: opening(el), resources };
        refs.add(implementation.resourceReference());
      }
      if (el.name === 'sui-alert-dialog') {
        const surface = alertSurface(el);
        if (surface.image)
          surface.image.src = resolve(index.preview, surface.image.src) ?? surface.image.src;
        emit('surface:' + key(el), 'dialog-surface', { node: key(el), surface });
      }
    }
    for (let p = owner.parent; p; p = p.parent) {
      const id = 'ancestor:' + key(p);
      if (!seen.has(id)) {
        ancestors.unshift(opening(p));
        include(p);
      }
      supplied.add(id);
    }
    function visit(el) {
      if (seen.has(key(el))) return;
      include(el);
      if (
        el.text.trim() ||
        !layoutTags.test(el.name) ||
        el.attrs.role ||
        el.attrs.tabindex !== undefined
      )
        content = true;
      for (const c of children.get(el) ?? []) visit(c);
    }
    visit(owner);
    function emit(id, role, value) {
      if (!seen.has(id) && !supplied.has(id)) records.push({ role, value });
      supplied.add(id);
    }
    for (const [id, rule] of rules)
      if (styleIds.has(id) && !seen.has(id)) {
        css[id] = compactRule(rule);
        supplied.add(id);
      }
    const hintLinks = [];
    for (const [id, row] of gaps) {
      const v = row.value;
      if (v.target && !active.has(v.target)) continue;
      if (v.gap?.targets && !v.gap.targets.some((k) => active.has(k))) continue;
      if (!seen.has(id)) {
        hintLinks.push([id, v.selector ?? v.kind ?? row.role]);
        supplied.add(id);
      }
    }
    const volumeOf = (el) => {
      for (let p = el; p; p = p.parent) if (p.name === 'sui-volume') return p;
    };
    const volume = volumeOf(owner);
    if (volume)
      for (const [id, note] of Object.entries(sceneNotes)) {
        if (volumeOf(byId.get(id)) === volume) emit('scene:' + id, 'scene-note', { id, note });
      }
    for (const k of active) {
      const el = byKey.get(k);
      if (el.name === 'canvas')
        emit('canvas:' + k, 'visual-check', { node: k, reason: 'canvas-content-unread' });
      if (el.attrs.id && Object.hasOwn(sceneNotes, el.attrs.id))
        emit('scene:' + el.attrs.id, 'scene-note', {
          id: el.attrs.id,
          note: sceneNotes[el.attrs.id],
        });
    }
    for (const ref of refs)
      emit('ref:' + ref, 'implementation-reference', implementation.references.get(ref));
    for (const k of active) {
      const el = byKey.get(k);
      for (const [name, value] of Object.entries(el.attrs)) {
        if (name === 'id') continue;
        const id = value.startsWith('#') ? value.slice(1) : value;
        if (byId.has(id) && !active.has(key(byId.get(id)))) links.add('#' + id);
      }
    }
    const body = {
      region: key(owner),
      ...(ancestors.length ? { ancestors } : {}),
      ...packedHtml(owner, elements, seen),
      ...(Object.keys(css).length ? { css } : {}),
      ...(Object.keys(native).length ? { components: native } : {}),
      ...(Object.keys(bindings).length ? { bindings } : {}),
      ...(records.length ? { records } : {}),
      ...(hintLinks.length ? { hints: hintLinks } : {}),
      ...(links.size ? { linkedElements: [...links] } : {}),
      js: scriptHint(owner),
    };
    return { body, content, supplied: [key(owner), ...supplied] };
  }
  function covered(el, seen) {
    for (let p = el; p; p = p.parent) if (seen.has(key(p))) return true;
    return false;
  }
  function render(el, seen) {
    if (covered(el, seen)) return { body: { alreadyRead: key(el) }, supplied: [] };
    const result = packet(el, seen);
    const parent = rootFor(el.parent);
    if (parent && (listed.get(parent) ?? []).every((c) => c === el || covered(c, seen))) {
      const after = new Set([...seen, ...result.supplied]);
      const remaining = render(parent, after);
      result.body.remaining = {
        parent: key(parent),
        kind: remaining.content ? 'content' : 'layout',
        chars: size(remaining.body),
      };
    }
    return result;
  }
  function summary(el, seen) {
    const info = boundaries.get(el);
    return {
      key: key(el),
      name: info?.name || el.attrs.id || el.name,
      tag: el.name,
      ...(info?.hidden || Object.hasOwn(el.attrs, 'hidden') ? { hidden: true } : {}),
      ...(el.attrs.for ? { owner: el.attrs.for } : {}),
      chars: size(render(el, seen).body),
    };
  }
  function choices(el) {
    return listed.get(el) ?? children.get(el) ?? [];
  }
  function read(el, seen) {
    const result = render(el, seen);
    const contentChars = size(result.body);
    if (contentChars <= 10000) return result;
    const unread = choices(el).filter((child) => !covered(child, seen));
    const body = unread.length
      ? { region: key(el), contentChars, children: unread.map((child) => summary(child, seen)) }
      : { region: key(el), contentChars, open: 'read-full ' + key(el) };
    return { body, supplied: [] };
  }
  return {
    source,
    read,
    js(el) {
      const entries = {};
      for (const id of relatedScripts(el)) {
        const entry = scripts.entries.get(id);
        (entries[entry.file] ??= []).push([id, entry.chars]);
      }
      return { region: key(el), ...scriptHint(el), entries };
    },
    lookup,
    render,
    packet,
    tree(seen) {
      function branch(el) {
        const row = summary(el, seen);
        const kids = listed.get(el) ?? [];
        const containsPage = (child) =>
          child.attrs['data-page'] || (listed.get(child) ?? []).some(containsPage);
        if (
          kids.length &&
          !el.attrs['data-page'] &&
          (el.name !== 'section' || kids.some(containsPage)) &&
          el.name !== 'nav' &&
          el.name !== 'aside' &&
          !groupTags.has(el.name)
        )
          row.children = kids.map(branch);
        return row;
      }
      return {
        handoff: index.handoff,
        regions: (listed.get(undefined) ?? []).map(branch),
        sources,
        referenceRoot: implementation.context.referenceRoot,
      };
    },
    expand(el, seen) {
      return choices(el).map((c) => summary(c, seen));
    },
  };
}

export async function runRegionQuery(options) {
  const { command, root, indexPath, revision, session = 'builder', target } = options;
  if (!/^[a-zA-Z0-9_-]{1,80}$/.test(session)) throw new Error('Invalid read session name.');
  const reader = catalog(options);
  const parent = await fs.realpath(path.dirname(path.join(root, indexPath)));
  const relative = path.relative(root, parent);
  if (relative === '..' || relative.startsWith('..' + path.sep) || path.isAbsolute(relative))
    throw new Error('Read history must stay inside the project.');
  const dir = path.join(
    parent,
    '.preview-reads-' + hash(json(['compact-v1', revision, session])).slice(0, 24),
  );
  await fs.mkdir(dir, { recursive: true });
  if ((await fs.realpath(dir)) !== dir) throw new Error('Read history must stay beside the index.');
  // Immutable receipts prevent concurrent readers from overwriting each other's history.
  const seen = new Set();
  for (const name of await fs.readdir(dir)) {
    if (!/^[\da-f-]{36}\.json$/.test(name)) continue;
    const file = path.join(dir, name);
    if ((await fs.realpath(file)) !== file) throw new Error('Unexpected read receipt link.');
    for (const id of JSON.parse(await fs.readFile(file, 'utf8')).supplied) seen.add(id);
  }
  let body,
    supplied = [];
  if (command === 'tree') body = reader.tree(seen);
  else if (command === 'source') {
    const material = reader.source(target);
    const start = material.start ?? 0;
    const end = material.end ?? start + (material.text?.length ?? 0);
    const rangeKey = 'range:' + json([material.file, start, end]);
    const covered =
      material.file &&
      [...seen].some((id) => {
        if (!id.startsWith('range:')) return false;
        const [file, lo, hi] = JSON.parse(id.slice(6));
        return file === material.file && lo <= start && end <= hi;
      });
    body = covered ? { alreadyRead: target } : material;
    supplied = material.file ? [rangeKey] : [];
  } else {
    const el = reader.lookup(target);
    if (command === 'expand') body = reader.expand(el, seen);
    else if (command === 'js') body = reader.js(el);
    else if (command === 'size') {
      const next = reader.read(el, seen).body;
      body = {
        chars: size(next),
        ...(next.contentChars ? { contentChars: next.contentChars } : {}),
      };
    } else
      ({ body, supplied } =
        command === 'reread'
          ? reader.packet(el, new Set())
          : command === 'read-full'
            ? reader.render(el, seen)
            : reader.read(el, seen));
  }
  await new Promise((resolve, reject) =>
    process.stdout.write(json(body) + '\n', (err) => (err ? reject(err) : resolve())),
  );
  if (supplied.length) {
    const file = path.join(dir, randomUUID());
    await fs.writeFile(file + '.tmp', json({ command, target, chars: size(body), supplied }), {
      flag: 'wx',
    });
    await fs.rename(file + '.tmp', file + '.json');
  }
}
