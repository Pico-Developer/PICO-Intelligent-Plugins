#!/usr/bin/env node
// SPDX-License-Identifier: Apache-2.0
import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { mkdir, readFile, writeFile, rename, open } from 'node:fs/promises';
import { writeSync, realpathSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { discoverInputs } from './input-discovery.mjs';
import { acquireSessionLock } from './session-lock.mjs';

const TEMPLATE = new URL('../assets/performance-summary-template.md', import.meta.url);
const COMMANDS = ['run', 'start', 'stop', 'evaluate'];
const VALUES = [
  'package',
  'form',
  'build-type',
  'build-note',
  'device',
  'scenario',
  'timing-basis',
  'duration',
  'timeout',
  'output',
  'cli',
  'port',
  'session',
  'incomplete',
  'project',
  'manifest',
  'apk',
  'apkanalyzer',
  'aapt2',
  'form-timeout',
];
const BOOLEANS = ['cli-ready', 'foreground', 'runtime-form', 'help'];
const IO_TIMEOUT_MS = 20_000;
const HELP = `Usage: node performance-check.mjs <run|start|stop|evaluate> [options] [-- executable args...]

Capture inputs:
  --cli-ready             Caller confirms PICO CLI is usable (no environment preflight).
  --package ID            Actual application ID; optional if a selected source resolves it.
  --form XR|Spatial       Caller declaration; optional if explicit app metadata resolves it.
  --build-type TYPE       Actual tested build: release, debug or unknown (default: unknown).
  --build-note TEXT       Build evidence or reason Release was unavailable / Debug was selected.
  --project DIRECTORY     Selected current project; read literal application declarations.
  --manifest FILE         Selected decoded/merged AndroidManifest.xml.
  --apk FILE              Selected built APK; read its Manifest with an installed reader.
  --foreground            Select the running foreground app with app info and dumpsys.
  --runtime-form          Verify running/focus state and form from fresh PxrMetric.Pkg.
  --form-timeout SECONDS  Runtime form probe deadline (default: 5s), not FPS sampling time.
  --apkanalyzer FILE      Optional installed APK reader executable (or JS entry).
  --aapt2 FILE            Optional installed fallback APK reader executable (or JS entry).
  --device SERIAL         Optional only when exactly one target is online.
  --scenario TEXT         Prepared scene or authorized executable operation.
  --timing-basis TEXT     Why the chosen duration/boundaries cover that scenario.
  --duration SECONDS      run: scenario-specific observation duration, no default.
  -- executable args...   run: operation completion instead of --duration; no shell parsing.
  --timeout SECONDS       Optional run safety deadline; truncation is partial coverage.
  --output DIRECTORY      New artifact directory; default: <project-or-cwd>/performance-check/<branch>-<date>-<time>.
  --cli EXECUTABLE        PICO CLI executable or JS entry file (default: pico-cli).
  --port PORT             Optional daemon port, preserved for stop.

Handoff / replay:
  start                   Capture until caller invokes stop; caller owns cleanup/deadline.
  stop --session FILE     Stop the persisted session and evaluate; no repeated inputs.
  --incomplete REASON     stop: mark failed/interrupted/truncated scenario coverage.
  evaluate --session FILE Re-evaluate the same finalized report; does not collect data.

Artifacts: live.json (original), summary.md (human), session.json (context + result).
Scenario commands additionally write scenario.log. Capture start prints the session path.
All outcomes are advisory, exit 0. Missing inputs are reported together, never prompted.
Windows: use --cli with the installed JS entry file when the launcher is a .cmd/.bat file.
`;

function parse(argv) {
  const options = {};
  const errors = [];
  let command = argv[0];
  if (command === '--help' || command === '-h') return { options: { help: true }, errors: [] };
  if (!COMMANDS.includes(command)) errors.push('Command must be run, start, stop or evaluate');
  const scenarioArgv = [];
  for (let i = 1; i < argv.length; i++) {
    const token = argv[i];
    if (token === '--') {
      scenarioArgv.push(...argv.slice(i + 1));
      break;
    }
    const match = /^--([^=]+)(?:=(.*))?$/.exec(token);
    if (!match || ![...VALUES, ...BOOLEANS].includes(match[1])) {
      errors.push(`Unknown argument: ${token}`);
      continue;
    }
    const key = match[1];
    if (key in options) errors.push(`Conflicting repeated input: --${key}`);
    if (BOOLEANS.includes(key)) {
      if (match[2] !== undefined) errors.push(`--${key} does not take a value`);
      options[key] = true;
    } else {
      const value = match[2] ?? (argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : '');
      options[key] = value;
      if (!value.trim()) errors.push(`Missing value: --${key}`);
    }
  }
  return { command, options, scenarioArgv, errors };
}

function validate({ command, options: o, scenarioArgv, errors }, resolved = true) {
  if (command === 'stop' || command === 'evaluate') {
    if (!o.session) errors.push('Missing --session');
    for (const key of Object.keys(o)) {
      if (!['session', 'incomplete', 'help'].includes(key))
        errors.push(`--${key} is not accepted by ${command}; reuse session context`);
    }
    if (command === 'evaluate' && o.incomplete)
      errors.push('--incomplete is only accepted by stop');
    if (scenarioArgv.length) errors.push(`${command} does not accept a scenario command`);
    return errors;
  }
  for (const key of [...(resolved ? ['package', 'form'] : []), 'scenario', 'timing-basis']) {
    if (!o[key]) errors.push(`Missing --${key}`);
  }
  if (!o['cli-ready']) errors.push('Missing --cli-ready (caller-established CLI usability)');
  if (o.form && !['XR', 'Spatial'].includes(o.form)) errors.push('--form must be XR or Spatial');
  if (o['build-type'] && !['release', 'debug', 'unknown'].includes(o['build-type']))
    errors.push('--build-type must be release, debug or unknown');
  if (o.package && !/^[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+$/.test(o.package))
    errors.push('--package must be the actual application ID, not none');
  for (const key of ['duration', 'timeout', 'port', 'form-timeout']) {
    if (key in o && (!Number.isFinite(Number(o[key])) || Number(o[key]) <= 0))
      errors.push(`--${key} must be a positive number`);
  }
  if (o.port && (!Number.isInteger(Number(o.port)) || Number(o.port) > 65535))
    errors.push('--port must be an integer from 1 to 65535');
  for (const key of ['duration', 'timeout', 'form-timeout']) {
    if (Number(o[key]) * 1000 > 2_147_483_647)
      errors.push(`--${key} exceeds Node's supported timer interval`);
  }
  if (command === 'run' && Number(Boolean(o.duration)) + Number(scenarioArgv.length > 0) !== 1)
    errors.push('run needs exactly one sampling boundary: --duration or -- executable args...');
  if (command === 'start' && (o.duration || o.timeout || scenarioArgv.length))
    errors.push('start uses external completion; the caller owns its deadline and stop');
  if (o.session || o.incomplete)
    errors.push('--session/--incomplete are only accepted by stop/evaluate');
  return errors;
}

function normalizeBuild(build) {
  return {
    type: ['release', 'debug', 'unknown'].includes(build?.type) ? build.type : 'unknown',
    note: build?.note || null,
  };
}

function buildLimitations(build) {
  const notes = [];
  if (build.type === 'debug')
    notes.push(
      'Debug build measured; debugging overhead may affect FPS and does not establish Release performance',
    );
  if (build.type === 'unknown')
    notes.push('Build type unverified; this check does not establish Release performance');
  if (build.note) notes.push(`Build note: ${build.note}`);
  return notes;
}

function initial(o = {}) {
  const build = normalizeBuild({ type: o['build-type'], note: o['build-note'] });
  return {
    schemaVersion: 1,
    application: { package: o.package || null, form: o.form || null, build },
    scenario: {
      description: o.scenario || null,
      timingBasis: o['timing-basis'] || null,
      plannedSeconds: o.duration ? Number(o.duration) : null,
      timeoutSeconds: o.timeout ? Number(o.timeout) : null,
    },
    device: { id: o.device || null, type: 'unknown', evidence: null },
    cli: o.cli || 'pico-cli',
    port: o.port ? Number(o.port) : null,
    state: 'not-started',
    collection: 'NOT_RUN',
    limitations: buildLimitations(build),
    artifacts: { session: null, summary: null, report: null },
    result: {
      status: 'SKIPPED',
      metrics: {},
      coverage: { complete: false, notes: ['Not sampled'] },
    },
  };
}

async function save(s) {
  if (!s.artifacts.session) return;
  const temporary = `${s.artifacts.session}.${randomUUID()}.tmp`;
  await writeFile(temporary, `${JSON.stringify(s, null, 2)}\n`);
  await rename(temporary, s.artifacts.session);
}

async function createDefaultOutput(project) {
  const root = path.resolve(project || '.');
  let branch = 'no-branch';
  try {
    const current = await execute('git', ['-C', root, 'branch', '--show-current'], {
      timeoutMs: 3000,
    });
    branch = current.trim() || branch;
  } catch {
    // Git absence, detached HEAD or unavailable metadata must not block the advisory.
  }
  branch =
    branch
      .replace(/[^A-Za-z0-9._-]+/g, '-')
      .replace(/^[.-]+|[.-]+$/g, '')
      .slice(0, 80) || 'no-branch';
  const now = new Date();
  const pad = (value) => String(value).padStart(2, '0');
  const date = `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}`;
  const time = `${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`;
  const parent = path.join(root, 'performance-check');
  await mkdir(parent, { recursive: true });
  const name = `${branch}-${date}-${time}`;
  for (let sequence = 1; ; sequence++) {
    const directory = path.join(parent, sequence === 1 ? name : `${name}-${sequence}`);
    try {
      await mkdir(directory, { recursive: false });
      return directory;
    } catch (error) {
      if (error.code !== 'EEXIST') throw error;
    }
  }
}

async function prepare(s, output, project) {
  const directory = output ? path.resolve(output) : await createDefaultOutput(project);
  // Explicit output must also be new: never mix evidence or overwrite a prior check.
  if (output) await mkdir(directory, { recursive: false });
  s.artifacts = {
    session: path.join(directory, 'session.json'),
    summary: path.join(directory, 'summary.md'),
    report: path.join(directory, 'live.json'),
  };
  await save(s);
}

function cliInvocation(executable) {
  if (/\.(?:mjs|cjs|js)$/i.test(executable))
    return { executable: process.execPath, prefix: [path.resolve(executable)] };
  if (/\.(?:cmd|bat)$/i.test(executable))
    throw new Error('Use --cli with the installed Node JS entry file for a Windows launcher');
  return { executable, prefix: [] };
}

// Child stdout/envelopes never reach the human summary. Scenario output is saved separately.
async function execute(
  executable,
  args,
  { timeoutMs = IO_TIMEOUT_MS, signal, logPath, group = false, observeMs, onStdout } = {},
) {
  const log = logPath ? await open(logPath, 'a') : null;
  try {
    return await new Promise((resolve, reject) => {
      let stdout = '';
      let stderr = '';
      let reason = null;
      let killTimer;
      let timer;
      let observationTimer;
      const child = spawn(executable, args, {
        shell: false,
        windowsHide: true,
        detached: group && process.platform !== 'win32',
        stdio: ['ignore', 'pipe', 'pipe'],
      });
      const kill = () => {
        if (child.exitCode !== null || child.signalCode !== null) return;
        try {
          if (group && process.platform !== 'win32' && child.pid)
            process.kill(-child.pid, 'SIGTERM');
          else child.kill('SIGTERM');
        } catch {
          /* Process already exited. */
        }
        killTimer ??= setTimeout(() => {
          try {
            if (group && process.platform !== 'win32' && child.pid)
              process.kill(-child.pid, 'SIGKILL');
            else child.kill('SIGKILL');
          } catch {
            /* Process already exited. */
          }
        }, 1000);
      };
      const abort = () => {
        reason = 'cancelled';
        kill();
      };
      const consume = (key, chunk) => {
        if (key === 'stdout' && onStdout) {
          try {
            onStdout(chunk.toString());
          } catch {
            reason = 'observation parser failed';
            kill();
          }
        }
        if (log) {
          // Use the descriptor directly so close below waits for all writes.
          if (key === 'stdout') stdout = (stdout + chunk).slice(-4096);
          else stderr = (stderr + chunk).slice(-4096);
          try {
            writeSync(log.fd, chunk);
          } catch {
            reason = 'log write failed';
            kill();
          }
        } else if (key === 'stdout') stdout = (stdout + chunk).slice(-1_048_576);
        else stderr = (stderr + chunk).slice(-4096);
      };
      child.stdout.on('data', (chunk) => consume('stdout', chunk));
      child.stderr.on('data', (chunk) => consume('stderr', chunk));
      const cleanup = () => {
        clearTimeout(timer);
        clearTimeout(killTimer);
        clearTimeout(observationTimer);
        signal?.removeEventListener('abort', abort);
      };
      child.once('error', (error) => {
        cleanup();
        reject(error);
      });
      child.once('close', (code, killedBy) => {
        cleanup();
        if (reason === 'observation complete') resolve(stdout);
        else if (reason) reject(new Error(`Command ${reason}`));
        else if (code !== 0)
          reject(
            new Error(
              `Command failed (exit ${code ?? killedBy}); ${logPath ? `see ${logPath}` : stderr.trim() || 'no stderr'}`,
            ),
          );
        else resolve(stdout);
      });
      if (timeoutMs)
        timer = setTimeout(() => {
          reason = 'timed out';
          kill();
        }, timeoutMs);
      if (observeMs)
        observationTimer = setTimeout(() => {
          // Bounded log following is complete when its observation deadline is reached.
          // Cancellation and command failures remain errors, unlike this intentional stop.
          if (reason) return;
          reason = 'observation complete';
          kill();
        }, observeMs);
      signal?.addEventListener('abort', abort, { once: true });
      if (signal?.aborted) abort();
    });
  } finally {
    await log?.close();
  }
}

async function cli(s, args) {
  const output = await rawCli(s, args);
  let json;
  try {
    json = JSON.parse(output);
  } catch {
    throw new Error('PICO CLI returned invalid JSON; response not shown in human output');
  }
  if (json.success === false)
    throw new Error(
      `PICO CLI failed: ${typeof json.error === 'string' ? json.error : 'unsuccessful response'}`,
    );
  if (args[0] === 'device' && json.tool_status) {
    if (json.tool_status !== 'SUCCESS') throw new Error(json.summary ?? 'Device query failed');
    return json.data;
  }
  return json;
}

async function rawCli(s, args, signal, options = {}) {
  const invocation = cliInvocation(s.cli);
  return execute(invocation.executable, [...invocation.prefix, ...args], { ...options, signal });
}

async function selectDevice(s) {
  const listing = await cli(s, ['device', 'list', '--format', 'json']);
  if (!Array.isArray(listing.devices)) throw new Error('Device list has no devices array');
  const online = listing.devices.filter((d) => d.state === 'device');
  const selected = s.device.id
    ? online.find((d) => d.id === s.device.id)
    : online.length === 1
      ? online[0]
      : null;
  if (!selected)
    throw new Error(
      s.device.id
        ? `Selected device ${s.device.id} is not online`
        : `Device target unresolved: ${online.length} online targets; supply --device`,
    );
  s.device.id = selected.id;
  s.device.evidence = { listing: selected };
  if (selected.type === 'emulator') {
    s.device.type = 'emulator';
    throw new Error('Emulator performance measurement is inapplicable');
  }
  const info = await cli(s, ['device', 'info', '--device', selected.id, '--format', 'json']);
  const props = await cli(s, ['device', 'props', '--device', selected.id, '--format', 'json']);
  s.device.evidence = { listing: selected, info, props };
  if (
    info.id !== selected.id ||
    info.state !== 'device' ||
    props.deviceId !== selected.id ||
    !Array.isArray(props.props)
  )
    throw new Error('Device evidence does not match the selected target');
  const values = Object.fromEntries(props.props.map((p) => [p.key, p.value]));
  const emulator =
    ['ro.boot.qemu', 'ro.kernel.qemu'].some((key) => String(values[key]) === '1') ||
    /(?:emulator|android sdk built for|goldfish|ranchu|^sdk[_-])/i.test(
      [info.model, info.product, info.device].join(' '),
    );
  const identity = [
    info.model,
    info.product,
    values['ro.product.model'],
    values['ro.product.brand'],
    values['ro.product.manufacturer'],
    values['ro.product.name'],
  ];
  const pico = identity.some((value) => /(?:^|[^a-z])pico(?:$|[^a-z])/i.test(String(value || '')));
  s.device.type = emulator ? 'emulator' : pico ? 'real-pico' : 'unknown';
  if (s.device.type !== 'real-pico')
    throw new Error(
      emulator
        ? 'Conflicting emulator evidence; performance measurement is inapplicable'
        : 'Hardware evidence does not identify a real PICO headset',
    );
}

function perfArgs(s, operation, id) {
  return [
    'perf',
    '--envelope',
    'live',
    operation,
    ...(id ? [id] : []),
    ...(operation === 'start'
      ? [
          '--package',
          s.application.form === 'XR' ? 'none' : s.application.package,
          '--device',
          s.device.id,
          '--output',
          s.artifacts.report,
        ]
      : []),
    ...(s.port ? ['--port', String(s.port)] : []),
  ];
}

async function start(s) {
  s.state = 'starting';
  s.collection = 'FAIL';
  await save(s);
  const response = await cli(s, perfArgs(s, 'start'));
  const data = response.data;
  if (!data || typeof data.liveSessionId !== 'string' || !data.liveSessionId)
    throw new Error(
      'Start response has no session ID; start outcome is uncertain; do not retry start',
    );
  s.liveSessionId = data.liveSessionId;
  s.captureStartedAt = data.startedAt;
  s.captureInfo = data;
  s.state = 'capturing';
  await save(s); // Persist identity before any scenario operation or handoff.
  if (
    data.device !== s.device.id ||
    data.package !== (s.application.form === 'XR' ? '' : s.application.package) ||
    data.status !== 'running' ||
    path.resolve(data.output || '') !== s.artifacts.report
  )
    throw new Error('Start response does not match the requested active capture');
  s.collection = 'SUCCESS';
}

async function stop(s) {
  s.state = 'stopping';
  try {
    await save(s);
  } catch (error) {
    s.limitations.push(`Could not persist stopping state: ${error.message}`);
  }
  try {
    const response = await cli(s, perfArgs(s, 'stop', s.liveSessionId));
    const data = response.data;
    if (
      !data ||
      data.liveSessionId !== s.liveSessionId ||
      !['stopped', 'failed'].includes(data.status)
    )
      throw new Error('Stop response does not confirm the same terminal session');
    s.captureInfo = data;
    s.captureStoppedAt = data.stoppedAt;
    s.state = 'stopped';
    s.collection = data.error || data.status === 'failed' ? 'FAIL' : 'SUCCESS';
    if (data.error) s.limitations.push(`Collection error: ${data.error}`);
    if (data.reportPath) s.artifacts.report = path.resolve(data.reportPath);
  } catch (error) {
    s.state = 'stop-failed';
    s.collection = 'FAIL';
    s.limitations.push(
      `Stop failed: ${error.message}; retain session ${s.liveSessionId} and retry stop, not start`,
    );
  }
  try {
    await save(s);
  } catch (error) {
    s.limitations.push(`Could not persist stopped state: ${error.message}`);
  }
}

const numeric = (value) => typeof value === 'number' && Number.isFinite(value) && value >= 0;

export function evaluateReport(report, s) {
  const notes = [];
  const metrics = {};
  const required =
    s.application.form === 'XR'
      ? [['Runtime', 'sysFps']]
      : [
          ['App', 'appFps'],
          ['Runtime', 'sysFps'],
        ];
  const lower = s.application.form === 'XR' ? 72 : 85;
  if (s.device.type !== 'real-pico' || !['XR', 'Spatial'].includes(s.application.form))
    return {
      status: 'SKIPPED',
      metrics,
      coverage: {
        complete: false,
        notes: ['Missing eligible device or explicit application form'],
      },
    };
  const expectedPackage = s.application.form === 'XR' ? ['', 'none'] : [s.application.package];
  if (!expectedPackage.includes(report.metadata?.package))
    return {
      status: 'SKIPPED',
      metrics,
      coverage: { complete: false, notes: ['Report package does not match capture context'] },
    };
  const reportPrefix = `${report.metadata.package}_${Date.parse(s.captureStartedAt)}_`;
  if (!report.metadata?.report_id?.startsWith(reportPrefix))
    return {
      status: 'SKIPPED',
      metrics,
      coverage: { complete: false, notes: ['Report identity does not match this capture start'] },
    };
  if (!Array.isArray(report.rawData))
    return {
      status: 'SKIPPED',
      metrics,
      coverage: { complete: false, notes: ['Report has no rawData array'] },
    };
  const rows = report.rawData;
  const heartbeatMs = report.metadata?.timeAlignment?.heartbeatMs;
  const cadence = numeric(heartbeatMs) && heartbeatMs > 0 ? heartbeatMs : 1000;
  if (cadence !== heartbeatMs)
    notes.push('Heartbeat metadata unavailable; coverage cannot be established');
  const validTimes = [...new Set(rows.filter((r) => numeric(r?.timeMs)).map((r) => r.timeMs))].sort(
    (a, b) => a - b,
  );
  const first = validTimes[0];
  const last = validTimes.at(-1);
  const observedSeconds = validTimes.length ? (last - first) / 1000 : null;
  const elapsedMs = Date.parse(s.captureStoppedAt) - Date.parse(s.captureStartedAt);
  if (!Number.isFinite(elapsedMs) || elapsedMs < 0)
    notes.push('Capture start/stop timing unavailable');
  else if (!validTimes.length || last - first + cadence < elapsedMs - 2 * cadence)
    notes.push('Sampling span does not cover the capture interval (two heartbeat tolerance)');
  if (report.metadata?.totalSamples !== rows.length)
    notes.push('Report sample count does not match rawData');
  if (s.scenario.incomplete) notes.push(`Partial scenario: ${s.scenario.incomplete}`);
  if (s.scenario.completed !== true) notes.push('Scenario completion not confirmed');
  if (s.collection !== 'SUCCESS' || s.state !== 'stopped')
    notes.push('Collection not confirmed complete');
  for (const [name, key] of required) {
    const exclusions = { filled: 0, missingOrInvalid: 0, invalidTime: 0, duplicateTime: 0 };
    const samples = [];
    const seen = new Set();
    for (const row of rows) {
      if (!numeric(row?.timeMs)) {
        exclusions.invalidTime++;
        continue;
      }
      if (Array.isArray(row.filledFields) && row.filledFields.includes(key)) {
        exclusions.filled++;
        continue;
      }
      if (
        !numeric(row[key]) ||
        (row.filledFields !== undefined && !Array.isArray(row.filledFields))
      ) {
        exclusions.missingOrInvalid++;
        continue;
      }
      if (seen.has(row.timeMs)) {
        exclusions.duplicateTime++;
        continue;
      }
      seen.add(row.timeMs);
      samples.push({ timeMs: row.timeMs, fps: row[key] });
    }
    samples.sort((a, b) => a.timeMs - b.timeMs);
    const averageFps = samples.length
      ? samples.reduce((sum, row) => sum + row.fps / samples.length, 0)
      : null;
    const status =
      averageFps === null
        ? 'SKIPPED'
        : averageFps < 60
          ? 'CRITICAL'
          : averageFps < lower
            ? 'WARN'
            : 'OK';
    let maxGapMs = 0;
    for (let i = 1; i < samples.length; i++)
      maxGapMs = Math.max(maxGapMs, samples[i].timeMs - samples[i - 1].timeMs);
    if (!samples.length) notes.push(`${name}: no fresh valid samples`);
    else if (
      maxGapMs > 2 * cadence ||
      samples[0].timeMs - first > 2 * cadence ||
      last - samples.at(-1).timeMs > 2 * cadence
    )
      notes.push(`${name}: significant gap or missing capture boundary (over two heartbeats)`);
    if (exclusions.invalidTime || exclusions.duplicateTime)
      notes.push(`${name}: invalid/duplicate timestamps limit coverage`);
    if (averageFps > 90)
      notes.push(`${name}: above expected 90 FPS range; check refresh-rate/source context`);
    metrics[name] = {
      source: key,
      averageFps,
      status,
      lowerBoundFps: lower,
      validSamples: samples.length,
      exclusions,
      maxGapMs,
    };
  }
  const partialNotes = notes.filter((note) => !note.includes('above expected'));
  const complete = partialNotes.length === 0;
  const statuses = Object.values(metrics).map((m) => m.status);
  const status = statuses.includes('CRITICAL')
    ? 'CRITICAL'
    : statuses.includes('WARN')
      ? 'WARN'
      : complete
        ? 'OK'
        : 'SKIPPED';
  return {
    status,
    metrics,
    coverage: {
      complete,
      observedSeconds,
      sourceFirstTimeMs: first ?? null,
      sourceLastTimeMs: last ?? null,
      cadenceMs: cadence,
      elapsedSeconds: Number.isFinite(elapsedMs) ? elapsedMs / 1000 : null,
      notes,
    },
  };
}

async function evaluate(s) {
  if (!['stopped', 'stop-failed'].includes(s.state)) {
    s.result = {
      status: 'SKIPPED',
      metrics: {},
      coverage: {
        complete: false,
        notes: ['No confirmed finalized capture; stop the same session first'],
      },
    };
    return;
  }
  try {
    const report = JSON.parse(await readFile(s.artifacts.report, 'utf8'));
    s.reportFinalized = true;
    s.result = evaluateReport(report, s);
  } catch (error) {
    s.collection = 'FAIL';
    s.result = {
      status: 'SKIPPED',
      metrics: {},
      coverage: { complete: false, notes: [`Finalized report unavailable: ${error.message}`] },
    };
  }
}

const text = (value) => String(value ?? 'Not provided').replace(/[\r\n]+/g, ' ');

async function render(s) {
  const { metrics, coverage, status } = s.result;
  const names =
    s.application.form === 'XR'
      ? ['Runtime']
      : s.application.form === 'Spatial'
        ? ['App', 'Runtime']
        : [];
  const fps = names.length
    ? names
        .map((name) => {
          const m = metrics[name];
          return `  ${name} average FPS: ${m?.averageFps != null ? `${m.averageFps.toFixed(1)} FPS — ${m.status}${['WARN', 'CRITICAL'].includes(m.status) ? ` (lower bound ${m.lowerBoundFps} FPS)` : ''}` : 'N/A — SKIPPED (no evaluated fresh samples)'}`;
        })
        .join('\n')
    : '  FPS: Not evaluated (application form not provided).';
  const warnings = Object.entries(metrics)
    .filter(([, m]) => m.status === status)
    .map(([name]) => name)
    .join(' and ');
  const analysisGuidance =
    'If applicable and available, use spatial-app-performance-workflow for further analysis. ' +
    "Carry this session's package, device, build, scenario and report paths; Trace capture may be needed to determine the root cause.";
  const recommendations = {
    CRITICAL: `Immediate performance diagnosis and optimization recommended for ${warnings} (average below 60 FPS). ${analysisGuidance}`,
    WARN: `Investigate ${warnings} average FPS below the applicable lower bound. ${analysisGuidance}`,
    OK: 'No low-FPS warning triggered for the covered scenario.',
    SKIPPED:
      s.state === 'capturing'
        ? 'Capture active; hand off the session path and stop at scenario completion.'
        : 'Optional check incomplete; resolve the listed inputs/evidence when available and continue delivery.',
  };
  const counts = names
    .filter((name) => metrics[name])
    .map((name) => {
      const m = metrics[name];
      return `${name}: ${m.validSamples} fresh; excluded filled=${m.exclusions.filled}, missing/invalid=${m.exclusions.missingOrInvalid}, invalid time=${m.exclusions.invalidTime}, duplicate time=${m.exclusions.duplicateTime}; max gap ${(m.maxGapMs / 1000).toFixed(1)}s`;
    });
  const observed =
    coverage.observedSeconds != null
      ? `source span +0.0s–+${coverage.observedSeconds.toFixed(1)}s`
      : s.state === 'capturing'
        ? 'Capture active; duration not yet observed'
        : 'Not sampled';
  const window = `${observed}${coverage.elapsedSeconds != null ? `; capture elapsed ${coverage.elapsedSeconds.toFixed(1)}s` : ''}${s.scenario.plannedSeconds ? `; planned ${s.scenario.plannedSeconds}s` : ''}; basis: ${text(s.scenario.timingBasis)}`;
  const fields = {
    status,
    application_package: text(s.application.package),
    application_build: { release: 'Release', debug: 'Debug', unknown: 'Unknown (not verified)' }[
      normalizeBuild(s.application.build).type
    ],
    device_description: `${s.device.type === 'real-pico' ? 'Real PICO headset' : s.device.type === 'emulator' ? 'Emulator' : 'Unknown'} (${text(s.device.id)})`,
    application_form: s.application.evidence?.some((e) => e.status === 'ANOMALY')
      ? `ANOMALY${s.application.form ? ` (declared ${text(s.application.form)})` : ''}`
      : text(s.application.form),
    scenario: text(s.scenario.description),
    collection_status: s.collection,
    sampling_window: text(window),
    fps_lines: fps,
    data_coverage: counts.length
      ? `${coverage.complete ? 'Complete' : 'Partial'}; ${counts.join('; ')}`
      : 'Not sampled',
    limitations:
      [...s.limitations, ...(coverage.notes || [])].map(text).join('; ') || 'None observed',
    recommendation: recommendations[status],
    report_path: s.reportFinalized ? s.artifacts.report : 'N/A (not finalized)',
    session_path: s.artifacts.session || 'N/A (not created)',
  };
  const source = await readFile(TEMPLATE, 'utf8');
  const block = /```text\n(Status:[\s\S]*?)\n```/.exec(source)?.[1];
  if (!block) throw new Error('Bundled summary template is unavailable');
  const summary = block.replace(/\{\{(\w+)\}\}/g, (_, key) => fields[key] ?? 'Unavailable');
  return summary;
}

async function loadSession(filename) {
  const resolved = path.resolve(filename);
  const s = JSON.parse(await readFile(resolved, 'utf8'));
  if (
    s.schemaVersion !== 1 ||
    s.artifacts?.session !== resolved ||
    !s.application ||
    !s.scenario ||
    !s.device ||
    !Array.isArray(s.limitations) ||
    !s.result ||
    typeof s.cli !== 'string'
  )
    throw new Error('Invalid performance-check session artifact');
  s.application.build = normalizeBuild(s.application.build);
  s.limitations = [...new Set([...s.limitations, ...buildLimitations(s.application.build)])];
  return s;
}

function waitDuration(ms, signal) {
  return new Promise((resolve, reject) => {
    const abort = () => {
      clearTimeout(timer);
      reject(new Error('Scenario cancelled'));
    };
    const timer = setTimeout(() => {
      signal.removeEventListener('abort', abort);
      resolve();
    }, ms);
    signal.addEventListener('abort', abort, { once: true });
    if (signal.aborted) abort();
  });
}

async function main(argv) {
  const parsed = parse(argv);
  if (parsed.options.help) {
    process.stdout.write(HELP);
    return;
  }
  const errors = validate(parsed, false);
  let s = initial(parsed.options);
  const controller = new AbortController();
  const cancel = () => controller.abort();
  process.on('SIGINT', cancel);
  process.on('SIGTERM', cancel);
  let lock;
  let lockPath;
  let deviceSelected = false;
  const ensureDevice = async () => {
    if (deviceSelected) return;
    await selectDevice(s);
    deviceSelected = true;
  };
  try {
    if (['run', 'start'].includes(parsed.command)) {
      // Resolve authorized sources before reporting all remaining essentials together.
      // Malformed input is never permission to inspect a target.
      if (
        !errors.some((error) => !error.startsWith('Missing ') && !error.startsWith('run needs '))
      ) {
        errors.push(
          ...(await discoverInputs(s, parsed.options, {
            execute: (executable, args) => {
              const invocation = cliInvocation(executable);
              return execute(invocation.executable, [...invocation.prefix, ...args], {
                signal: controller.signal,
              });
            },
            rawCli: (args, options) => rawCli(s, args, controller.signal, options),
            jsonCli: (args) => cli(s, args),
            ensureDevice,
            signal: controller.signal,
          })),
        );
      }
      for (const key of ['package', 'form'])
        if (!parsed.options[key])
          errors.push(`Missing --${key} (unresolved from selected sources)`);
    }
    if (errors.length) {
      s.limitations.push(...errors);
      if (!parsed.options.session) await prepare(s, parsed.options.output, parsed.options.project);
    } else if (['stop', 'evaluate'].includes(parsed.command)) {
      lockPath = `${path.resolve(parsed.options.session)}.lock`;
      lock = await acquireSessionLock(lockPath);
      // Read persisted state only after ownership, including an interrupted stop's state.
      s = await loadSession(parsed.options.session);
      if (parsed.options.incomplete) s.scenario.incomplete = parsed.options.incomplete;
      if (parsed.command === 'stop' && s.state !== 'stopped') {
        if (!s.liveSessionId)
          throw new Error(
            'Session has no capture ID; start outcome may be uncertain; do not duplicate start',
          );
        if (s.scenario.boundary === 'external-completion')
          s.scenario.completed = !s.scenario.incomplete;
        await stop(s);
      }
      await evaluate(s);
    } else {
      await prepare(s, parsed.options.output, parsed.options.project);
      s.scenario.boundary =
        parsed.command === 'start'
          ? 'external-completion'
          : parsed.scenarioArgv.length
            ? 'command-completion'
            : 'observation-duration';
      await ensureDevice();
      if (controller.signal.aborted) throw new Error('Cancelled before capture');
      try {
        await start(s);
        if (parsed.command === 'run') {
          s.scenario.startedAt = new Date().toISOString();
          const timeoutMs = s.scenario.timeoutSeconds ? s.scenario.timeoutSeconds * 1000 : 0;
          try {
            if (parsed.scenarioArgv.length) {
              s.scenario.argv = parsed.scenarioArgv;
              s.artifacts.scenarioLog = path.join(
                path.dirname(s.artifacts.session),
                'scenario.log',
              );
              await save(s);
              await execute(parsed.scenarioArgv[0], parsed.scenarioArgv.slice(1), {
                timeoutMs,
                signal: controller.signal,
                logPath: s.artifacts.scenarioLog,
                group: true,
              });
            } else {
              const plannedMs = s.scenario.plannedSeconds * 1000;
              await waitDuration(Math.min(plannedMs, timeoutMs || plannedMs), controller.signal);
              if (timeoutMs && timeoutMs < plannedMs)
                throw new Error('Safety deadline truncated the planned observation');
            }
            s.scenario.completed = true;
          } catch (error) {
            s.scenario.completed = false;
            s.scenario.incomplete = error.message;
          } finally {
            s.scenario.endedAt = new Date().toISOString();
          }
        }
      } catch (error) {
        s.scenario.incomplete = `Capture setup failed: ${error.message}`;
        throw error;
      } finally {
        if (
          s.liveSessionId &&
          (parsed.command === 'run' || s.collection !== 'SUCCESS' || controller.signal.aborted)
        ) {
          if (controller.signal.aborted) s.scenario.incomplete = 'Caller cancelled';
          await stop(s);
          await evaluate(s);
        }
      }
      if (parsed.command === 'start' && s.state === 'capturing')
        s.result.coverage.notes = ['Evaluation deferred until the caller stops this session'];
    }
  } catch (error) {
    s.limitations.push(error.message);
    if (s.state === 'starting')
      s.limitations.push(
        'Start outcome uncertain; preserve artifact path and inspect existing capture; never duplicate start',
      );
    // An in-use session must not be modified by a concurrent caller.
    if (error.code === 'EEXIST' && lockPath && !lock)
      s = {
        ...initial(parsed.options),
        limitations: [
          error.message,
        ],
      };
  } finally {
    process.removeListener('SIGINT', cancel);
    process.removeListener('SIGTERM', cancel);
  }
  try {
    let summary = await render(s);
    try {
      await save(s);
      if (s.artifacts.summary) await writeFile(s.artifacts.summary, `${summary}\n`);
    } catch (error) {
      s.limitations.push(`Could not save output artifacts: ${error.message}`);
      summary = await render(s);
    }
    process.stdout.write(`${summary}\n`);
  } finally {
    if (lock) await lock();
  }
}

function isMain() {
  try {
    return realpathSync(process.argv[1]) === fileURLToPath(import.meta.url);
  } catch {
    return false;
  }
}

if (isMain()) {
  main(process.argv.slice(2)).catch((error) => {
    process.stdout.write(
      `Status: SKIPPED\nSummary:\n  Collection: FAIL\n  Limitations: ${text(error.message)}\n  Development: Continue; this performance advisory does not block development.\n`,
    );
  });
}
