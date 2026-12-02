/*
 * Copyright 2026 PICO Immersive Pte. Ltd.
 * SPDX-License-Identifier: Apache-2.0
 */

// Conservative reading aids, not a JavaScript evaluator or a runtime completeness check.
const key = (el) => `n${el.index}`;
const lineAt = (text, offset) => text.slice(0, offset).split('\n').length;

export function previewReadingContext({ index, files, elements }, selected) {
  const scripts = [];
  for (const [path, bytes] of files) {
    if (!/\.[cm]?js$/i.test(path) && path !== index.preview) continue;
    const text = bytes.toString('utf8');
    if (/\.[cm]?js$/i.test(path)) scripts.push({ path, text, line: 1 });
    if (path === index.preview)
      for (const match of text.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)) {
        if (/type\s*=\s*["']application\/json["']/i.test(match[1])) continue;
        scripts.push({
          path,
          text: match[2],
          line: lineAt(text, match.index + match[0].indexOf('>') + 1),
        });
      }
  }
  const names = new Set();
  const records = [];
  let preserveAll = false;
  const uncertain = (source, reason) => {
    preserveAll = true;
    records.push({
      role: 'reading-gap',
      value: {
        kind: 'variable-usage',
        scope: 'unassigned',
        source,
        reason,
        next: 'Read the variable consumer before narrowing definitions; all matched definitions are retained.',
      },
    });
  };
  for (const use of index.uses)
    if (use.external && ['script', 'module'].includes(use.kind))
      uncertain({ path: use.owner }, 'External script variable usage is not inspected.');
  for (const script of scripts) {
    const { path, text, line } = script;
    // Includes component Shadow DOM CSS and literal property names in helper call sites.
    for (const match of text.matchAll(/--[\w-]+/g)) names.add(match[0]);
    const dynamic = /\bvar\(\s*(?!\s*--[\w-]+\s*[,)])/.exec(text);
    const property = [...text.matchAll(/\.getPropertyValue\(\s*([^\n)]*)/g)].find(
      (match) =>
        !text.slice(0, match.index).endsWith('.style') && !/^(['"])(--[\w-]+)\1\s*$/.test(match[1]),
    );
    const unknown = dynamic ?? property;
    if (unknown)
      uncertain(
        { path, line: line + lineAt(text, unknown.index) - 1 },
        'A computed variable reference cannot be resolved statically.',
      );

    // Only associate literal targets. Alias recognition is evidence, not full dataflow.
    const aliases = new Map();
    for (const match of text.matchAll(
      /\b([\w$]+)\[([\w$]+)\]\s*=\s*document\.getElementById\(\2\)/g,
    ))
      aliases.set(match[1], line + lineAt(text, match.index) - 1);
    const writes =
      /(?:document\.getElementById\(\s*(['"])([^'"]+)\1\s*\)|([\w$]+)\[(['"])([^'"]+)\4\])\s*\.\s*(innerHTML\s*=|(?:appendChild|replaceChildren|insertAdjacentHTML)\s*\()/g;
    const groups = new Map();
    for (const match of text.matchAll(writes)) {
      if (match[3] && !aliases.has(match[3])) continue;
      const id = match[2] ?? match[5];
      const target = elements.find((el) => el.attrs.id === id);
      if (!target || !selected.includes(target)) continue;
      const source = { path, line: line + lineAt(text, match.index) - 1 };
      let group = groups.get(id);
      if (!group) {
        group = {
          kind: 'dynamic-content',
          scope: 'selected-context',
          target: key(target),
          source,
          ...(match[3] ? { aliasSource: { path, line: aliases.get(match[3]) } } : {}),
          staticChildren: elements.filter((el) => el.parent === target).length,
          writes: [],
          next: 'Read the generator and generated-node styles; inspect the existing rendered state if still uncertain.',
          limit:
            'Literal target candidate only; generated content, alias changes and other script patterns are not resolved.',
        };
        groups.set(id, group);
      }
      group.writes.push({ source, operation: match[6] });
    }
    records.push(...[...groups.values()].map((value) => ({ role: 'reading-gap', value })));
  }
  // Dynamic nodes may match rules absent from the selected static tree. Preserve
  // their variable dependencies without pretending their style rules were read.
  for (const [path, bytes] of files)
    if (/\.(?:css|html?)$/i.test(path))
      for (const match of bytes.toString('utf8').matchAll(/\bvar\(\s*(--[\w-]+)/g))
        names.add(match[1]);
  return { variableUsage: { names, preserveAll }, records };
}
