// Offline DOM/fetch harness exercises the actual Connect handler.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

async function check(fail) {
  const calls = [], messages = [];
  const connect = { disabled: false, parentNode: { appendChild: p => messages.push(p.textContent) } };
  const root = {};
  let destination;
  const context = {
    localStorage: { getItem: () => 'tok-rivera' },
    document: {
      getElementById: id => ({ app: root, connect })[id],
      createElement: () => ({})
    },
    window: { location: { assign: url => { destination = url; } } },
    fetch: async (path, opts) => {
      calls.push({ path, opts });
      const init = path.endsWith('/auth/init');
      return { ok: !(fail && init), json: async () => init
        ? (fail ? { error: 'unavailable' } : { authorize_url: 'https://provider.invalid/authorize' })
        : path === '/api/me' ? { name: 'Rivera' } : { connected: false } };
    }
  };
  vm.runInNewContext(fs.readFileSync('static/app.js', 'utf8'), context);
  await new Promise(resolve => setImmediate(resolve));
  assert.match(root.innerHTML, /id="connect"/);
  await connect.onclick();
  const init = calls.find(c => c.path.endsWith('/auth/init'));
  assert.equal(init.opts.method, 'POST');
  assert.equal(init.opts.headers.Authorization, 'Bearer tok-rivera');
  if (fail) {
    assert.equal(destination, undefined);
    assert.equal(connect.disabled, false);
    assert.deepEqual(messages, ['Unable to connect: unavailable']);
  } else {
    assert.equal(destination, 'https://provider.invalid/authorize');
  }
}
(async () => {
  await check(false);
  await check(true);
  console.log('Connect success and failure tests passed');
})().catch(e => { console.error(e); process.exitCode = 1; });
