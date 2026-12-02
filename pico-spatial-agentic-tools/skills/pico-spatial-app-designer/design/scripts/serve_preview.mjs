import { createServer } from 'node:http';
import { createReadStream, realpathSync } from 'node:fs';
import { readFile, realpath, stat } from 'node:fs/promises';
import { pipeline } from 'node:stream/promises';
import { randomUUID } from 'node:crypto';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';

const host = '127.0.0.1';
const stopPrefix = '/_pico-preview/stop/';
const contentTypes = {
  '.html': 'text/html; charset=utf-8',
  '.htm': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.gif': 'image/gif',
  '.ico': 'image/x-icon',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.ttf': 'font/ttf',
  '.glb': 'model/gltf-binary',
  '.gltf': 'model/gltf+json',
};
const inside = (root, file) => {
  const relative = path.relative(root, file);
  return relative !== '..' && !relative.startsWith(`..${path.sep}`) && !path.isAbsolute(relative);
};
const encodeSegment = (segment) =>
  encodeURIComponent(segment).replace(
    /[!'()*]/g,
    (c) => `%${c.charCodeAt(0).toString(16).toUpperCase()}`,
  );

/** One foreground, loopback-only server for a bounded Preview review. No browser is launched. */
export async function startPreviewServer({ root, preview, timeoutMs = 15 * 60 * 1000 }) {
  if (typeof root !== 'string' || typeof preview !== 'string' || !root.trim() || !preview.trim())
    throw new Error('Provide --root <project-directory> and --preview <project-relative-file>.');
  if (!Number.isInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > 60 * 60 * 1000)
    throw new Error('timeout-ms must be an integer from 1 to 3600000.');
  root = await realpath(path.resolve(root));
  if (!(await stat(root)).isDirectory()) throw new Error('Preview root must be a directory.');
  const entry = path.resolve(root, preview);
  if (!inside(root, entry) || !inside(root, await realpath(entry)))
    throw new Error('Preview must be contained inside the project root.');
  if (!(await stat(entry)).isFile()) throw new Error('Preview entry is not a regular file.');
  const expected = await readFile(entry);
  const stopPath = stopPrefix + randomUUID();
  let resolveClosed;
  const closed = new Promise((resolve) => {
    resolveClosed = resolve;
  });
  let closing = false;
  let expiryTimer;
  let forceTimer;
  const close = () => {
    if (closing) return closed;
    closing = true;
    clearTimeout(expiryTimer);
    server.close(() => {
      clearTimeout(forceTimer);
      resolveClosed();
    });
    server.closeIdleConnections();
    forceTimer = setTimeout(() => server.closeAllConnections(), 1000);
    forceTimer.unref();
    return closed;
  };
  const respond = (res, status, text) => {
    res.writeHead(status, {
      'Content-Type': 'text/plain; charset=utf-8',
      'Cache-Control': 'no-store',
    });
    res.end(text);
  };
  const handle = async (req, res) => {
    if (req.headers.host !== `${host}:${req.socket.localPort}`) {
      respond(res, 403, 'Unexpected Host');
      return;
    }
    let pathname;
    try {
      pathname = decodeURIComponent(new URL(req.url, `http://${host}`).pathname);
    } catch {
      respond(res, 400, 'Malformed URL');
      return;
    }
    if (pathname === stopPath) {
      if (req.method !== 'POST') {
        respond(res, 405, 'Use POST to stop this server');
        return;
      }
      res.writeHead(204);
      res.end();
      void close();
      return;
    }
    if (!['GET', 'HEAD'].includes(req.method)) {
      respond(res, 405, 'Use GET or HEAD');
      return;
    }
    try {
      const file = path.resolve(root, '.' + pathname);
      if (!inside(root, file) || !inside(root, await realpath(file))) {
        respond(res, 403, 'Outside project root');
        return;
      }
      const details = await stat(file);
      if (!details.isFile()) {
        respond(res, 404, 'Not a file');
        return;
      }
      res.writeHead(200, {
        'Content-Type':
          contentTypes[path.extname(file).toLowerCase()] ?? 'application/octet-stream',
        'Content-Length': details.size,
        'Cache-Control': 'no-store',
        'X-Content-Type-Options': 'nosniff',
      });
      if (req.method === 'HEAD') res.end();
      else await pipeline(createReadStream(file), res);
    } catch (error) {
      if (res.headersSent) res.destroy();
      else if (['ENOENT', 'ENOTDIR'].includes(error.code)) respond(res, 404, 'Not found');
      else if (['EACCES', 'EPERM'].includes(error.code)) respond(res, 403, 'Forbidden');
      else respond(res, 500, 'Unable to read project file');
    }
  };
  const server = createServer((req, res) => {
    void handle(req, res);
  });
  await new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, host, resolve);
  });
  const port = server.address().port;
  const origin = `http://${host}:${port}`;
  const relative = path.relative(root, entry).split(path.sep).map(encodeSegment).join('/');
  const url = `${origin}/${relative}`;
  try {
    const response = await fetch(url, { signal: AbortSignal.timeout(5000) });
    if (response.status !== 200 || !Buffer.from(await response.arrayBuffer()).equals(expected))
      throw new Error('Preview startup check failed: response must match the selected file.');
  } catch (error) {
    await close();
    throw error;
  }
  const expiresAt = new Date(Date.now() + timeoutMs).toISOString();
  expiryTimer = setTimeout(() => {
    void close();
  }, timeoutMs);
  return {
    url,
    port,
    root,
    preview: path.relative(root, entry),
    pid: process.pid,
    expiresAt,
    stopUrl: origin + stopPath,
    close,
    closed,
  };
}

async function main() {
  const { values, positionals } = parseArgs({
    options: {
      root: { type: 'string' },
      preview: { type: 'string' },
      'timeout-ms': { type: 'string' },
      stop: { type: 'string' },
    },
  });
  if (positionals.length)
    throw new Error('Use --root and --preview, or --stop <returned-stop-url>.');
  if (values.stop) {
    if (values.root || values.preview || values['timeout-ms'])
      throw new Error('--stop cannot be combined with startup options.');
    const url = new URL(values.stop);
    if (url.protocol !== 'http:' || url.hostname !== host || !url.pathname.startsWith(stopPrefix))
      throw new Error('Use the loopback stopUrl returned by this tool.');
    const response = await fetch(url, { method: 'POST', signal: AbortSignal.timeout(5000) });
    if (response.status !== 204) throw new Error(`Stop request failed: HTTP ${response.status}.`);
    console.log(JSON.stringify({ status: 'stop-requested' }));
    return;
  }
  const server = await startPreviewServer({
    root: values.root,
    preview: values.preview,
    ...(values['timeout-ms'] === undefined ? {} : { timeoutMs: Number(values['timeout-ms']) }),
  });
  const stop = () => {
    void server.close();
  };
  process.once('SIGINT', stop);
  process.once('SIGTERM', stop);
  const { close, closed, ...info } = server;
  try {
    console.log(`[Open Preview](${info.url})`);
    console.log(`Port: ${info.port}`);
    console.log(JSON.stringify({ status: 'ready', ...info }));
    await closed;
  } finally {
    process.removeListener('SIGINT', stop);
    process.removeListener('SIGTERM', stop);
    await close();
  }
}

function isMain() {
  if (!process.argv[1]) return false;
  const entry = path.resolve(process.argv[1]);
  if (import.meta.url === pathToFileURL(entry).href) return true;
  try {
    return import.meta.url === pathToFileURL(realpathSync(entry)).href;
  } catch {
    return false;
  }
}

if (isMain()) {
  main().catch((error) => {
    console.error(error.message);
    process.exitCode = 1;
  });
}
