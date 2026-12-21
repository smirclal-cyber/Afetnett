// Afet yönetimi ekranı (frontend/disasters.js) testleri: roller, düzenleme ve silme.
import test from 'node:test'
import assert from 'node:assert/strict'
import { El, installDom, stage } from './helpers.mjs'

const apiStub = `
export const calls = []
globalThis.__calls = calls
export async function api(path, method = 'GET', body) {
    calls.push({ path, method, body })
    if (path === '/disasters' && method === 'GET') return globalThis.__rows
    return null
}
`

const setup = async rows => {
    const { view } = installDom()
    globalThis.__rows = rows
    const mod = await stage(new URL('../../../frontend/disasters.js', import.meta.url), {
        "'./api.js'": "'./api.mjs'",
        "'./ui.js'": "'" + new URL('../../../frontend/ui.js', import.meta.url).href + "'"
    }, { 'api.mjs': apiStub })
    return { view, disasters: mod.disasters }
}

test('admin sees create, edit and delete controls', async () => {
    const { view, disasters } = await setup([{ id: 1, title: 'Sel', location: 'Ankara', description: 'Su' }])
    await disasters({ id: 1, role: 'admin' })
    const text = JSON.stringify(view.children, (k, v) => (k === 'onclick' || k === 'onsubmit' ? undefined : v))
    assert.match(text, /Afet oluştur/)
    assert.match(text, /Düzenle/)
    assert.match(text, /Sil/)
})

test('ekip_uyesi sees no create or delete controls', async () => {
    const { view, disasters } = await setup([{ id: 1, title: 'Sel', location: 'Ankara', description: 'Su' }])
    await disasters({ id: 2, role: 'ekip_uyesi' })
    const text = JSON.stringify(view.children, (k, v) => (k === 'onclick' || k === 'onsubmit' ? undefined : v))
    assert.doesNotMatch(text, /Afet oluştur/)
    assert.doesNotMatch(text, /Sil/)
})

test('empty list shows a placeholder', async () => {
    const { view, disasters } = await setup([])
    await disasters({ id: 1, role: 'admin' })
    const text = JSON.stringify(view.children, (k, v) => (k === 'onclick' || k === 'onsubmit' ? undefined : v))
    assert.match(text, /Afet kaydı yok/)
})

test('delete button calls the API and refreshes', async () => {
    const { view, disasters } = await setup([{ id: 5, title: 'Deprem', location: 'İzmir', description: '-' }])
    globalThis.confirm = () => true
    await disasters({ id: 1, role: 'yonetici' })
    const article = view.children[2]
    const button = article.children.find(c => c.textContent === 'Sil')
    globalThis.__calls.length = 0
    await button.onclick()
    assert.deepEqual(globalThis.__calls[0], { path: '/disasters/5', method: 'DELETE', body: undefined })
    assert.equal(globalThis.__calls[1].path, '/disasters')
})
