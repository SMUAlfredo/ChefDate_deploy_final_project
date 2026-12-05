import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { createServer } from 'node:net';
import { join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';

const frontend = fileURLToPath(new URL('../', import.meta.url));
const backend = fileURLToPath(new URL('../../backend/', import.meta.url));
const windows = process.platform === 'win32';
const python = join(backend, '.venv', windows ? 'Scripts/python.exe' : 'bin/python');
const vite = join(frontend, 'node_modules', 'vite', 'bin', 'vite.js');
const backendHost = '127.0.0.1';
const backendPort = 8000;
const catalogUrl = `http://${backendHost}:${backendPort}/api/catalog/`;
const children = [];
const stopped = new AbortController();

for (const signal of windows ? ['SIGINT', 'SIGTERM', 'SIGBREAK'] : ['SIGINT', 'SIGTERM']) {
  process.once(signal, () => stopped.abort());
}

function assertBackendPortAvailable() {
  return new Promise((resolve, reject) => {
    const socket = createServer();
    socket.once('error', (error) => {
      reject(error.code === 'EADDRINUSE'
        ? new Error('Port 8000 is already in use. Stop that server or use npm run dev:frontend with your existing Django server.')
        : error);
    });
    socket.listen(backendPort, backendHost, () => socket.close(resolve));
  });
}

function startService(name, command, args, cwd, controlled = false) {
  const child = spawn(command, args, {
    cwd,
    stdio: [controlled ? 'pipe' : 'inherit', 'inherit', 'inherit'],
  });
  child.stdin?.on('error', () => {});
  children.push(child);
  child.once('error', (error) => stopped.abort(new Error(`${name} could not start (${error.code}).`)));
  child.once('exit', (code, signal) => {
    stopped.abort(new Error(`${name} exited (${signal ?? code}).`));
  });
}

async function waitForCatalog() {
  const deadline = AbortSignal.timeout(45000);
  const startup = AbortSignal.any([deadline, stopped.signal]);
  while (!startup.aborted) {
    const attempt = AbortSignal.any([startup, AbortSignal.timeout(5000)]);
    const response = await fetch(catalogUrl, { signal: attempt }).catch(() => null);
    if (response) {
      if (!response.ok) {
        await response.body?.cancel();
        throw new Error(`Django's catalog returned HTTP ${response.status}. Check the backend and database configuration above.`);
      }
      if (Array.isArray(await response.json().catch(() => null))) return;
      throw new Error('Django did not return a catalog. Check the backend on port 8000.');
    }
    await delay(400, undefined, { signal: startup }).catch(() => {});
  }
  stopped.signal.throwIfAborted();
  throw new Error('Django did not become ready on port 8000 within 45 seconds.');
}

function stopService(child) {
  if (!child.pid || child.exitCode !== null || child.signalCode !== null) return;
  if (child.stdin) {
    child.stdin.end();
  } else {
    child.kill();
  }
}

try {
  if (!existsSync(python)) {
    throw new Error('The backend environment is missing. Run uv sync --locked from backend/ first.');
  }
  if (!existsSync(vite)) {
    throw new Error('Frontend dependencies are missing. Run npm ci from frontend/ first.');
  }
  await assertBackendPortAvailable();
  stopped.signal.throwIfAborted();
  console.log('Starting Django and waiting for the catalog…');
  startService('Django', python, ['start_local.py', 'runserver', `${backendHost}:${backendPort}`, '--noreload'], backend, true);
  await waitForCatalog();
  stopped.signal.throwIfAborted();
  console.log('Django catalog is ready. Starting Vite…');
  startService('Vite', process.execPath, [vite, ...process.argv.slice(2)], frontend);
  await new Promise((resolve) => stopped.signal.addEventListener('abort', resolve, { once: true }));
  stopped.signal.throwIfAborted();
} catch (error) {
  const failure = stopped.signal.aborted ? stopped.signal.reason : error;
  if (!(failure instanceof DOMException && failure.name === 'AbortError')) {
    console.error(failure.message);
    process.exitCode = 1;
  }
} finally {
  for (const child of children) stopService(child);
}
// VA
