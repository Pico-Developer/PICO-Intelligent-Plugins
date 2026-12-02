export interface DesignHandoffIssue {
  level: 'error';
  code: string;
  path: string;
  message: string;
}

export interface PreviewElement {
  name: string;
  attrs: Record<string, string>;
  parent?: PreviewElement;
  index: number;
  text: string;
  content: Array<string | number>;
}

export function parsePreview(preview: string): PreviewElement[];
export function decodePreviewText(value: string): string;
export function checkPreviewAssetFiles(input: {
  assets: unknown[];
  projectRoot: string;
}): Promise<DesignHandoffIssue[]>;

export const segmentProps: string[];
export function validateComponentProps(
  tag: string,
  attrs: Record<string, unknown>,
): Array<{ property: string; message: string }>;
export function checkPreviewComponents(preview: string): DesignHandoffIssue[];
