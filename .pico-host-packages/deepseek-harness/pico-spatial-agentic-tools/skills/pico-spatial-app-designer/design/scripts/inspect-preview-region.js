/* global document, getComputedStyle, innerWidth, innerHeight, location -- running Preview */

// Load into the running Preview, then call inspectPreviewRegion({ selector, state }).
// This inspects the current state; it does not click controls or take screenshots.
(() => {
  const properties = [
    'display',
    'visibility',
    'opacity',
    'position',
    'box-sizing',
    'width',
    'height',
    'min-width',
    'max-width',
    'min-height',
    'max-height',
    'padding',
    'margin',
    'gap',
    'flex',
    'flex-direction',
    'flex-wrap',
    'grid-template-columns',
    'grid-template-rows',
    'align-items',
    'align-self',
    'justify-content',
    'overflow-x',
    'overflow-y',
    'font-family',
    'font-size',
    'font-weight',
    'line-height',
    'color',
    'background-color',
    'background-image',
    'border',
    'border-radius',
    'object-fit',
    'object-position',
    'white-space',
    'text-overflow',
    'transform',
    'z-index',
  ];

  const builderFormat = 'preview-builder-region/v1';
  const borderEdges = ['border-top', 'border-right', 'border-bottom', 'border-left'];
  const layoutProperties = [
    ...properties,
    ...borderEdges,
    'top',
    'right',
    'bottom',
    'left',
    'align-content',
    'justify-items',
    'justify-self',
    'grid-column',
    'grid-row',
    'grid-auto-flow',
    'flex-grow',
    'flex-shrink',
    'flex-basis',
    'border-collapse',
    'table-layout',
    'vertical-align',
    'letter-spacing',
    'text-align',
    'background-size',
    'background-position',
    'box-shadow',
    'backdrop-filter',
    'filter',
    'clip-path',
    'mask-image',
    'fill',
    'stroke',
    'stroke-width',
  ];
  const layoutKeys = layoutProperties.filter((key) => key !== 'width' && key !== 'height');
  // Observed values are compared literally. Colors, typography and authored
  // attributes remain explicit even when they happen to match a browser default.
  const styleDefaults = {
    visibility: 'visible',
    opacity: '1',
    position: 'static',
    'max-width': 'none',
    'max-height': 'none',
    padding: '0px',
    margin: '0px',
    gap: 'normal',
    flex: '0 1 auto',
    'flex-direction': 'row',
    'flex-wrap': 'nowrap',
    'grid-template-columns': 'none',
    'grid-template-rows': 'none',
    'align-items': 'normal',
    'align-self': 'auto',
    'justify-content': 'normal',
    'overflow-x': 'visible',
    'overflow-y': 'visible',
    'line-height': 'normal',
    'background-image': 'none',
    'border-radius': '0px',
    'object-fit': 'fill',
    'object-position': '50% 50%',
    'white-space': 'normal',
    'text-overflow': 'clip',
    transform: 'none',
    'z-index': 'auto',
    top: 'auto',
    right: 'auto',
    bottom: 'auto',
    left: 'auto',
    'align-content': 'normal',
    'justify-items': 'normal',
    'justify-self': 'auto',
    'grid-column': 'auto',
    'grid-row': 'auto',
    'grid-auto-flow': 'row',
    'flex-grow': '0',
    'flex-shrink': '1',
    'flex-basis': 'auto',
    'border-collapse': 'separate',
    'table-layout': 'auto',
    'vertical-align': 'baseline',
    'letter-spacing': 'normal',
    'text-align': 'start',
    'background-size': 'auto',
    'background-position': '0% 0%',
    'box-shadow': 'none',
    'backdrop-filter': 'none',
    filter: 'none',
    'clip-path': 'none',
    'mask-image': 'none',
    fill: 'rgb(0, 0, 0)',
    stroke: 'none',
    'stroke-width': '1px',
  };
  const has = (object, key) => Object.hasOwn(object, key);
  const json = JSON.stringify;
  const snapshotLimit = 24;
  const snapshots = new Map();
  const styles = new Map();
  const templates = new Map();
  const namespace = Array.from(globalThis.crypto.getRandomValues(new Uint8Array(12)), (byte) =>
    byte.toString(16).padStart(2, '0'),
  ).join('');
  let sequence = 0;

  function recordsEqual(left, right) {
    return json(left) === json(right);
  }

  function changesBetween(before, after, path = []) {
    if (recordsEqual(before, after)) return [];
    const replacement = [{ path, value: after }];
    if (
      !before ||
      !after ||
      typeof before !== 'object' ||
      typeof after !== 'object' ||
      Array.isArray(before) !== Array.isArray(after) ||
      (Array.isArray(after) && before.length !== after.length)
    )
      return replacement;
    const changes = Object.entries(after).flatMap(([key, value]) =>
      changesBetween(before[key], value, [...path, Array.isArray(after) ? Number(key) : key]),
    );
    for (const key of Object.keys(before)) {
      if (!has(after, key)) changes.push({ path: [...path, key], remove: true });
    }
    return json(changes).length < json(replacement).length ? changes : replacement;
  }

  function intern(pool, used, prefix, value) {
    const signature = json(value);
    let key = pool.get(signature);
    if (!key) {
      key = prefix + ++sequence;
      pool.set(signature, key);
      if (pool.size > 4096) pool.delete(pool.keys().next().value);
    }
    used[key] = value;
    return key;
  }

  function sharedStyles(definitions, inherited) {
    const result = {};
    const earlier = [];
    for (const [key, value] of Object.entries(definitions)) {
      if (!inherited.has(key)) {
        let best = value;
        for (const [base, declarations] of earlier) {
          const set = Object.fromEntries(
            Object.entries(value).filter(([name, val]) => declarations[name] !== val),
          );
          const unset = Object.keys(declarations).filter((name) => !has(value, name));
          const candidate = {
            extends: base,
            ...(Object.keys(set).length ? { set } : {}),
            ...(unset.length ? { unset } : {}),
          };
          if (json(candidate).length < json(best).length) best = candidate;
        }
        result[key] = best;
      }
      earlier.push([key, value]);
    }
    return result;
  }

  function rowDataRules(rows) {
    const first = rows[0];
    if (!first || rows.length < 2) return [];
    const rules = [];
    function collect(value, path = []) {
      if (typeof value !== 'string') {
        if (value && typeof value === 'object')
          for (const [key, child] of Object.entries(value))
            collect(child, [...path, Array.isArray(value) ? Number(key) : key]);
        return;
      }
      // Derive bindings and labels only. Styles, asset paths and element IDs
      // remain independent facts.
      const attr = path.at(-1);
      if (
        path.at(-2) !== 'attrs' ||
        (!attr.startsWith('data-') && attr !== 'semantic-label' && attr !== 'aria-label')
      )
        return;
      const at = (row, keys) => keys.reduce((part, key) => part?.[key], row.record);
      const values = rows.map((row) => at(row, path));
      for (let column = 0; column < first.values.length; column++) {
        const cell = first.values[column];
        if (!cell || new Set(rows.map((row) => row.values[column])).size < 2) continue;
        const i = value.indexOf(cell);
        if (i < 0) continue;
        const prefix = value.slice(0, i);
        const suffix = value.slice(i + cell.length);
        if (!rows.every((row, index) => values[index] === prefix + row.values[column] + suffix))
          continue;
        const rule = { path, column, ...(prefix ? { prefix } : {}), ...(suffix ? { suffix } : {}) };
        if (json(rule).length >= values.reduce((sum, item) => sum + json(item).length, 0)) continue;
        rules.push(rule);
        for (const row of rows) delete at(row, path.slice(0, -1))[attr];
        break;
      }
    }
    collect(first.record);
    return rules;
  }

  function readBuilder(root, options) {
    const { selector, state, base, known = base, depth = 0, node = [], offset, limit } = options;
    if (
      !Number.isInteger(depth) ||
      depth < 0 ||
      depth > 3 ||
      !Array.isArray(node) ||
      node.some((ordinal) => !Number.isSafeInteger(ordinal) || ordinal < 0) ||
      [base, known].some((value) => value !== undefined && typeof value !== 'string')
    )
      throw new Error('Builder reads require depth 0 to 3 and a nonnegative child path');

    const selected = node.reduce((element, index) => element?.children[index], root);
    if (!selected) throw new Error('This child path is absent in the active Preview state');
    const viewportPx = { width: innerWidth, height: innerHeight };
    const scope = {
      url: location.href,
      selector,
      nodePath: node,
      depth,
      offset,
      limit,
      viewportPx,
    };
    const exportedStyles = {};
    const exportedTemplates = {};
    const visualChecks = [];
    const candidates = new Map();
    let expanded = 0;

    function detailsRequired(path, reason, inspect) {
      visualChecks.push({ node: path, reason, inspect });
    }

    function decls(style, keys = layoutKeys) {
      const border = style.getPropertyValue('border');
      return Object.fromEntries(
        keys
          .map((key) => [key, style.getPropertyValue(key)])
          .filter(
            ([key, value]) =>
              value &&
              value !== styleDefaults[key] &&
              (!borderEdges.includes(key) || (value !== border && !/^0px none(?: |$)/.test(value))),
          ),
      );
    }

    function styleRef(style, keys) {
      return intern(styles, exportedStyles, 's', decls(style, keys));
    }

    function attributes(element, omit = []) {
      return Object.fromEntries(
        [...element.attributes]
          .filter(({ name }) => !omit.includes(name))
          .sort((left, right) => left.name.localeCompare(right.name))
          .map(({ name, value }) => [name, value]),
      );
    }

    function position(element) {
      const { width, height } = element.getBoundingClientRect();
      return { width, height };
    }

    function text(element) {
      return [...element.childNodes]
        .filter((item) => item.nodeType === 3)
        .map((item) => item.textContent)
        .join('');
    }

    function summary(element, path) {
      return {
        node: path,
        tag: element.localName,
        ...(element.id ? { id: element.id } : {}),
        ...(element.getAttribute('data-region')
          ? { name: element.getAttribute('data-region') }
          : {}),
        unread: true,
      };
    }

    function nodeRecord(element) {
      const style = getComputedStyle(element);
      const attrs = attributes(element, ['id']);
      const value =
        typeof element.value === 'string' &&
        element.value !== attrs.value &&
        element.type !== 'password'
          ? element.value
          : undefined;
      if (element.type === 'password') delete attrs.value;
      const direct = text(element);
      return {
        tag: element.localName,
        ...(element.id ? { id: element.id } : {}),
        ...(Object.keys(attrs).length ? { attrs } : {}),
        ...(direct.trim() ? { text: direct } : {}),
        ...(value !== undefined ? { value } : {}),
        boundsPx: position(element),
        style: styleRef(style),
        rendered: element.getClientRects().length > 0 && style.visibility === 'visible',
      };
    }

    function decorations(element, path) {
      const result = [];
      for (const selector of ['::before', '::after']) {
        const style = getComputedStyle(element, selector);
        if (style.content === 'none' || style.content === 'normal') continue;
        result.push({ selector, content: style.content, style: styleRef(style, layoutProperties) });
      }
      if (getComputedStyle(element).backdropFilter !== 'none') {
        detailsRequired(
          path,
          'composite-paint-unchecked',
          'Check the material against its actual backdrop in this state.',
        );
      }
      return result;
    }

    function percentageBars(element) {
      const children = [...element.children];
      const label =
        element.getAttribute('aria-label') || element.parentElement?.getAttribute('aria-label');
      if (!label || children.length < 2 || children.length > limit) return;
      const surface = getComputedStyle(element);
      if (surface.display !== 'flex' || surface.flexDirection !== 'row') return;
      const height =
        element.clientHeight - parseFloat(surface.paddingTop) - parseFloat(surface.paddingBottom);
      if (height <= 0) return;
      const overlayKeys = layoutProperties.filter((key) => key !== 'height' && key !== 'top');
      const percent = (value) => (/^\d+(?:\.\d+)?%$/.test(value.trim()) ? parseFloat(value) : NaN);
      const close = (actual, expected) =>
        expected > 0 && expected <= 1.001 * height && Math.abs(actual - expected) <= 0.08;
      const values = [];
      const widths = [];
      let template;
      let series;
      for (const child of children) {
        if (!child.style || child.children.length || text(child).trim()) return;
        const props = [...child.style];
        if (props.length < 1 || props.length > 2) return;
        const input = props.includes('height') ? 'height' : props[0];
        if (input !== 'height' && !input.startsWith('--')) return;
        const secondary = props.find((key) => key !== input);
        if (secondary && (input !== 'height' || !secondary.startsWith('--'))) return;
        const primary = percent(child.style.getPropertyValue(input));
        const { height: barHeight, width } = position(child);
        if (!close(barHeight, (height * primary) / 100)) return;
        const style = getComputedStyle(child);
        const overlay = getComputedStyle(child, '::after');
        const before = getComputedStyle(child, '::before');
        const painted = (pseudo) => !['none', 'normal'].includes(pseudo.content);
        if (painted(before) || Boolean(secondary) !== painted(overlay)) return;
        const sample = secondary ? percent(child.style.getPropertyValue(secondary)) : undefined;
        if (
          secondary &&
          (!close(parseFloat(overlay.height), (barHeight * sample) / 100) ||
            overlay.position !== 'absolute' ||
            overlay.margin !== '0px' ||
            !Number.isFinite(parseFloat(overlay.top)) ||
            !Number.isFinite(parseFloat(overlay.bottom)) ||
            Math.abs(
              parseFloat(overlay.top) +
                parseFloat(overlay.height) +
                parseFloat(overlay.bottom) -
                barHeight,
            ) > 0.08)
        )
          return;
        const mark = {
          tag: child.localName,
          attrs: attributes(child, ['style']),
          style: decls(style),
          ...(secondary
            ? { overlayStyle: decls(overlay, overlayKeys), overlayContent: overlay.content }
            : {}),
        };
        const mapping = [
          { property: input, basis: 'plot-content-height' },
          ...(secondary ? [{ property: secondary, basis: 'primary-mark-height' }] : []),
        ];
        if (template && (!recordsEqual(mark, template) || !recordsEqual(mapping, series))) return;
        template = mark;
        series = mapping;
        widths.push(width);
        values.push(secondary ? [primary, sample] : [primary]);
      }
      const { style, overlayStyle, ...mark } = template;
      return {
        kind: 'percentage-bars',
        label,
        data: values,
        series,
        plotContentHeightPx: height,
        ...(widths.some((width) => width !== widths[0]) ? { widthsPx: widths } : {}),
        markTemplate: {
          ...mark,
          boundsPx: { width: widths[0] },
          style: intern(styles, exportedStyles, 's', style),
          ...(overlayStyle
            ? { overlayStyle: intern(styles, exportedStyles, 's', overlayStyle) }
            : {}),
        },
      };
    }

    function graphic(element, path, record, start) {
      if (element.localName === 'canvas') {
        record.graphic = {
          kind: 'canvas',
          intrinsicWidth: element.width,
          intrinsicHeight: element.height,
        };
        detailsRequired(
          path,
          'canvas-content-unread',
          'Inspect drawing data or the running Preview; the bounds do not describe the drawing.',
        );
      } else if (element.localName === 'svg') {
        const children = [...element.children];
        const simple = new Set([
          'path',
          'polyline',
          'polygon',
          'circle',
          'ellipse',
          'rect',
          'line',
        ]);
        if (
          children.length > limit ||
          children.reduce((size, child) => size + child.outerHTML.length, 0) > 8192 ||
          children.some(
            (child) =>
              !simple.has(child.localName) ||
              child.children.length ||
              child.hasAttribute('transform'),
          )
        ) {
          detailsRequired(
            path,
            'svg-geometry-unread',
            'Read the original SVG or its reviewed source; preserve viewBox, definitions and geometry.',
          );
        } else {
          record.graphic = {
            kind: 'svg',
            elements: children.map((child) => ({ tag: child.localName, attrs: attributes(child) })),
          };
          if (children.length)
            record.graphic.styles = children.map((child) => styleRef(getComputedStyle(child)));
        }
      } else if (start === 0) {
        const plot = percentageBars(element);
        if (plot) record.graphic = plot;
      }
    }

    function rowTemplate(row, path) {
      const values = [];
      const cells = [...row.cells].map((cell, index) => {
        const cellPath = [...path, index];
        const cellRecord = nodeRecord(cell);
        delete cellRecord.text;
        const part = cell.firstElementChild;
        if (part) {
          cellRecord.part = nodeRecord(part);
          const record = cellRecord.part;
          if (record.attrs?.text !== undefined) {
            values.push(record.attrs.text);
            delete record.attrs.text;
            cellRecord.dataTarget = 'part.attrs.text';
          } else {
            values.push(record.text ?? '');
            delete record.text;
            cellRecord.dataTarget = 'part.text';
          }
          const pseudo = decorations(part, [...cellPath, 0]);
          if (pseudo.length) record.decorations = pseudo;
        } else values.push(text(cell));
        const pseudo = decorations(cell, cellPath);
        if (pseudo.length) cellRecord.decorations = pseudo;
        return cellRecord;
      });
      return { record: { ...nodeRecord(row), cells }, values };
    }

    function table(element, path, record, start) {
      const rows = [...element.rows];
      const head = element.tHead;
      const header = head?.rows[0];
      const columns = header?.cells.length ?? rows[0]?.cells.length ?? 0;
      const simpleContent = (cell) =>
        !cell.children.length ||
        (cell.children.length === 1 &&
          !text(cell).trim() &&
          !cell.firstElementChild.children.length &&
          !['svg', 'canvas', 'img', 'input', 'select', 'textarea'].includes(
            cell.firstElementChild.localName,
          ));
      const visibleRows = rows.filter((row) => row !== header);
      const sample = visibleRows.slice(start, start + limit);
      if (
        !columns ||
        columns > 16 ||
        element.tBodies.length !== 1 ||
        element.tFoot ||
        (head && head.rows.length !== 1) ||
        [header, ...sample]
          .filter(Boolean)
          .some(
            (row) =>
              row.cells.length !== columns ||
              [...row.cells].some(
                (cell) => cell.rowSpan !== 1 || cell.colSpan !== 1 || !simpleContent(cell),
              ),
          )
      ) {
        detailsRequired(
          path,
          'table-structure-unread',
          'Read the original table structure and its cell content before reusing rows.',
        );
        return false;
      }
      const bodyRows = sample.map((row) =>
        rowTemplate(row, [
          ...path,
          [...element.children].indexOf(row.parentElement),
          row.sectionRowIndex,
        ]),
      );
      const rowRules = rowDataRules(bodyRows);
      const template = bodyRows[0]?.record;
      const headers = header
        ? rowTemplate(header, [...path, [...element.children].indexOf(head), 0])
        : undefined;
      record.table = {
        ...(element.caption ? { caption: nodeRecord(element.caption) } : {}),
        ...(headers ? { header: headers.record } : {}),
        columns: Array.from({ length: columns }, (_, index) => ({
          ...(headers ? { title: headers.values[index] } : {}),
          widthPx: (sample[0] ?? header ?? rows[0]).cells[index].getBoundingClientRect().width,
        })),
        ...(template ? { rowTemplate: template } : {}),
        ...(rowRules.length ? { rowRules } : {}),
        rows: bodyRows.map(({ record: row, values }) => {
          const overrides = changesBetween(template, row);
          return { data: values, ...(overrides.length ? { overrides } : {}) };
        }),
        offset: start,
        nextOffset: start + sample.length < visibleRows.length ? start + sample.length : null,
      };
      return true;
    }

    function detailed(element, path, remaining, start = 0) {
      expanded++;
      const record = nodeRecord(element);
      const pseudo = decorations(element, path);
      if (pseudo.length) record.decorations = pseudo;
      graphic(element, path, record, start);
      if (
        element.localName.includes('-') &&
        !element.shadowRoot &&
        globalThis.customElements.get(element.localName)
      ) {
        detailsRequired(
          path,
          'component-internals-unread',
          'Confirm the component variant and overrides; its internal drawing is not accessible.',
        );
      }
      if (element.shadowRoot) record.openShadowRoot = true;
      if (element.localName === 'table' && table(element, path, record, start)) return record;
      if (
        !element.children.length ||
        record.graphic?.elements ||
        record.graphic?.kind === 'percentage-bars'
      )
        return record;
      const end = Math.min(start + limit, element.children.length);
      const children = [];
      for (let i = start; i < end; i++) {
        const child = element.children[i];
        const childPath = [...path, i];
        if (!remaining || expanded >= 32) {
          children.push(summary(child, childPath));
          continue;
        }
        const childRecord = detailed(child, childPath, remaining - 1);
        if (!child.children.length && !childRecord.graphic && !childRecord.decorations) {
          const key = json([childRecord.tag, childRecord.style, childRecord.boundsPx]);
          const entry = candidates.get(key) ?? [];
          entry.push(childRecord);
          candidates.set(key, entry);
        }
        children.push({ node: childPath, record: childRecord });
      }
      const nextOffset = end < element.children.length ? end : null;
      record.children = children;
      if (nextOffset !== null) record.nextOffset = nextOffset;
      if (record.text) {
        let childIndex = 0;
        record.contentOrder = [...element.childNodes].flatMap((child) =>
          child.nodeType === 3 && child.textContent
            ? [child.textContent]
            : child.nodeType === 1
              ? [{ child: childIndex++ }]
              : [],
        );
      }
      return record;
    }

    const record = detailed(selected, node, depth, offset);
    for (const group of candidates.values()) {
      if (group.length < 2) continue;
      const { tag, style, boundsPx } = group[0];
      const attrs = Object.fromEntries(
        Object.entries(group[0].attrs ?? {}).filter(([key, value]) =>
          group.every((item) => item.attrs?.[key] === value),
        ),
      );
      const shared = { tag, style, boundsPx, ...(Object.keys(attrs).length ? { attrs } : {}) };
      const instances = group.map((item) => {
        const { tag, style, boundsPx, attrs: instanceAttrs, ...rest } = item;
        const overrides = Object.fromEntries(
          Object.entries(instanceAttrs ?? {}).filter(([key]) => !has(attrs, key)),
        );
        return {
          template: 't99999',
          ...rest,
          ...(Object.keys(overrides).length ? { attrs: overrides } : {}),
        };
      });
      if (json(shared).length + json(instances).length + 10 >= json(group).length) continue;
      const template = intern(templates, exportedTemplates, 't', shared);
      group.forEach((item, index) => {
        for (const key of Object.keys(item)) delete item[key];
        Object.assign(item, instances[index], { template });
      });
    }

    const { children = [], nextOffset = null, ...regionNode } = record;
    const parent = selected.parentElement;
    const data = {
      node: regionNode,
      children,
      nextOffset,
      visualChecks,
      ...(parent
        ? {
            parentLayout: {
              tag: parent.localName,
              id: parent.id || null,
              style: styleRef(getComputedStyle(parent)),
              boundsPx: position(parent),
            },
          }
        : {}),
    };
    const cached = snapshots.get(known);
    const prior = snapshots.get(base);
    const compatible = prior && recordsEqual(prior.scope, scope) && prior.element === selected;
    const inheritedStyles = cached?.scope.url === scope.url ? cached.styles : new Set();
    const inheritedTemplates = cached?.scope.url === scope.url ? cached.templates : new Set();
    const snapshot = namespace + ':' + ++sequence;
    snapshots.set(snapshot, {
      scope,
      data,
      element: selected,
      styles: new Set([...inheritedStyles, ...Object.keys(exportedStyles)]),
      templates: new Set([...inheritedTemplates, ...Object.keys(exportedTemplates)]),
    });
    if (snapshots.size > snapshotLimit) snapshots.delete(snapshots.keys().next().value);
    return {
      format: builderFormat,
      snapshot,
      state,
      ...scope,
      ...(compatible
        ? { base, changes: changesBetween(prior.data, data) }
        : {
            ...data,
            ...(base ? { baseUnavailable: prior ? 'scope-changed' : 'snapshot-expired' } : {}),
          }),
      styles: sharedStyles(exportedStyles, inheritedStyles),
      ...(cached?.scope.url === scope.url ? {} : { styleDefaults }),
      templates: Object.fromEntries(
        Object.entries(exportedTemplates).filter(([key]) => !inheritedTemplates.has(key)),
      ),
    };
  }

  globalThis.inspectPreviewRegion = (options = {}) => {
    const { selector, state, offset = 0, limit = 10, view } = options;
    if (typeof selector !== 'string' || typeof state !== 'string' || !state.trim())
      throw new Error('Pass an application region selector and a state label');
    if (
      !Number.isInteger(offset) ||
      offset < 0 ||
      !Number.isInteger(limit) ||
      limit < 1 ||
      limit > 20
    )
      throw new Error('Use a nonnegative offset and a limit between 1 and 20');
    const matches = document.querySelectorAll(selector);
    if (matches.length !== 1)
      throw new Error(`Expected one region for ${selector}, found ${matches.length}`);
    if (view === 'builder') return readBuilder(matches[0], { ...options, offset, limit });
    if (view !== undefined) throw new Error('Unknown Preview inspection view');
    const walk = [{ element: matches[0], parent: null, relation: 'region' }];
    for (let i = 0; i < walk.length; i++) {
      const { element } = walk[i];
      for (const child of element.children)
        walk.push({ element: child, parent: i, relation: 'light' });
      for (const child of element.shadowRoot?.children ?? [])
        walk.push({ element: child, parent: i, relation: 'open-shadow' });
    }
    const rows = walk.slice(offset, offset + limit).map(({ element, parent, relation }, i) => {
      const style = getComputedStyle(element);
      const { x, y, width, height } = element.getBoundingClientRect();
      const text =
        element.getAttribute('text') ??
        [...element.childNodes]
          .filter((node) => node.nodeType === 3)
          .map((node) => node.textContent)
          .join('')
          .trim();
      const stateAttributes = Object.fromEntries(
        [...element.attributes]
          .filter(
            ({ name }) =>
              name.startsWith('aria-') ||
              ['selected', 'checked', 'disabled', 'hidden', 'open', 'value'].includes(name),
          )
          .map(({ name, value }) => [name, value]),
      );
      return {
        ordinal: offset + i,
        parent,
        relation,
        tag: element.localName,
        id: element.id || null,
        slot: element.assignedSlot?.name ?? element.getAttribute('slot'),
        text,
        stateAttributes,
        openShadowRoot: Boolean(element.shadowRoot),
        display: Object.fromEntries(properties.map((name) => [name, style.getPropertyValue(name)])),
        boundsPx: { x, y, width, height },
        rendered: element.getClientRects().length > 0 && style.visibility === 'visible',
        ...(element.currentSrc ? { currentSrc: element.currentSrc } : {}),
      };
    });
    return {
      url: location.href,
      selector,
      state,
      viewportPx: { width: innerWidth, height: innerHeight },
      rows,
      nextOffset: offset + rows.length < walk.length ? offset + rows.length : null,
      limitations:
        'Current browser state only. Closed Shadow DOM is inaccessible. Bounds are not native size constraints.',
    };
  };
})();
