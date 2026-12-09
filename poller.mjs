import { open, rename, unlink, writeFile } from 'node:fs/promises';
import { setTimeout as sleep } from 'node:timers/promises';
import { pathToFileURL } from 'node:url';

const TOKEN_FILE = '/run/secrets/psn_npsso';
const STATE = '/state/presence.json';
const POLL_MS = 30_000;
const MAX_BODY = 262_144;

export function sonyOnly(transport) {
  return async (input, options = {}) => {
    const url = new URL(String(input));
    const method = (options.method ?? 'GET').toUpperCase();
    const authorize = url.hostname === 'ca.account.sony.com' &&
      url.pathname === '/api/authz/v3/oauth/authorize' && method === 'GET';
    const token = url.hostname === 'ca.account.sony.com' &&
      url.pathname === '/api/authz/v3/oauth/token' && method === 'POST' && !url.search;
    const presence = url.hostname === 'm.np.playstation.com' &&
      url.pathname === '/api/userProfile/v1/internal/users/me/basicPresences' &&
      method === 'GET' && url.search === '?type=primary';
    if (url.protocol !== 'https:' || url.port || url.username || url.password || url.hash ||
        !(authorize || token || presence)) throw new Error('Disallowed PSN request');
    const response = await transport(url.toString(), {
      ...options,
      redirect: authorize ? 'manual' : 'error',
      signal: AbortSignal.timeout(8000),
    });
    if (authorize && response.status >= 300 && response.status < 400) return response;
    if (!response.ok) {
      await response.body?.cancel();
      throw new Error('PSN request failed');
    }
    let total = 0;
    const chunks = [];
    for await (const part of response.body ?? []) {
      total += part.length;
      if (total > MAX_BODY) throw new Error('PSN response too large');
      chunks.push(part);
    }
    return new Response(Buffer.concat(chunks), { status: response.status });
  };
}

export function classify(raw) {
  const p = raw?.basicPresence;
  const offline = p?.onlineStatus ?? p?.primaryPlatformInfo?.onlineStatus;
  if (String(offline).toLowerCase() === 'offline') return { state: 'idle' };
  if (!Array.isArray(p?.gameTitleInfoList)) return { state: 'unavailable' };
  const format = (v) => typeof v === 'string' ? v.trim().toUpperCase() : '';
  const primary = format(p.primaryPlatformInfo?.platform ?? p.platform);
  const games = new Map();
  for (const g of p.gameTitleInfoList) {
    const platform = format(g?.launchPlatform) || primary;
    if (platform !== 'PS5' || typeof g?.titleName !== 'string') continue;
    const title = g.titleName.replace(/[\x00-\x1f\x7f]/g, '').trim().slice(0, 120);
    if (title) games.set(g.npTitleId || title, title);
  }
  if (!games.size) return { state: 'idle' };
  if (games.size !== 1) return { state: 'unavailable' };
  return { state: 'playing', title: games.values().next().value };
}

async function readToken() {
  const file = await open(TOKEN_FILE, 'r');
  try {
    const { buffer, bytesRead } = await file.read(Buffer.alloc(128), 0, 128, 0);
    const token = buffer.toString('utf8', 0, bytesRead).trim();
    if (bytesRead >= 128 || !/^[a-zA-Z0-9_-]{64}$/.test(token)) throw new Error('Missing PSN authorization');
    return token;
  } finally {
    await file.close();
  }
}

async function save(state) {
  const temp = STATE + '.tmp';
  try {
    await writeFile(temp, JSON.stringify({ ...state, sampled_at: Date.now() / 1000 }), { mode: 0o640 });
    await rename(temp, STATE);
  } finally {
    await unlink(temp).catch(() => {});
  }
}

async function main() {
  globalThis.fetch = sonyOnly(globalThis.fetch);
  const api = await import('psn-api');
  let session, renewAt = 0, lastLog = 0, failures = 0;
  while (true) {
    try {
      if (!session || Date.now() >= renewAt) {
        const auth = session?.refreshToken
          ? await api.exchangeRefreshTokenForAuthTokens(session.refreshToken)
          : await api.exchangeAccessCodeForAuthTokens(await api.exchangeNpssoForAccessCode(await readToken()));
        if (!auth?.accessToken || !Number.isFinite(Number(auth.expiresIn)) || Number(auth.expiresIn) <= 60)
          throw new Error('PSN authorization unavailable');
        session = auth;
        renewAt = Date.now() + (Math.min(Number(auth.expiresIn), 86400) - 45) * 1000;
      }
      await save(classify(await api.getBasicPresence({accessToken: session.accessToken}, 'me')));
      failures = 0;
    } catch {
      session = undefined;
      failures += 1;
      await save({state:'unavailable'}).catch(() => {});
      if (Date.now() - lastLog >= 300_000) {
        console.error('PSN status unavailable. Check authorization, connection and account visibility.');
        lastLog = Date.now();
      }
    }
    await sleep(Math.min(300_000, POLL_MS * 2 ** Math.min(failures, 4)));
  }
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch(() => { console.error('PSN poller could not start.'); process.exitCode = 1; });
}
