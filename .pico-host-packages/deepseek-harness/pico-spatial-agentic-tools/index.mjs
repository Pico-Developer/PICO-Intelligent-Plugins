import fs from 'node:fs/promises';
import { watchFile, unwatchFile } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as skillFilesystem from '@deepseek-ai/dsh-skill-filesystem';
import * as mcpClient from '@deepseek-ai/dsh-mcp-client';

export const name = "pico-spatial-agentic-tools";
const picoBundleGeneration = "2cd46a5b499838f00d47978d8b28bf130c173755c459addfaebff7ebd7e4b854";
export const inject = ['skills', 'tools'];
export async function apply(ctx) {
  ctx.plugin(skillFilesystem, {
    providerName: name,
    includeDefaultRoots: false,
    bundledSkillDir: fileURLToPath(new URL('./skills/', import.meta.url)),
    watch: false,
  });
  
  const prompt = ctx.get('systemPrompt');
  if (prompt) ctx.effect(() => prompt.section({ name: name + ':guidance', order: 900,
    text: 'For PICO work, read ' + fileURLToPath(new URL('./AGENTS.md', import.meta.url)) +
      '. Project-local instructions take precedence. Use the installed PICO Skills.' }));
  let document;
  try { document = JSON.parse(await fs.readFile(new URL('./.mcp.json', import.meta.url), 'utf8')); }
  catch (error) { if (error.code !== 'ENOENT') throw error; document = {}; }
  for (const [serverName, server] of Object.entries(document.mcpServers ?? {})) {
    const common = { serverName };
    if (server.command) {
      ctx.plugin(mcpClient, { ...common, transport: 'stdio', command: server.command,
        args: server.args ?? [], env: server.env ?? {}, cwd: server.cwd ?? '' });
    } else if (server.url) {
      ctx.plugin(mcpClient, { ...common, transport: 'streamable-http', url: server.url,
        headers: server.headers ?? {} });
    } else { throw new Error('Unsupported MCP configuration: ' + serverName); }
  }
  
  const profile = ctx.get('profileContext');
  if (profile) {
    const { execFile } = await import('node:child_process');
    const { promisify } = await import('node:util');
    const { randomUUID } = await import('node:crypto');
    const directory = path.join(profile.dir, '.pico-cli-runtime', name);
    const receipt = path.join(directory, process.pid + '-' + randomUUID() + '.json');
    let disposed = false;
    let pending = Promise.resolve();
    ctx.effect(() => () => {
      disposed = true;
      return pending.catch(() => {}).then(() => fs.rm(receipt, { force: true })).catch(() => {});
    });
    pending = (async () => {
    let processIdentity;
    try {
      if (process.platform === 'linux') {
        const stat = await fs.readFile('/proc/' + process.pid + '/stat', 'utf8');
        processIdentity = 'linux:' + stat.slice(stat.lastIndexOf(')') + 2).split(' ')[19];
      } else {
        const windows = process.platform === 'win32';
        const result = await promisify(execFile)(windows ? 'powershell.exe' : 'ps', windows
          ? ['-NoProfile', '-NonInteractive', '-Command', '(Get-Process -Id ' + process.pid + ' -ErrorAction Stop).StartTime.ToUniversalTime().Ticks']
          : ['-o', 'lstart=', '-p', String(process.pid)], { timeout: 10000, windowsHide: true });
        if (result.stdout.trim()) processIdentity = process.platform + ':' + result.stdout.trim();
      }
    } catch { /* An unavailable identity stays unverified rather than claiming activation. */ }
    if (disposed) return;
    const packageRoot = await fs.realpath(fileURLToPath(new URL('./', import.meta.url)));
    await fs.mkdir(directory, { recursive: true });
    if (disposed) return;
    await fs.writeFile(receipt, JSON.stringify({ protocol: 1, pid: process.pid, processIdentity, packageRoot, generation: picoBundleGeneration }));
    })();
    try { await pending; }
    catch { ctx.logger.warn('PICO bundle activation could not be recorded; runtime status remains unverified.'); }
  }

}
