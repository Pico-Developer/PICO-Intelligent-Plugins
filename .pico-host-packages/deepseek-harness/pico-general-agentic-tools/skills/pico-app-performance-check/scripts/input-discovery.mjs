// SPDX-License-Identifier: Apache-2.0
import { access, readFile, readdir, mkdtemp, rm, stat } from 'node:fs/promises';
import { constants } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const ANDROID = 'http://schemas.android.com/apk/res/android';
const PACKAGE = /^[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+$/;
const MAX_BYTES = 4 * 1024 * 1024;

async function text(file) {
  if ((await stat(file)).size > MAX_BYTES) throw new Error(`Declaration too large: ${file}`);
  return readFile(file, 'utf8');
}

async function exists(file) {
  try {
    await access(file);
    return true;
  } catch {
    return false;
  }
}

function unescape(value) {
  return value.replace(/&(#x[0-9a-f]+|#\d+|amp|quot|apos|lt|gt);/gi, (_, key) => {
    if (key.startsWith('#')) {
      const code = key[1].toLowerCase() === 'x' ? parseInt(key.slice(2), 16) : Number(key.slice(1));
      if (!Number.isInteger(code) || code < 0 || code > 0x10ffff)
        throw new Error('Invalid XML character reference');
      return String.fromCodePoint(code);
    }
    return { amp: '&', quot: '"', apos: "'", lt: '<', gt: '>' }[key];
  });
}

// A bounded XML reader for literal declarations, not a Manifest merger or resource resolver.
// Track ancestry and namespace bindings so activity metadata/comments cannot declare app form.
function xmlNodes(xml) {
  if (/<!DOCTYPE|<!ENTITY/i.test(xml))
    throw new Error('Manifest entity declarations are unsupported');
  const clean = xml.replace(/<!--[\s\S]*?-->|<\?[\s\S]*?\?>/g, '').trim();
  const tokens = clean.match(/<[^>"']*(?:(?:"[^"]*"|'[^']*')[^>"']*)*>/g) || [];
  const stack = [];
  const nodes = [];
  let cursor = 0;
  for (const token of tokens) {
    const offset = clean.indexOf(token, cursor);
    if (clean.slice(cursor, offset).trim()) throw new Error('Unsupported Manifest XML content');
    cursor = offset + token.length;
    if (token.startsWith('</')) {
      if (stack.pop()?.tag !== token.slice(2, -1).trim())
        throw new Error('Unbalanced Manifest XML');
      continue;
    }
    const name = /^<([\w:.-]+)/.exec(token)?.[1];
    if (!name) throw new Error('Unsupported Manifest XML element');
    const attrs = Object.create(null);
    const body = token.slice(name.length + 1).replace(/\/?>$/, '');
    let consumed = 0;
    const pattern = /([\w:.-]+)\s*=\s*(?:"([^"]*)"|'([^']*)')/g;
    for (const match of body.matchAll(pattern)) {
      if (body.slice(consumed, match.index).trim() || match[1] in attrs)
        throw new Error('Invalid Manifest XML attributes');
      attrs[match[1]] = unescape(match[2] ?? match[3]);
      consumed = match.index + match[0].length;
    }
    if (body.slice(consumed).trim()) throw new Error('Invalid Manifest XML attributes');
    const namespaces = { ...(stack.at(-1)?.namespaces || {}) };
    for (const [key, value] of Object.entries(attrs))
      if (key.startsWith('xmlns:')) namespaces[key.slice(6)] = value;
    const node = { tag: name, attrs, namespaces, parents: stack.map((entry) => entry.tag) };
    nodes.push(node);
    if (!token.endsWith('/>')) stack.push(node);
  }
  if (stack.length || clean.slice(cursor).trim()) throw new Error('Unbalanced Manifest XML');
  if (nodes.filter((node) => !node.parents.length).length !== 1 || nodes[0]?.tag !== 'manifest')
    throw new Error('Expected one manifest root');
  return nodes;
}

// aapt2's xmltree output retains literal strings and indentation, including application ancestry.
function treeNodes(output) {
  const nodes = [];
  const stack = [];
  for (const line of output.split(/\r?\n/)) {
    const element = /^(\s*)E:\s+([\w.-]+)(?:\s|$)/.exec(line);
    if (element) {
      const indent = element[1].length;
      while (stack.length && stack.at(-1).indent >= indent) stack.pop();
      const node = {
        tag: element[2],
        attrs: {},
        namespaces: { android: ANDROID },
        parents: stack.map((entry) => entry.tag),
        indent,
      };
      nodes.push(node);
      stack.push(node);
      continue;
    }
    const attribute = /^\s*A:\s+([\w:.-]+)(?:\([^)]*\))?=(.*)$/.exec(line);
    if (!attribute || !stack.length) continue;
    const raw = /\(Raw:\s*"([^"]*)"\)/.exec(attribute[2]);
    const literal = /^"([^"]*)"/.exec(attribute[2]);
    if (raw || literal) stack.at(-1).attrs[attribute[1]] = (raw || literal)[1];
  }
  if (nodes[0]?.tag !== 'manifest') throw new Error('APK reader returned no manifest root');
  return nodes;
}

function declarations(nodes, source) {
  const androidAttr = (node, local) =>
    Object.entries(node.attrs).find(([key]) => {
      const [prefix, name] = key.split(':');
      return name === local && node.namespaces[prefix] === ANDROID;
    })?.[1];
  const values = nodes
    .filter(
      (node) =>
        node.tag === 'meta-data' &&
        node.parents.join('/') === 'manifest/application' &&
        androidAttr(node, 'name') === 'pvr.app.type',
    )
    .map((node) => androidAttr(node, 'value') ?? null);
  if (new Set(values).size > 1) throw new Error(`Conflicting pvr.app.type declarations: ${source}`);
  return {
    source,
    package: PACKAGE.test(nodes[0].attrs.package || '') ? nodes[0].attrs.package : null,
    form: values[0] === 'vr' ? 'XR' : null,
    declaration: values.length ? { name: 'pvr.app.type', value: values[0] } : null,
  };
}

async function manifest(file) {
  const absolute = path.resolve(file);
  return declarations(xmlNodes(await text(absolute)), absolute);
}

async function tools(o) {
  if (o.apkanalyzer || o.aapt2)
    return [
      ...(o.apkanalyzer ? [{ kind: 'apkanalyzer', executable: o.apkanalyzer }] : []),
      ...(o.aapt2 ? [{ kind: 'aapt2', executable: o.aapt2 }] : []),
    ];
  const result = [];
  const add = async (kind, executable) => {
    try {
      await access(executable, process.platform === 'win32' ? constants.F_OK : constants.X_OK);
      result.push({ kind, executable });
    } catch {
      /* Optional installed reader. */
    }
  };
  for (const directory of (process.env.PATH || '').split(path.delimiter)) {
    if (!directory) continue;
    for (const name of ['apkanalyzer', 'aapt2']) {
      // Windows apkanalyzer.bat requires a shell; prefer the native aapt2.exe reader there.
      await add(name, path.join(directory, process.platform === 'win32' ? `${name}.exe` : name));
    }
  }
  const sdk = process.env.ANDROID_SDK_ROOT || process.env.ANDROID_HOME;
  if (sdk) {
    for (const [folder, kind, relative] of [
      ['cmdline-tools', 'apkanalyzer', 'bin/apkanalyzer'],
      ['build-tools', 'aapt2', process.platform === 'win32' ? 'aapt2.exe' : 'aapt2'],
    ]) {
      const root = path.join(sdk, folder);
      if (!(await exists(root))) continue;
      for (const version of (await readdir(root)).sort().reverse())
        await add(kind, path.join(root, version, relative));
    }
  }
  return result;
}

async function apk(file, o, execute) {
  const absolute = path.resolve(file);
  if (!(await exists(absolute))) throw new Error(`APK does not exist: ${absolute}`);
  const readers = await tools(o);
  if (!readers.length)
    throw new Error('APK declaration unresolved: no installed apkanalyzer or aapt2');
  const failures = [];
  for (const reader of readers) {
    try {
      const output = await execute(
        reader.executable,
        reader.kind === 'apkanalyzer'
          ? ['manifest', 'print', absolute]
          : ['dump', 'xmltree', absolute, '--file', 'AndroidManifest.xml'],
      );
      const evidence = declarations(
        reader.kind === 'apkanalyzer' ? xmlNodes(output) : treeNodes(output),
        absolute,
      );
      return { ...evidence, reader: reader.kind };
    } catch (error) {
      failures.push(`${reader.kind}: ${error.message}`);
    }
  }
  throw new Error(`APK declaration unresolved: ${failures.join('; ')}`);
}

function withoutComments(value) {
  // Preserve quoted strings before removing comments (e.g. URLs inside Gradle literals).
  return value.replace(
    /"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\/\*[\s\S]*?\*\/|\/\/[^\n]*/g,
    (match) => (match.startsWith('/') ? '' : match),
  );
}

async function project(directory, selectedPackage) {
  const root = path.resolve(directory);
  if (!(await stat(root)).isDirectory()) throw new Error('--project must be a directory');
  const unityFile = path.join(root, 'ProjectSettings/ProjectSettings.asset');
  if (await exists(unityFile)) {
    const settings = await text(unityFile);
    const block =
      /^\s*applicationIdentifier:\s*\n((?:[ \t]+[^\n]*\n?)*)/m.exec(settings)?.[1] || '';
    const id = /^\s*Android:\s*["']?([A-Za-z][\w.]*)["']?\s*$/m.exec(block)?.[1];
    const evidence = [
      { source: unityFile, package: PACKAGE.test(id || '') ? id : null, form: null },
    ];
    for (const relative of [
      'Assets/Resources/PXR_ProjectSetting.asset',
      'ProjectSettings/PXR_ProjectSetting.asset',
    ]) {
      const file = path.join(root, relative);
      if (!(await exists(file))) continue;
      const mode = /^\s*isSpatialAdapter:\s*([01])\s*$/m.exec(await text(file))?.[1];
      evidence.push({
        source: file,
        package: null,
        form: mode === '0' ? 'XR' : mode === '1' ? 'Spatial' : null,
        declaration: { name: 'isSpatialAdapter', value: mode ?? null },
      });
    }
    const file = path.join(root, 'Assets/Plugins/Android/AndroidManifest.xml');
    if (await exists(file)) evidence.push({ ...(await manifest(file)), package: null });
    return evidence;
  }
  // Read only root/modules up to two levels; never search build output or dependency trees.
  const directories = [root];
  let level = [root];
  const excluded = /^(?:\.|build$|node_modules$|vendor$|external$|Assets$|Library$)/;
  for (let depth = 0; depth < 2; depth++) {
    const next = [];
    for (const parent of level) {
      for (const entry of await readdir(parent, { withFileTypes: true })) {
        if (entry.isDirectory() && !excluded.test(entry.name))
          next.push(path.join(parent, entry.name));
      }
    }
    directories.push(...next);
    level = next;
    if (directories.length > 200)
      throw new Error(
        'Project source selection exceeds bounded module search; supply --manifest or --apk',
      );
  }
  const candidates = [];
  for (const directory of directories) {
    const builds = ['build.gradle', 'build.gradle.kts'].map((name) => path.join(directory, name));
    const available = [];
    for (const file of builds) if (await exists(file)) available.push(file);
    if (available.length > 1) throw new Error(`Ambiguous build declarations: ${directory}`);
    if (!available.length) continue;
    const source = available[0];
    const build = withoutComments(await text(source));
    if (
      !/(?:id\s*(?:\(\s*)?["']com\.android\.application["']|apply\s+plugin\s*:\s*["']com\.android\.application["'])/.test(
        build,
      )
    )
      continue;
    // An apply-false root declares a plugin for submodules, not an application.
    if (
      /id\s*(?:\(\s*)?["']com\.android\.application["']\s*\)?\s*(?:version\s+["'][^"']+["']\s*)?apply\s+false/.test(
        build,
      )
    )
      continue;
    const assignments = [
      ...build.matchAll(/\bapplicationId\s*(?:=\s*)?["']([^"']+)["'][ \t]*(?=[;}\r\n]|$)/g),
    ].map((m) => m[1]);
    const assignmentCount = [...build.matchAll(/\bapplicationId\s*(?:=|\s)/g)].length;
    const variant = /\b(?:applicationIdSuffix|productFlavors)\b/.test(build);
    const id =
      !variant && assignmentCount === 1 && assignments.length === 1 && PACKAGE.test(assignments[0])
        ? assignments[0]
        : null;
    candidates.push({ source, package: id, form: null, variant, directory });
  }
  const matches = selectedPackage
    ? candidates.filter((entry) => entry.package === selectedPackage)
    : candidates;
  const selected =
    matches.length === 1 ? matches[0] : candidates.length === 1 ? candidates[0] : null;
  if (!selected) {
    const standalone = path.join(root, 'AndroidManifest.xml');
    if (!candidates.length && (await exists(standalone))) return [await manifest(standalone)];
    throw new Error(
      'Project application module unresolved; supply --package with an unambiguous module, --manifest or --apk',
    );
  }
  if (selected.variant)
    throw new Error(
      'Project build variant unresolved; supply its merged --manifest or built --apk',
    );
  const sourceRoot = path.join(selected.directory, 'src');
  if (await exists(sourceRoot)) {
    for (const entry of await readdir(sourceRoot, { withFileTypes: true })) {
      if (
        entry.isDirectory() &&
        entry.name !== 'main' &&
        (await exists(path.join(sourceRoot, entry.name, 'AndroidManifest.xml')))
      )
        throw new Error(
          'Project has variant Manifest overlays; supply its merged --manifest or built --apk',
        );
    }
  }
  const evidence = [{ source: selected.source, package: selected.package, form: null }];
  const file = path.join(selected.directory, 'src/main/AndroidManifest.xml');
  // Modern source Manifest package is not the final applicationId.
  if (await exists(file)) evidence.push({ ...(await manifest(file)), package: null });
  return evidence;
}

function foregroundPackage(output) {
  const packages = new Set();
  for (const line of output.split(/\r?\n/)) {
    if (!/\bmCurrentFocus\b|\bmFocusedApp\b/.test(line)) continue;
    const components = [
      ...line.matchAll(/(?:^|[\s{])([A-Za-z][\w]*(?:\.[A-Za-z][\w]*)+)\/[A-Za-z_.][\w.$]*/g),
    ];
    for (const match of components) packages.add(match[1]);
  }
  if (packages.size !== 1)
    throw new Error(
      `Foreground application unresolved: ${packages.size} distinct component packages`,
    );
  return [...packages][0];
}

function bind(s, o, evidence, errors) {
  s.application.evidence.push(evidence);
  for (const key of ['package', 'form']) {
    if (!evidence[key]) continue;
    if (o[key] && o[key] !== evidence[key]) {
      errors.push(
        `Conflicting application ${key}: ${o[key]} versus ${evidence[key]} from ${evidence.source}`,
      );
    } else if (!o[key]) {
      o[key] = evidence[key];
      s.application[key] = evidence[key];
    }
  }
}

async function runningApplication(s, o, jsonCli) {
  const evidence = {
    source: 'app info running',
    device: s.device.id,
    package: o.package,
    status: 'CHECKING',
    snapshots: [],
  };
  s.application.evidence.push(evidence);
  const verify = async (phase) => {
    try {
      const response = await jsonCli([
        'app',
        'info',
        o.package,
        '--device',
        s.device.id,
        '--format',
        'json',
      ]);
      const info = response.data || response;
      evidence.snapshots.push({
        phase,
        observedAt: new Date().toISOString(),
        device: info.deviceId ?? null,
        package: info.packageName ?? null,
        running: info.running ?? null,
        pid: info.pid ?? null,
      });
      if (info.deviceId !== s.device.id || info.packageName !== o.package)
        throw new Error('Running application identity does not match the selected device/package');
      if (info.running !== true)
        throw new Error(
          `Application ${o.package} is not confirmed running (running=${info.running ?? 'unknown'})`,
        );
      if (!Number.isSafeInteger(info.pid) || info.pid <= 0)
        throw new Error(`Application ${o.package} has no valid running PID`);
      if (phase === 'after' && info.pid !== evidence.snapshots[0].pid)
        throw new Error(
          `Application ${o.package} restarted during form confirmation (PID ${evidence.snapshots[0].pid} to ${info.pid})`,
        );
      evidence.status = 'MATCH';
      return info;
    } catch (error) {
      evidence.status = 'ANOMALY';
      evidence.reason = `Running application check failed (${phase}): ${error.message}`;
      throw new Error(evidence.reason);
    }
  };
  const info = await verify('before');
  return { info, verify };
}

async function runtimeForm(s, o, rawCli, verifyAfter) {
  const evidence = {
    source: 'PxrMetric.Pkg',
    device: s.device.id,
    package: o.package,
    form: null,
    status: 'UNKNOWN',
    startedAt: new Date().toISOString(),
    deviceCutoffEpochMs: null,
    observedPackages: [],
    freshSamples: 0,
    ignoredStale: 0,
    invalidTimestamp: 0,
    malformedPkg: 0,
    firstSampleEpochMs: null,
    lastSampleEpochMs: null,
  };
  s.application.evidence.push(evidence);
  const packages = new Set();
  let pending = '';
  const consumeLine = (line) => {
    // Require the exact tag and epoch-format logcat header, not a payload mention.
    if (!/\s[VDIWEF]\s+PxrMetric\s*:/.test(line)) return;
    const match = /^\s*(\d+\.\d+)\s+\d+\s+\d+\s+[VDIWEF]\s+PxrMetric\s*:\s*(.*)$/.exec(line);
    const epochMs = match ? Number(match[1]) * 1000 : NaN;
    if (!Number.isFinite(epochMs)) {
      evidence.invalidTimestamp++;
      return;
    }
    if (epochMs < evidence.deviceCutoffEpochMs) {
      evidence.ignoredStale++;
      return;
    }
    evidence.freshSamples++;
    evidence.firstSampleEpochMs = Math.min(evidence.firstSampleEpochMs ?? epochMs, epochMs);
    evidence.lastSampleEpochMs = Math.max(evidence.lastSampleEpochMs ?? epochMs, epochMs);
    const fields = match[2].split(',').map((field) => field.trim());
    const pkg = fields.filter((field) => field.startsWith('Pkg='));
    if (pkg.length !== 1 || !PACKAGE.test(pkg[0].slice(4))) {
      evidence.malformedPkg++;
      return;
    }
    packages.add(pkg[0].slice(4));
  };
  try {
    const clock = (await rawCli(['device', 'shell', 'date +%s', '--device', s.device.id])).trim();
    if (!/^\d{10,}$/.test(clock) || !Number.isSafeInteger(Number(clock) * 1000))
      throw new Error('Device epoch clock unavailable; cannot establish fresh PxrMetric evidence');
    // Start at the next device second, conservatively excluding the entire clock-query second.
    evidence.deviceCutoffEpochMs = (Number(clock) + 1) * 1000;
    await rawCli(
      [
        'adb',
        'logcat',
        '--device',
        s.device.id,
        '--',
        '-v',
        'epoch',
        '-T',
        '1',
        'PxrMetric:I',
        '*:S',
      ],
      {
        timeoutMs: 0,
        observeMs: Number(o['form-timeout'] || 5) * 1000,
        onStdout: (chunk) => {
          pending += chunk;
          let end;
          while ((end = pending.indexOf('\n')) !== -1) {
            consumeLine(pending.slice(0, end).replace(/\r$/, ''));
            pending = pending.slice(end + 1);
          }
          if (pending.length > 16384) throw new Error('Oversized PxrMetric line');
        },
      },
    );
    if (pending.trim()) consumeLine(pending);
    // The target must remain the foreground application across the bounded probe.
    let after;
    try {
      after = await verifyAfter();
    } catch (error) {
      // Lost focus cannot authorize a static APK fallback for the previous foreground app.
      evidence.status = 'ANOMALY';
      throw error;
    }
    evidence.foregroundAfter = after;
    evidence.observedPackages = [...packages].sort();
    if (after !== o.package) {
      evidence.status = 'ANOMALY';
      evidence.reason = `Foreground changed from ${o.package} to ${after} during Runtime form observation`;
    } else if (
      evidence.malformedPkg ||
      packages.size > 1 ||
      [...packages].some((pkg) => pkg !== 'com.pico.spatial.runtime' && pkg !== o.package)
    ) {
      evidence.status = 'ANOMALY';
      evidence.reason = `Abnormal PxrMetric.Pkg: observed ${[...packages].join(', ') || 'missing/invalid Pkg'}; expected ${o.package} (XR) or com.pico.spatial.runtime (Spatial) with no mixed attribution`;
    } else if (packages.size === 1) {
      evidence.form = packages.has('com.pico.spatial.runtime') ? 'Spatial' : 'XR';
      evidence.status = 'MATCH';
    } else {
      evidence.reason = 'No fresh timestamped PxrMetric.Pkg observed; Runtime form is unknown';
    }
  } catch (error) {
    evidence.reason = `Runtime form probe unavailable: ${error.message}`;
  } finally {
    evidence.observedPackages = [...packages].sort();
    // A read/foreground failure must not erase abnormal Pkg values already observed.
    if (
      evidence.status === 'UNKNOWN' &&
      (evidence.malformedPkg ||
        packages.size > 1 ||
        [...packages].some((pkg) => pkg !== 'com.pico.spatial.runtime' && pkg !== o.package))
    ) {
      evidence.status = 'ANOMALY';
      evidence.reason = `Abnormal PxrMetric.Pkg: ${[...packages].join(', ') || 'missing/invalid Pkg'}; ${evidence.reason}`;
    }
    evidence.endedAt = new Date().toISOString();
  }
  return evidence;
}

export async function discoverInputs(s, o, { execute, rawCli, jsonCli, ensureDevice, signal }) {
  const errors = [];
  s.application.evidence = [];
  for (const key of ['package', 'form'])
    if (o[key]) s.application.evidence.push({ source: `--${key}`, [key]: o[key] });
  const read = async (operation) => {
    try {
      for (const evidence of await operation()) bind(s, o, evidence, errors);
    } catch (error) {
      errors.push(error.message);
    }
  };
  if (o.manifest) await read(async () => [await manifest(o.manifest)]);
  if (o.apk) await read(async () => [await apk(o.apk, o, execute)]);
  // A selected build artifact supersedes project source templates.
  if (o.project && !o.manifest && !o.apk) await read(() => project(o.project, o.package));
  if (o.foreground || o['runtime-form']) {
    await read(async () => {
      if (!o['cli-ready'])
        throw new Error('Runtime/foreground discovery requires caller-established --cli-ready');
      await ensureDevice();
      if (signal.aborted) throw new Error('Cancelled during input discovery');
      const output = await rawCli([
        'device',
        'shell',
        "dumpsys window | grep -E 'mCurrentFocus|mFocusedApp'",
        '--device',
        s.device.id,
      ]);
      const id = foregroundPackage(output);
      const evidence = {
        source: 'dumpsys window foreground',
        device: s.device.id,
        package: id,
        form: null,
      };
      bind(s, o, evidence, errors);
      if (id === 'com.pico.spatial.runtime')
        errors.push(
          'Foreground target is the Spatial Runtime service; actual application package is unresolved',
        );
      if (errors.length) return [];
      const running = await runningApplication(s, o, jsonCli);
      const verifyAfter = async () => {
        try {
          await running.verify('after');
          const after = foregroundPackage(
            await rawCli([
              'device',
              'shell',
              "dumpsys window | grep -E 'mCurrentFocus|mFocusedApp'",
              '--device',
              s.device.id,
            ]),
          );
          evidence.foregroundAfter = after;
          if (after !== id)
            throw new Error(`Foreground changed from ${id} to ${after} during form confirmation`);
          evidence.status = 'MATCH';
          return after;
        } catch (error) {
          evidence.status = 'ANOMALY';
          evidence.reason = error.message;
          throw error;
        }
      };
      if (o['runtime-form'] || !o.form) {
        const runtime = await runtimeForm(s, o, rawCli, verifyAfter);
        if (runtime.status === 'ANOMALY') {
          errors.push(runtime.reason);
          return [];
        }
        if (runtime.form) {
          // The runtime evidence was already persisted by the probe; bind its form only once.
          if (o.form && o.form !== runtime.form) {
            runtime.status = 'ANOMALY';
            runtime.reason = `Conflicting application form: ${o.form} versus observed ${runtime.form} from PxrMetric.Pkg`;
            errors.push(runtime.reason);
          } else if (!o.form) {
            o.form = runtime.form;
            s.application.form = runtime.form;
          }
          return [];
        }
        if (o['runtime-form']) {
          errors.push(runtime.reason);
          return [];
        }
      }
      // Matching installed declarations can fill a form missing from project/source templates.
      // Never read an unrelated APK on conflicting focus or override a resolved form.
      if (errors.length) return [];
      if (o.form) {
        await verifyAfter();
        return [];
      }
      const info = running.info;
      if (info.deviceId !== s.device.id || info.packageName !== id || !Array.isArray(info.apkPaths))
        throw new Error('Installed APK identity does not match the foreground application');
      const bases = info.apkPaths.filter((file) => /(?:^|\/)base\.apk$/.test(file));
      const remote =
        bases.length === 1 ? bases[0] : info.apkPaths.length === 1 ? info.apkPaths[0] : null;
      if (!remote || !remote.startsWith('/') || !remote.endsWith('.apk'))
        throw new Error('Installed base APK path unresolved');
      if (!(await tools(o)).length)
        throw new Error('APK declaration unresolved: no installed apkanalyzer or aapt2');
      const temporary = await mkdtemp(path.join(tmpdir(), 'pico-performance-apk-'));
      try {
        const local = path.join(temporary, 'base.apk');
        await rawCli(['files', 'pull', remote, local, '--device', s.device.id]);
        const declaration = await apk(local, o, execute);
        if (declaration.package !== id)
          throw new Error('Pulled APK package does not match the foreground application');
        await verifyAfter();
        return [{ ...declaration, source: remote, device: s.device.id }];
      } finally {
        await rm(temporary, { recursive: true, force: true });
      }
    });
  }
  return errors;
}
