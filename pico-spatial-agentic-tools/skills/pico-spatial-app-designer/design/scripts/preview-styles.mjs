// Read authored CSS alongside Preview nodes. Keep cascade inputs and conditional
// rules available for restoration. The browser inspector owns computed styles.
const tokens = /"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'|\\[\s\S]|[()[\]{};,>+~]|\s+/g;

function withoutComments(text) {
  return text.replace(/"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'|\/\*[\s\S]*?\*\//g, (value) =>
    value.startsWith('/*') ? value.replace(/[^\r\n]/g, ' ') : value,
  );
}

function* delimiters(text, chars) {
  let depth = 0;
  for (const match of text.matchAll(tokens)) {
    const token = match[0];
    if (token === ')' || token === ']' || token === '}') depth--;
    if (depth === 0 && (chars.includes(token) || (chars.includes(' ') && /^\s/.test(token))))
      yield match;
    if (token === '(' || token === '[' || token === '{') depth++;
  }
}

function split(text, chars) {
  let start = 0;
  const parts = [];
  for (const match of delimiters(text, chars)) {
    parts.push(text.slice(start, match.index));
    start = match.index + match[0].length;
  }
  parts.push(text.slice(start));
  return parts;
}

function declarations(text) {
  return split(text, ';').flatMap((entry) => {
    const match = /^\s*(--[\w-]+|[a-z-][\w-]*)\s*:\s*([\s\S]+?)\s*$/i.exec(entry);
    if (!match) return [];
    const property = match[1].startsWith('--') ? match[1] : match[1].toLowerCase();
    const important = /!\s*important$/i.test(match[2]);
    return [
      {
        property,
        value: match[2].replace(/\s*!\s*important$/i, ''),
        ...(important ? { important } : {}),
      },
    ];
  });
}

const attribute = /^\[([\w-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([\w-]+)))?\]/;
const stateAttribute = /^(?:aria-|data-|hidden$|checked$|disabled$|open$|selected$)/;
const pseudoState =
  /^:(?:active|hover|focus-visible|focus-within|focus|disabled|enabled|checked|empty|first-child|last-child)(?![\w-])/;

function compound(text) {
  const tests = [];
  const tag = /^(?:[a-z][\w-]*|\*)/i.exec(text)?.[0];
  if (tag && tag !== '*') tests.push((el) => el.name === tag.toLowerCase());
  let rest = text.slice(tag?.length ?? 0);
  while (rest) {
    const simple = /^([.#])([\w-]+)/.exec(rest);
    const attr = attribute.exec(rest);
    const pseudo = pseudoState.exec(rest);
    if (simple) {
      const [, type, value] = simple;
      tests.push((el) =>
        type === '#' ? el.attrs.id === value : (el.attrs.class ?? '').split(/\s+/).includes(value),
      );
      rest = rest.slice(simple[0].length);
    } else if (attr) {
      const [, name, quoted, single, bare] = attr;
      const key = name.toLowerCase();
      const value = quoted ?? single ?? bare;
      tests.push((el) => {
        const matches =
          value === undefined ? Object.hasOwn(el.attrs, key) : el.attrs[key] === value;
        return matches || (stateAttribute.test(key) ? 'conditional' : false);
      });
      rest = rest.slice(attr[0].length);
    } else if (rest.startsWith(':root') && !/[\w-]/.test(rest[5] ?? '')) {
      tests.push((el) => el.name === 'html' && !el.parent);
      rest = rest.slice(5);
    } else if (pseudo) {
      tests.push(() => 'conditional');
      rest = rest.slice(pseudo[0].length);
    } else {
      return null;
    }
  }
  return (el) => {
    let conditional = false;
    for (const test of tests) {
      const match = test(el);
      if (!match) return false;
      conditional ||= match === 'conditional';
    }
    return conditional ? 'conditional' : 'authored';
  };
}

function compileSelector(selector) {
  if ([...delimiters(selector, '+~')].length) return null;
  const children = split(selector, '>');
  const parts = [];
  for (const child of children) {
    const compounds = split(child.trim(), ' ').filter(Boolean);
    if (!compounds.length) return null;
    for (const [index, text] of compounds.entries()) {
      const test = compound(text);
      if (!test) return null;
      parts.push({ test, direct: index === 0 });
    }
  }
  const matches = (el, index) => {
    const { test, direct } = parts[index];
    const current = test(el);
    if (!current || index === 0) return current;
    let possible = false;
    for (let parent = el.parent; parent; parent = parent.parent) {
      const previous = matches(parent, index - 1);
      if (previous === 'authored' && current === 'authored') return 'authored';
      if (previous) possible = 'conditional';
      if (direct) break;
    }
    return possible;
  };
  return (el) => matches(el, parts.length - 1);
}

const importPath =
  /^@import\s+(?:"([^"]+)"|'([^']+)'|url\(\s*(?:"([^"]+)"|'([^']+)'|([^)\s]+))\s*\))\s*(.*)$/is;
const nestedRules = /^@(?:media|supports|container|layer)\b/i;

function readRules({ sheets, files, resolve }) {
  const rules = [];
  const unresolved = [];
  const parse = (sheet, parents, conditions) => {
    const { path, line } = sheet;
    const contents = sheet.text ?? files.get(path)?.toString('utf8');
    if (contents === undefined || parents.includes(path)) {
      unresolved.push({ source: { path, line }, reason: 'Stylesheet unavailable or import cycle' });
      return;
    }
    const css = withoutComments(contents);
    const sourceAt = (offset) => ({
      path,
      line: line + css.slice(0, offset).split('\n').length - 1,
    });
    function blocks(text, base, contexts) {
      let start = 0;
      let header;
      for (const match of delimiters(text, '{};')) {
        if (match[0] === '}') {
          if (!header) continue;
          const { selector, source, body } = header;
          const content = text.slice(body, match.index);
          if (nestedRules.test(selector)) blocks(content, base + body, [...contexts, selector]);
          else if (selector.startsWith('@') || [...delimiters(content, '{')].length) {
            unresolved.push({
              selector,
              source,
              conditions: contexts,
              reason: 'Unsupported CSS block',
            });
          } else {
            const values = declarations(content);
            for (const part of split(selector, ',')) {
              const selector = part.trim();
              const test = compileSelector(selector);
              if (!test)
                unresolved.push({
                  selector,
                  source,
                  conditions: contexts,
                  declarations: values,
                  reason: 'Unsupported selector',
                });
              else if (values.length)
                rules.push({
                  record: {
                    id: 'css-' + rules.length,
                    selector,
                    source,
                    conditions: contexts,
                    declarations: values,
                  },
                  test,
                });
            }
          }
          header = undefined;
          start = match.index + 1;
          continue;
        }
        const raw = text.slice(start, match.index);
        const selector = raw.trim();
        const source = sourceAt(base + start + raw.length - raw.trimStart().length);
        if (match[0] === '{') {
          header = { selector, source, body: match.index + 1 };
          continue;
        }
        const imported = importPath.exec(selector);
        if (imported) {
          const url = imported.slice(1, 6).find(Boolean);
          const target = resolve(path, url);
          if (target)
            parse(
              { path: target, line: 1 },
              [...parents, path],
              imported[6] ? [...contexts, '@import ' + imported[6]] : contexts,
            );
          else
            unresolved.push({
              selector,
              source,
              conditions: contexts,
              reason: 'External stylesheet',
            });
        } else if (selector && !/^@charset\b/i.test(selector)) {
          unresolved.push({
            selector,
            source,
            conditions: contexts,
            reason: 'Unsupported CSS statement',
          });
        }
        start = match.index + 1;
      }
      if (text.slice(start).trim())
        unresolved.push({
          source: sourceAt(base + start),
          conditions: contexts,
          reason: 'Incomplete CSS rule',
        });
    }
    blocks(css, 0, conditions);
  };
  for (const sheet of sheets) parse(sheet, [], sheet.conditions);
  return { rules, unresolved };
}

export function readPreviewStyles(options, elements) {
  const { rules, unresolved } = readRules(options);
  const unknownVariableSource = unresolved.some((item) => !item.declarations);
  const unknownVariables = new Set(
    unresolved.flatMap((item) => item.declarations?.map(({ property }) => property) ?? []),
  );
  const used = new Set();
  const matches = new Map();
  for (const el of elements) {
    const inline = declarations(withoutComments(el.attrs.style ?? ''));
    const matched = rules.flatMap(({ record, test }) => {
      const match = test(el);
      if (!match) return [];
      used.add(record.id);
      return [{ record, match: record.conditions.length ? 'conditional' : match }];
    });
    matches.set(el, { inline, matched });
  }
  const byNode = new Map();
  for (const [el, { inline, matched }] of matches) {
    const refs = new Set();
    const addRefs = (value) => {
      for (const match of value.matchAll(/\bvar\(\s*(--[\w-]+)/g)) refs.add(match[1]);
    };
    for (const { value } of [
      ...inline,
      ...matched.flatMap(({ record }) => record.declarations),
      ...Object.values(el.attrs).map((value) => ({ value })),
    ])
      addRefs(value);
    const definitions = [];
    const styledAncestors = [];
    for (let ancestor = el; ancestor && matches.has(ancestor); ancestor = ancestor.parent) {
      const { matched, inline } = matches.get(ancestor);
      const node = 'n' + ancestor.index;
      if (ancestor !== el && (matched.length || inline.length)) styledAncestors.push(node);
      for (const { record, match } of matched) {
        for (const { property, value } of record.declarations) {
          if (property.startsWith('--'))
            definitions.push({ name: property, value, node, rule: record.id, match });
        }
      }
      for (const { property, value } of inline) {
        if (property.startsWith('--'))
          definitions.push({ name: property, value, node, inline: true });
      }
    }
    for (const name of refs) {
      for (const definition of definitions) if (definition.name === name) addRefs(definition.value);
    }
    const variables = definitions.filter(({ name }) => refs.has(name));
    const missingVariables = [...refs].filter(
      (name) => !variables.some((item) => item.name === name),
    );
    // Resolve simple, unambiguous values. Preserve competing and indirect definitions
    // for browser inspection, which can evaluate the cascade and the active state.
    const resolvedVariables = [];
    if (!unknownVariableSource) {
      for (const name of refs) {
        if (unknownVariables.has(name)) continue;
        const candidates = variables.filter((item) => item.name === name);
        const first = candidates.find((item) => item.inline || item.match === 'authored');
        if (
          first &&
          !/\b(?:var|env|attr)\s*\(|^(?:inherit|initial|unset|revert(?:-layer)?)$/i.test(
            first.value,
          ) &&
          candidates.every((item) => item.value === first.value)
        ) {
          resolvedVariables.push({ name, value: first.value });
        }
      }
    }
    byNode.set(el, {
      ...(matched.length
        ? { rules: matched.map(({ record, match }) => ({ id: record.id, match })) }
        : {}),
      ...(inline.length ? { inline } : {}),
      ...(styledAncestors.length ? { styledAncestors } : {}),
      ...(variables.length ? { variables } : {}),
      ...(resolvedVariables.length ? { resolvedVariables } : {}),
      ...(missingVariables.length ? { missingVariables } : {}),
    });
  }
  const records = rules
    .filter(({ record }) => used.has(record.id))
    .map(({ record }) => ({ role: 'style-rule', value: record }));
  records.push(
    ...unresolved.map((value) => ({
      role: 'style-unresolved',
      value: { ...value, ...styleGap(value, elements, options.allElements ?? elements) },
    })),
  );
  if (options.variableUsage) {
    const needed = new Set(options.variableUsage.names);
    const refs = (value) => {
      for (const match of String(value).matchAll(/\bvar\(\s*(--[\w-]+)/g)) needed.add(match[1]);
    };
    const definitions = [];
    for (const el of elements) {
      for (const value of Object.values(el.attrs)) refs(value);
      const style = byNode.get(el);
      for (const variable of style.variables ?? []) needed.add(variable.name);
      for (const name of style.missingVariables ?? []) needed.add(name);
      for (const declaration of style.inline ?? []) {
        definitions.push(declaration);
        if (!declaration.property.startsWith('--')) refs(declaration.value);
      }
    }
    for (const { record } of rules) {
      definitions.push(...record.declarations);
      if (used.has(record.id))
        for (const declaration of record.declarations)
          if (!declaration.property.startsWith('--')) refs(declaration.value);
    }
    // Unknown selectors may create visual content outside the static DOM.
    // Keep their dependencies even when a host cannot be associated yet.
    for (const value of unresolved) refs(JSON.stringify(value));
    for (const name of needed)
      for (const declaration of definitions)
        if (declaration.property === name) refs(declaration.value);
    if (!options.variableUsage.preserveAll)
      for (const row of records)
        if (row.role === 'style-rule')
          row.value = {
            ...row.value,
            declarations: row.value.declarations.filter(
              ({ property }) => !property.startsWith('--') || needed.has(property),
            ),
          };
  }
  return { byNode, records };
}

function styleGap(value, selected, all) {
  const match = /^(.*?)(::?(before|after)|::part\(([\w-]+)\))$/.exec(value.selector ?? '');
  if (!match) return { gap: { scope: 'unassigned' } };
  const host = match[1].replace(/:not\([^()]*\)/g, '');
  const test = compileSelector(host);
  if (!test) return { gap: { scope: 'unassigned' } };
  const candidates = all.filter((el) => test(el));
  const targets = candidates.filter((el) => selected.includes(el));
  return {
    gap: {
      kind: match[4] ? 'component-part' : 'pseudo-element',
      scope: targets.length
        ? 'selected-context'
        : candidates.length
          ? 'other-static-targets'
          : 'unassigned',
      ...(targets.length ? { targets: targets.map((el) => `n${el.index}`) } : {}),
      ...(match[4] ? { part: match[4] } : {}),
      conditional:
        host !== match[1] ||
        targets.some((el) => test(el) === 'conditional') ||
        !!value.conditions?.length,
      next: match[4]
        ? 'Read the override and host component reference/defaults.'
        : 'Read the declarations with the host layout and original conditions.',
      limit:
        'Static host association only; active state, cascade and dynamic hosts remain unverified.',
    },
  };
}
