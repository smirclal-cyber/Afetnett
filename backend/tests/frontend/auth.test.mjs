// Giriş akışı (frontend/auth.js) testleri: kayıt, giriş, hatalı girişte jeton temizliği.
// ui.js ve api.js taklit edilir; form doğrulaması gerçek ui.js'te ayrıca test edilir.
import test from 'node:test'
import assert from 'node:assert/strict'

const calls = []
let forms = []
let messages = []

globalThis.document = {}

const ui = `
export const view = { replaceChildren() {} }
export const el = () => ({})
export const field = (f, name) => { f.fields.push(name) }
export const message = m => { globalThis.__messages.push(m) }
export const form = (parent, label, fn) => { const f = { label, fn, fields: [], querySelector: () => ({}) }; globalThis.__forms.push(f); return { append() {}, fields: f.fields, querySelector: () => ({}) } }
`
const apiStub = `
export const api = async (path, method, body) => { globalThis.__calls.push({ path, method, body }); return globalThis.__respond(path) }
export const storeToken = v => { globalThis.__token = v }
export const clearToken = () => { globalThis.__token = null }
`
const { writeFile, mkdtemp } = await import('node:fs/promises')
const { tmpdir } = await import('node:os')
const { join } = await import('node:path')
const dir = await mkdtemp(join(tmpdir(), 'afetnet-auth-'))
await writeFile(join(dir, 'ui.mjs'), ui)
await writeFile(join(dir, 'api.mjs'), apiStub)

globalThis.__calls = calls
globalThis.__forms = forms
globalThis.__messages = messages

// auth.js göreli import kullandığından aynı klasörde geçici bir kopya çalıştırılır.
const { readFile } = await import('node:fs/promises')
const source = await readFile(new URL('../../../frontend/auth.js', import.meta.url), 'utf-8')
const rewritten = source.replace("'./ui.js'", "'./ui.mjs'").replace("'./api.js'", "'./api.mjs'")
await writeFile(join(dir, 'auth.mjs'), rewritten)
globalThis.__token = null
const { auth } = await import('file://' + join(dir, 'auth.mjs').replace(/\\/g, '/'))

test('register posts the form data and returns to login', async () => {
    calls.length = 0; forms.length = 0; messages.length = 0
    globalThis.__respond = () => ({})
    auth(true, () => {})
    assert.deepEqual(forms[0].fields, ['name', 'email', 'password'])
    await forms[0].fn({ name: 'A', email: 'a@b.c', password: 'StrongPassword123' })
    assert.deepEqual(calls[0], { path: '/auth/register', method: 'POST', body: { name: 'A', email: 'a@b.c', password: 'StrongPassword123' } })
    assert.equal(forms.length, 2)  // ikinci form giriş ekranı
    assert.deepEqual(forms[1].fields, ['email', 'password'])
})

test('login stores token then loads the user', async () => {
    calls.length = 0; forms.length = 0; messages.length = 0
    globalThis.__respond = p => p === '/auth/login' ? { access_token: 'tok' } : { id: 1, name: 'A', role: 'admin' }
    let me = null
    auth(false, user => { me = user })
    await forms[0].fn({ email: 'a@b.c', password: 'x' })
    assert.equal(globalThis.__token, 'tok')
    assert.equal(me.name, 'A')
    assert.deepEqual(calls.map(c => c.path), ['/auth/login', '/auth/me'])
})

test('failed me request clears the token and rethrows', async () => {
    calls.length = 0; forms.length = 0
    globalThis.__respond = p => {
        if (p === '/auth/login') return { access_token: 'tok' }
        throw new Error('Gecersiz oturum')
    }
    auth(false, () => {})
    await assert.rejects(() => forms[0].fn({ email: 'a@b.c', password: 'x' }), /Gecersiz oturum/)
    assert.equal(globalThis.__token, null)
})
