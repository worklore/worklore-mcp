const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

(async () => {
  const elements = { app: {}, connect: {}, 'connect-error': {} };
  const calls = [];
  let destination;
  let fail = false;
  const context = {
    localStorage: { getItem: () => 'athlete-session' },
    document: { getElementById: id => elements[id] },
    window: { location: { assign: url => destination = url } },
    fetch: async (path, opts) => {
      calls.push({ path, opts });
      const body = path === '/api/me' ? { name: 'Athlete' }
        : path === '/api/intervals/status' ? { connected: false }
        : fail ? { error: 'Try again' } : { authorize_url: 'https://provider.invalid/authorize' };
      return { ok: !fail, json: async () => body };
    },
  };
  vm.runInNewContext(fs.readFileSync('static/app.js', 'utf8'), context);
  await new Promise(resolve => setImmediate(resolve));
  assert.match(elements.app.innerHTML, /id="connect"/);
  await elements.connect.onclick();
  assert.equal(calls.at(-1).path, '/api/intervals/auth/init');
  assert.equal(calls.at(-1).opts.method, 'POST');
  assert.equal(calls.at(-1).opts.headers.Authorization, 'Bearer athlete-session');
  assert.equal(destination, 'https://provider.invalid/authorize');
  destination = undefined;
  fail = true;
  await elements.connect.onclick();
  assert.equal(destination, undefined);
  assert.equal(elements.connect.disabled, false);
  assert.match(elements['connect-error'].textContent, /Try again/);
  console.log('Connect button success and retry checks passed');
})().catch(error => { console.error(error); process.exitCode = 1; });
