const A = process.env.AGENTS_URL, M = process.env.MV_URL, MI = process.env.MV_INTERNAL;
const U = process.env.T_USER, P = process.env.T_PASS, K = process.env.MV_KEY, AD = process.env.MV_ADMIN;
const b = (u, p) => 'Basic ' + Buffer.from(u + ':' + p).toString('base64');
const st = async (url, h = {}) => { try { const r = await fetch(url, { headers: h }); return r.status; } catch (e) { return 'ERR ' + e.message; } };
console.log('T1 agents no auth', await st(A + '/'));
console.log('T2 agents wrong pw', await st(A + '/', { Authorization: b(U, 'wrong') }));
const ok = await fetch(A + '/', { headers: { Authorization: b(U, P) } }); const html = await ok.text();
console.log('T3 agents right pw', ok.status, 'extra-keys', html.includes('gs-keys'));
console.log('T4 agents /token no auth', await st(A + '/token'));
console.log('T5 mv public /v1/models no key', await st(M + '/v1/models'));
console.log('T6 mv public /v1/models wrong key', await st(M + '/v1/models', { Authorization: 'Bearer mvk_wrong' }));
console.log('T7 mv public /v1/models key', await st(M + '/v1/models', { Authorization: 'Bearer ' + K }));
console.log('T8 mv private /v1/models key', await st(MI + '/v1/models', { Authorization: 'Bearer ' + K }));
console.log('T9 mv admin accounts no token', await st(M + '/admin/accounts'));
if (process.env.E2E === '1') {
  const r = await fetch(MI + '/admin/accounts', { method: 'POST', headers: { Authorization: 'Bearer ' + AD, 'Content-Type': 'application/json' },
    body: JSON.stringify({ provider: 'openai-compatible', accessToken: 'mock-key', baseUrl: process.env.MOCK_URL, upstreamMode: 'responses' }) });
  console.log('E1 add mock account', r.status, r.status === 200 ? '' : (await r.text()).slice(0, 200));
  await new Promise(r => setTimeout(r, 5000));
  const TEST_B64 = Buffer.from(await (await fetch('https://raw.githubusercontent.com/greqone/agent-gigastack/main/test/agent-test.sh')).text()).toString('base64');
  const tok = (await (await fetch(A + '/token', { headers: { Authorization: b(U, P) } })).json()).token;
  const ws = new WebSocket(A.replace('https', 'wss') + '/ws', { protocols: ['tty'], headers: { Authorization: b(U, P) } }); ws.binaryType = 'arraybuffer';
  let out = '', closed = false;
  ws.onclose = (e) => { closed = true; console.log('E2 ws closed', e.code); };
  ws.onerror = (e) => console.log('E2 ws error', e.message);
  ws.onopen = () => {
    ws.send(Buffer.from(JSON.stringify({ AuthToken: tok, columns: 200, rows: 60 })));
    setTimeout(() => ws.send(Buffer.from('0' + 'echo ' + TEST_B64 + ' | base64 -d > /tmp/t.sh && bash /tmp/t.sh 2>&1 | grep -E "^(RESULT|MCPCHECK|GS_DONE)"\r')), 3000);
  };
  ws.onmessage = (e) => { const s = Buffer.from(e.data).toString(); if (s[0] === '0') { out += s.slice(1); } };
  const t0 = Date.now();
  while (!/GS_DONE\r?\n/.test(out.replace(/echo .*GS_DONE/, '')) && !closed && Date.now() - t0 < 900000) await new Promise(r => setTimeout(r, 2000));
  const clean = out.replace(/\x1b\[[0-9;?]*[A-Za-z]/g, '').replace(/\x1b[()][A-Z0-9]/g, '');
  for (const l of clean.split(/\r?\n/)) if (/^(RESULT|MCPCHECK) /.test(l.trim())) console.log('E2', l.trim());
  ws.close();
}
console.log('PROBE_DONE');
setInterval(() => {}, 1 << 30);
