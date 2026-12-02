export function verifyPreviewIndex(input: {
  projectRoot: string;
  preview: string;
  index: unknown;
  signal?: AbortSignal;
}): Promise<unknown>;
export function createPreviewIndex(input: {
  projectRoot: string;
  preview: string;
  handoff: string;
  signal?: AbortSignal;
}): Promise<unknown>;
