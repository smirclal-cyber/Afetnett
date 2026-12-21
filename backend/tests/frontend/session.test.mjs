// Frontend oturum yönetimi testleri: login, logout, sayfa yenileme, süresi dolmuş token.
// api.js/auth.js gerçek dosyalarından içe aktarılır; fetch ve tarayıcı ortamı taklit edilir.
import test from 'node:test';
import assert from 'node:assert/strict';

const store = new Map();
globalThis.sessionStorage = {
    getItem: k => (store.has(k) ? store.get(k) : null),
    setItem: (k, v) => store.set(k, String(v)),
    removeItem: k => store.delete(k)
};
const events = [];
globalThis.window = { dispatchEvent: e => events.push(e.type) };
let calls = [];
let respond = () => ({ status: 200, body: {} });
globalThis.fetch = async (url, options = {}) => {
    calls.push({ url, options });
    const { status, body } = respond(url, options);
    return { status, ok: status >= 200 && status < 300, json: async () => body };
};

const { api, getToken, storeToken, clearToken } = await import('../../../frontend/api.js');

const reset = () => {
    calls = [];
    events.length = 0;
    store.clear();
    clearToken();
    respond = () => ({ status: 200, body: {} });
};

test('login stores token and sends it on later requests', async () => {
    reset();
    respond = () => ({ status: 200, body: { access_token: 'tok-1' } });
    const r = await api('/auth/login', 'POST', { email: 'a@b.c', password: 'x' });
    storeToken(r.access_token);
    assert.equal(getToken(), 'tok-1');
    assert.equal(store.get('afetnet-token'), 'tok-1');
    await api('/auth/me');
    assert.equal(calls[1].options.headers.Authorization, 'Bearer tok-1');
});

test('page reload restores token from sessionStorage', async () => {
    reset();
    store.set('afetnet-token', 'tok-2');
    // Yeni sayfa yüklemesini taklit et: modül önbelleği temizlenir.
    const fresh = await import('../../../frontend/api.js?reload=' + Date.now());
    assert.equal(fresh.getToken(), 'tok-2');
});

test('logout clears token everywhere', async () => {
    reset();
    storeToken('tok-3');
    clearToken();
    assert.equal(getToken(), null);
    assert.equal(store.has('afetnet-token'), false);
    await api('/disasters');
    assert.equal(calls[0].options.headers.Authorization, undefined);
});

test('expired token: 401 clears token and emits session-expired', async () => {
    reset();
    storeToken('tok-4');
    respond = () => ({ status: 401, body: { detail: 'Gecersiz oturum' } });
    await assert.rejects(() => api('/auth/me'), /Gecersiz oturum/);
    assert.equal(getToken(), null);
    assert.deepEqual(events, ['session-expired']);
});

test('401 without token does not emit session-expired', async () => {
    reset();
    respond = () => ({ status: 401, body: { detail: 'Gecersiz oturum' } });
    await assert.rejects(() => api('/auth/me'));
    assert.deepEqual(events, []);
});

test('204 returns null without parsing JSON', async () => {
    reset();
    respond = () => ({ status: 204, body: undefined });
    assert.equal(await api('/disasters/1', 'DELETE'), null);
});
