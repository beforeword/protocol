// Node 22+, standard library only. Offline unless --public is explicitly requested.
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {copyFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {delimiter, dirname, join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseArgs} from 'node:util';

const here = dirname(fileURLToPath(import.meta.url));
const version = '1.0.0-rc.3';
const registry = 'https://registry.npmjs.org/';
const serverName = 'io.github.beforeword/beforeword-mcp';
const serverURL = 'https://registry.modelcontextprotocol.io/v0.1/servers/' +
  encodeURIComponent(serverName) + '/versions/' + version;
const pins = {
  'beforeword': '05f549a4a43ef77bf7d44f3b0601e10d57000cec527ba7c9354a8c86102877e9',
  'beforeword-mcp': 'e850ffa0150cad2c799f5cf0b700bd101c03ebf16dea0bb452fd3a1565fd7914',
  'beforeword-transform': '43518dcc4a1adae8ba9657d7ccb1f25aacd59cc28ea428ba458ec52826abffe4'
};
const packages = Object.keys(pins);

function digest(data, algorithm = 'sha256', format = 'hex') {
  return createHash(algorithm).update(data).digest(format);
}

async function download(url) {
  const response = await fetch(url, {
    redirect: 'error', credentials: 'omit', signal: AbortSignal.timeout(20000)
  });
  if (response.status !== 200) throw Error('HTTP ' + response.status + ' ' + url);
  return Buffer.from(await response.arrayBuffer());
}

async function verifyArchive(name, online, directory) {
  const file = name + '-' + version + '.tgz';
  const url = registry + name + '/-/' + file;
  const local = directory ? readFileSync(join(directory, file)) : null;
  if (local) assert.equal(digest(local), pins[name], 'Local SHA-256 mismatch for ' + name);
  let body = local;
  if (online) {
    const meta = JSON.parse(await download(registry + name + '/' + version));
    assert.equal(meta.name, name);
    assert.equal(meta.version, version);
    assert.equal(meta.dist.tarball, url);
    body = await download(url);
    assert.equal(digest(body), pins[name], 'Registry SHA-256 mismatch for ' + name);
    assert.equal(meta.dist.integrity, 'sha512-' + digest(body, 'sha512', 'base64'));
    if (local) assert(body.equals(local), 'Archive bytes differ for ' + name);
  }
  return {name, file, url, body, integrity: 'sha512-' + digest(body, 'sha512', 'base64')};
}

async function verifyServer(online) {
  const declared = JSON.parse(readFileSync(join(here, '../../mcp/registry-preview/server.json')));
  assert.equal(declared.name, serverName);
  assert.equal(declared.version, version);
  assert.deepEqual(declared.packages, [{
    registryType: 'npm', identifier: 'beforeword-mcp', version, transport: {type: 'stdio'}
  }]);
  if (online) {
    const published = JSON.parse(await download(serverURL));
    assert.deepEqual(published.server, declared, 'MCP Registry .server differs from server.json');
  }
  return {name: serverName, version, registry: online ? serverURL : null, publicMatch: online ? true : null};
}

function consume(verified, online, cwd) {
  const env = {
    PATH: dirname(process.execPath) + delimiter + process.env.PATH, HOME: cwd, TMPDIR: cwd,
    npm_config_userconfig: join(cwd, 'empty-user'), npm_config_globalconfig: join(cwd, 'empty-global'),
    npm_config_cache: join(cwd, 'cache'), npm_config_update_notifier: 'false',
    npm_config_fetch_retries: '0', npm_config_registry: registry, npm_config_offline: String(!online)
  };
  function invoke(command, args) {
    const p = spawnSync(command, args, {env, cwd, encoding: 'utf8', timeout: 60000});
    if (p.error) throw p.error;
    if (p.status !== 0) throw Error(command + ' exited ' + p.status + '\n' + p.stderr.slice(-1100));
    return p.stdout;
  }
  const npm = invoke('npm', ['--version']).trim();
  writeFileSync(join(cwd, 'package.json'), JSON.stringify({name: 'registry-check', type: 'module', private: true}));
  if (!online) {
    for (const {file, body} of verified) writeFileSync(join(cwd, file), body);
  }
  const requested = verified.map(p => online ? p.name + '@' + version : './' + p.file);
  invoke('npm', ['install', '--registry=' + registry, '--ignore-scripts', '--no-fund', '--no-audit',
    '--save-exact', ...(online ? [] : ['--offline']), ...requested]);
  const lock = JSON.parse(readFileSync(join(cwd, 'package-lock.json'))).packages;
  assert.deepEqual(Object.keys(lock).sort(), ['', ...packages.map(n => 'node_modules/' + n)].sort());
  for (const p of verified) {
    const record = lock['node_modules/' + p.name];
    assert.equal(record.version, version);
    assert.equal(record.integrity, p.integrity);
    if (online) assert.equal(record.resolved, p.url);
    const installed = JSON.parse(readFileSync(join(cwd, 'node_modules', p.name, 'package.json')));
    assert.equal(installed.name, p.name);
    assert.equal(installed.version, version);
  }
  copyFileSync(join(here, 'probe.mjs'), join(cwd, 'probe.mjs'));
  return {node: process.version, npm, tests: JSON.parse(invoke(process.execPath, ['probe.mjs']))};
}

async function main() {
  const {values} = parseArgs({options: {
    public: {type: 'boolean', default: false}, dist: {type: 'string'}, help: {type: 'boolean'}
  }});
  const online = values.public;
  if (values.help || (!online && !values.dist)) {
    console.log('node check.mjs --dist=DIR | --public [--dist=DIR]');
    if (!values.help) process.exitCode = 2;
    return;
  }
  if ('dist' in values && !values.dist) throw Error('Expected a directory after --dist=');
  assert(Number(process.versions.node.split('.')[0]) >= 22, 'Use Node.js 22 or later');
  const directory = values.dist ? resolve(values.dist) : null;
  const [verified, server] = await Promise.all([
    Promise.all(packages.map(name => verifyArchive(name, online, directory))), verifyServer(online)
  ]);
  const cwd = mkdtempSync(join(tmpdir(), 'beforeword-consumer-'));
  try {
    const result = consume(verified, online, cwd);
    const archives = verified.map(p => ({
      name: p.name, bytes: p.body.length, sha256: digest(p.body), integrity: p.integrity,
      registry: online ? p.url : null
    }));
    console.log(JSON.stringify({ok: true, version, public: online, comparedBytes: Boolean(online && directory),
      archives, server, ...result}, null, 2));
  } finally {
    rmSync(cwd, {recursive: true, force: true});
  }
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
