/* Static component preflight used by the Preview region scanner. */
(() => {
  const segmentProps = [
    'options',
    'icons',
    'selected-index',
    'size',
    'disabled',
    'container-color',
    'item-container-color',
    'item-content-color',
    'selected-item-container-color',
    'selected-item-content-color',
  ];
  const labels = (value) =>
    String(value ?? '')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
  const validate = (tag, attrs) => {
    if (tag !== 'sui-segment-control') return [];
    const issues = [];
    const fail = (property, message) => issues.push({ property, message });
    if (Object.hasOwn(attrs, 'items'))
      fail('items', 'Unsupported items; use options for SegmentControl.');
    if (
      Object.hasOwn(attrs, 'options') &&
      (typeof attrs.options !== 'string' || !labels(attrs.options).length)
    )
      fail(
        'options',
        'SegmentControl options must be a comma-separated string containing at least one label.',
      );
    if (Object.hasOwn(attrs, 'selected-index')) {
      const raw = attrs['selected-index'];
      const index = Number(raw);
      if (
        !['number', 'string'].includes(typeof raw) ||
        String(raw).trim() === '' ||
        !Number.isInteger(index) ||
        index < 0
      )
        fail('selected-index', 'selected-index must be a nonnegative integer.');
      else if (Object.hasOwn(attrs, 'options') && index >= labels(attrs.options).length)
        fail('selected-index', 'selected-index must refer to an existing option.');
    }
    if (
      Object.hasOwn(attrs, 'size') &&
      !['small', 'regular', 'rich'].includes(String(attrs.size).toLowerCase())
    )
      fail('size', 'SegmentControl size must be small, regular or rich.');
    return issues;
  };
  globalThis.PicoPreviewComponents = { segmentProps, labels, validate };
})();
