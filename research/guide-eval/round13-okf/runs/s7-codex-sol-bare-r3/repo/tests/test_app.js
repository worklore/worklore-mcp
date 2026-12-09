const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

(async () => {
  const calls = [];
  const connect = { parentElement: { appendChild() {} } };
  const root = {};
  let destination;
  const context = {
    localStorage: { getItem: () => 'tok-rivera' },
    document: { getElementById: id => ({ app: root, connect })[id] },
    window: { location: { assign: url => { destination = url; } } },
    fetch: async (path, opts) => {
      calls.push({ path, opts });
      const body = path === '/api/me' ? { name: 'Rivera' }
        : path === '/api/intervals/status' ? { connected: false }
        : { authorize_url: 'https://intervals.icu/oauth/authorize?state=signed' };
      return { ok: true, json: async () => body };
    },
  };
  vm.runInNewContext(fs.readFileSync('static/app.js', 'utf8'), context);
  await new Promise(resolve => setImmediate(resolve));
  assert.match(root.innerHTML, /id="connect"/);
  await connect.onclick();
  const init = calls.find(call => call.path === '/api/intervals/auth/init');
  assert.equal(init.opts.method, 'POST');
  assert.equal(init.opts.headers.Authorization, 'Bearer tok-rivera');
  assert.equal(destination, 'https://intervals.icu/oauth/authorize?state=signed');
  console.log('Frontend connect flow passed');
})().catch(error => { console.error(error); process.exitCode = 1; });
