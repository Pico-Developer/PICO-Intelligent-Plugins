// SPDX-License-Identifier: Apache-2.0
import { execFile } from 'node:child_process';
import { createHash, randomUUID } from 'node:crypto';
import { link, open, readFile, unlink } from 'node:fs/promises';
import { hostname } from 'node:os';
import path from 'node:path';
import { promisify } from 'node:util';

const probe = promisify(execFile);
const HOST = hostname();

async function processIdentity(pid) {
  try {
    if (process.platform === 'linux') {
      const stat = await readFile(`/proc/${pid}/stat`, 'utf8');
      const start = stat.slice(stat.lastIndexOf(')') + 2).split(' ')[19];
      return /^\d+$/.test(start || '') ? `linux:${start}` : null;
    }
    const windows = process.platform === 'win32';
    const { stdout } = await probe(
      windows ? 'powershell.exe' : 'ps',
      windows
        ? [
            '-NoProfile',
            '-NonInteractive',
            '-Command',
            `(Get-Process -Id ${pid} -ErrorAction Stop).StartTime.ToUniversalTime().Ticks`,
          ]
        : ['-o', 'lstart=', '-p', String(pid)],
      { timeout: 2000, windowsHide: true, env: { ...process.env, LC_ALL: 'C' } },
    );
    return stdout.trim() ? `${process.platform}:${stdout.trim()}` : null;
  } catch {
    return null; // Unavailable identity never authorizes reclaiming a live PID.
  }
}

async function readOwner(filename) {
  try {
    const source = await readFile(filename, 'utf8');
    try {
      const owner = JSON.parse(source);
      return owner?.schemaVersion === 1 &&
        Number.isSafeInteger(owner.pid) &&
        owner.pid > 0 &&
        typeof owner.host === 'string' &&
        /^[0-9a-f-]{36}$/.test(owner.token) &&
        (owner.processIdentity === null || typeof owner.processIdentity === 'string')
        ? owner
        : null;
    } catch {
      return null;
    }
  } catch (error) {
    if (error.code === 'ENOENT') return undefined;
    throw error;
  }
}

async function isOrphan(owner) {
  if (!owner || owner.host !== HOST) return false;
  try {
    process.kill(owner.pid, 0);
  } catch (error) {
    return error.code === 'ESRCH';
  }
  const current = owner.processIdentity && (await processIdentity(owner.pid));
  return Boolean(current && current !== owner.processIdentity);
}

function busy(unverified = false) {
  const error = new Error(
    'Session is in use by another stop/evaluate invocation; ' +
      (unverified
        ? 'lock ownership cannot be verified. Preserve the session; remove its lock only after independently confirming no invocation is active, then retry stop'
        : 'retry after it finishes'),
  );
  error.code = 'EEXIST';
  return error;
}

async function removeOwned(filename, token) {
  if ((await readOwner(filename))?.token === token) await unlink(filename);
}

async function claim(filename, owner, depth = 0) {
  if (depth > 8) throw busy(true);
  const candidate = path.join(path.dirname(filename), `.performance-lock-${randomUUID()}.tmp`);
  const guards = [];
  let acquired = false;
  try {
    // Publish an already complete file; a killed writer cannot leave an empty lock.
    const file = await open(candidate, 'wx', 0o600);
    try {
      await file.writeFile(`${JSON.stringify(owner)}\n`);
      await file.sync();
    } finally {
      await file.close();
    }
    for (let attempt = 0; attempt < 16; attempt++) {
      try {
        await link(candidate, filename);
        acquired = true;
        return () => removeOwned(filename, owner.token);
      } catch (error) {
        if (error.code !== 'EEXIST') throw error;
      }
      const previous = await readOwner(filename);
      if (previous === undefined) continue;
      if (!(await isOrphan(previous))) throw busy(!previous || previous.host !== HOST);
      // Hold the old generation's reclaim guard until its replacement is published.
      // A late contender must recheck the generation before unlinking anything.
      const key = createHash('sha256').update(filename).digest('hex').slice(0, 16);
      const guard = path.join(
        path.dirname(filename),
        `.performance-reclaim-${key}-${previous.token}.lock`,
      );
      guards.push(await claim(guard, owner, depth + 1));
      if ((await readOwner(filename))?.token === previous.token) await unlink(filename);
    }
    throw busy();
  } finally {
    try {
      for (const release of guards.reverse()) await release();
      await unlink(candidate);
    } catch (error) {
      if (acquired) await removeOwned(filename, owner.token);
      throw error;
    }
  }
}

export async function acquireSessionLock(filename) {
  return claim(path.resolve(filename), {
    schemaVersion: 1,
    host: HOST,
    pid: process.pid,
    processIdentity: await processIdentity(process.pid),
    token: randomUUID(),
  });
}
