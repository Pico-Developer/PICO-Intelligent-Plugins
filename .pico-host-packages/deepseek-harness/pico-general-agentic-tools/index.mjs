import fs from 'node:fs/promises';
import { watchFile, unwatchFile } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as skillFilesystem from '@deepseek-ai/dsh-skill-filesystem';
import * as mcpClient from '@deepseek-ai/dsh-mcp-client';

export const name = "pico-general-agentic-tools";
const picoBundleGeneration = "0ca2e628fefcc7183488f51ff1a60b2a6d44e87c41f68c78618c5324666c416b";
export const inject = ['skills', 'tools'];
export async function apply(ctx) {
  ctx.plugin(skillFilesystem, {
    providerName: name,
    includeDefaultRoots: false,
    bundledSkillDir: fileURLToPath(new URL('./skills/', import.meta.url)),
    watch: false,
  });
  
  const providerName = name + '-project';
  const projectSkills = { name: providerName, inject: ['skills'], apply(ctx) {
  ctx.skills.registerProvider((control) => {
    const providers = new Map();
    const watched = new Map();
    function observe(file) {
      control.signal.throwIfAborted();
      if (watched.has(file)) return;
      if (watched.size >= 256) {
        const oldest = watched.keys().next().value;
        unwatchFile(oldest, watched.get(oldest));
        watched.delete(oldest);
        // No cached catalog may outlive the observations that made it complete.
        control.invalidate();
      }
      const changed = () => control.invalidate();
      watched.set(file, changed);
      watchFile(file, { persistent: false, interval: 500 }, changed);
    }
    async function rootOf(cwd) {
      if (!cwd) return;
      let root = path.resolve(cwd);
      while (true) {
        // Observe before reading, including absent files in an unconfigured app.
        observe(path.join(root, '.pico-env.json'));
        observe(path.join(root, '.git'));
        try {
          const state = JSON.parse(await fs.readFile(path.join(root, '.pico-env.json'), 'utf8'));
          if (state.agentHosts?.['deepseek-harness']) return root;
        } catch (error) { if (error.code !== 'ENOENT') return; }
        // Match the native provider's Git boundary: an outer PICO project must
        // never override Skills owned by an independent nested repository.
        try { await fs.lstat(path.join(root, '.git')); return; }
        catch (error) { if (error.code !== 'ENOENT') return; }
        if (path.dirname(root) === root) return;
        root = path.dirname(root);
      }
    }
    async function providerAt(root) {
      control.signal.throwIfAborted();
      if (providers.has(root)) return providers.get(root);
      if (providers.size >= 32) {
        const oldest = providers.keys().next().value;
        await providers.get(oldest).dispose();
        providers.delete(oldest);
        control.invalidate();
      }
      control.signal.throwIfAborted();
      const provider = new skillFilesystem.FileSystemSkillProvider(ctx, control, {
        providerName, includeDefaultRoots: false, customSkillDirs: [path.join(root, '.dsh', 'skills')],
      });
      providers.set(root, provider);
      return provider;
    }
    ctx.effect(() => async () => {
      for (const [file, changed] of watched) unwatchFile(file, changed);
      watched.clear();
      await Promise.all([...providers.values()].map((provider) => provider.dispose()));
      providers.clear();
    });
    return {
      name: providerName,
      async list(options) {
        const root = await rootOf(options.cwd);
        if (!root) return [];
        const provider = await providerAt(root);
        const observation = await provider.list(options);
        const candidates = Array.isArray(observation) ? observation : observation.candidates;
        const mapped = candidates.map((candidate) => ({ ...candidate, provider: providerName,
          rank: 50, locator: { root, candidate } }));
        return { candidates: mapped, complete: Array.isArray(observation) || observation.complete };
      },
      async get(candidate, options) {
        const provider = await providerAt(candidate.locator.root);
        const skill = await provider.get(candidate.locator.candidate, options);
        return skill ? { ...skill, provider: providerName } : undefined;
      },
    };
  });
  }};
  // Keep unscoped diagnostics and preset-free consumers available.
  ctx.plugin(projectSkills);
  // DSH resolves scopes before rank: a global project provider cannot override
  // a preset's ancestor-repository/user Skill. Bind at the Agent's own scope.
  ctx.inject(['agents'], async (owner) => {
    const fibers = new Map();
    const attach = (agent) => {
      if (!fibers.has(agent)) fibers.set(agent, agent.ctx.plugin(projectSkills));
      return fibers.get(agent);
    };
    owner.on('agent/created', async ({ agent }) => { await attach(agent); });
    owner.on('agent/disposed', ({ agent }) => { fibers.delete(agent); });
    owner.effect(() => async () => {
      await Promise.all([...fibers.values()].map((fiber) => fiber.dispose()));
      fibers.clear();
    });
    await Promise.all(owner.agents.list().map(attach));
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
