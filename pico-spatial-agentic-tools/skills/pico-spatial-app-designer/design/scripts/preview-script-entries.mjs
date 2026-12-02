/*
 * Copyright 2026 PICO Immersive Pte. Ltd.
 * SPDX-License-Identifier: Apache-2.0
 */

// Source ranges are reading aids. Never evaluate application scripts while indexing a Preview.
export function scriptEntries(current) {
  const blocks = [];
  for (const [file, bytes] of current.files) {
    if (/\.[cm]?js$/i.test(file)) blocks.push({ file, offset: 0, text: bytes.toString('utf8') });
  }
  for (const block of current.blocks) {
    if (
      block.tag === 'script' &&
      !block.attrs.src &&
      block.text.trim() &&
      (!block.attrs.type || /^(module|(?:application|text)\/javascript)$/i.test(block.attrs.type))
    ) {
      blocks.push({ file: current.index.preview, offset: block.offset, text: block.text });
    }
  }
  const entries = new Map();
  const targets = new Map();
  const identifiers = new Set(
    current.elements.flatMap((el) => Object.keys(el.attrs).map((name) => '[' + name + ']')),
  );
  for (const el of current.elements) if (el.attrs.id) identifiers.add('#' + el.attrs.id);
  for (const [blockIndex, block] of blocks.entries()) {
    const { text, file, offset } = block;
    const definitions = new Map();
    const candidates = [];
    // Retain complete statement ranges around literals; nested callback statements are also
    // candidates. Comments and string/template contents never open a delimiter.
    const tokens =
      /\/\*[\s\S]*?\*\/|\/\/[^\n]*|"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'|`(?:\\[\s\S]|[^`\\])*`|[\w$-]+|[^\s]/g;
    const frames = [{ start: null, names: new Set(), ids: new Set(), close: '', statements: true }];
    const finish = (frame, end) => {
      if (frame.start === null) return;
      const start = frame.start;
      const code = text.slice(start, end);
      const def = /^(?:(?:export|async)\s+)*(?:const|let|var|function|class)\s+([\w$]+)/.exec(
        code,
      )?.[1];
      if (frame.ids.size || def) {
        const id = 'js' + blockIndex + '@' + start;
        const entry = {
          id,
          file,
          start: offset + start,
          end: offset + end,
          names: frame.names,
          ids: frame.ids,
        };
        if (def) definitions.set(def, id);
        candidates.push(entry);
      }
      frame.start = null;
      frame.names = new Set();
      frame.ids = new Set();
    };
    let previousEnd = 0;
    let previousToken = '';
    for (const match of text.matchAll(tokens)) {
      const token = match[0];
      if (token.startsWith('//') || token.startsWith('/*')) continue;
      let frame = frames.at(-1);
      if (token === frame.close && frames.length > 1) {
        if (frame.statements) finish(frame, match.index);
        frames.pop();
        previousEnd = match.index + token.length;
        previousToken = token;
        continue;
      }
      if (
        frame.statements &&
        /^(?:const|let|var|function|class|export)$/.test(token) &&
        text.slice(previousEnd, match.index).includes('\n')
      )
        finish(frame, previousEnd);
      if (frame.start === null) frame.start = match.index;
      if (/^['"`]/.test(token)) {
        const literal = token.slice(1, -1);
        const ids = [
          '#' + literal,
          ...Array.from(literal.matchAll(/#([\w-]+)|\[([\w-]+)(?:\]|=)/g), (m) =>
            m[1] ? '#' + m[1] : '[' + m[2] + ']',
          ),
        ];
        for (const id of ids.filter((id) => identifiers.has(id))) {
          // Associate the literal with its enclosing statement, including event registration.
          for (const ancestor of frames) if (ancestor.statements) ancestor.ids.add(id);
        }
      } else if (/^[\w$-]+$/.test(token)) {
        for (const ancestor of frames) if (ancestor.statements) ancestor.names.add(token);
      }
      if (['(', '[', '{'].includes(token)) {
        frames.push({
          statements:
            token === '{' && [')', '>', 'else', 'try', 'finally', 'do'].includes(previousToken),
          start: null,
          names: new Set(),
          ids: new Set(),
          close: { '(': ')', '[': ']', '{': '}' }[token],
        });
      } else if (token === ';' && frame.statements) finish(frame, match.index + 1);
      previousEnd = match.index + token.length;
      previousToken = token;
    }
    finish(frames[0], text.length);
    for (const entry of candidates) {
      const { id, start, end, names, ids } = entry;
      const dependencies = [
        ...new Set(
          [...names].map((name) => definitions.get(name)).filter((dep) => dep && dep !== id),
        ),
      ];
      entries.set(id, {
        file,
        start,
        end,
        chars: [...text.slice(start - offset, end - offset)].length,
        dependencies,
        targets: [...ids],
      });
      for (const target of ids) {
        const list = targets.get(target) ?? [];
        list.push(id);
        targets.set(target, list);
      }
    }
  }
  for (const [target, ids] of targets) {
    // Broad module/IIFE wrappers include every target. Prefer the nested statements
    // and keep an enclosing listener when its callback changes this target.
    targets.set(
      target,
      ids.filter((id) => {
        const item = entries.get(id);
        const nested = ids.some((other) => {
          const child = entries.get(other);
          return (
            other !== id &&
            child.file === item.file &&
            child.start >= item.start &&
            child.end <= item.end
          );
        });
        if (!nested) return true;
        const block = blocks[Number(id.slice(2, id.indexOf('@')))];
        const code = block.text.slice(item.start - block.offset, item.end - block.offset);
        return /^(?:(?:const|let|var)\s+[\w$]+\s*=|[^;{}]*?\.addEventListener\s*\()/.test(code);
      }),
    );
  }
  return { entries, targets };
}
