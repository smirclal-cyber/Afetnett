// İhbar yönetimi ekranı (frontend/reports.js) testleri: afet bağlantısı ve durum güncelleme.
import test from 'node:test'
import assert from 'node:assert/strict'
import { installDom, stage } from './helpers.mjs'

const apiStub = `
export const calls = []
globalThis.__calls = calls
export async function api(path, method = 'GET', body) {
    calls.push({ path, method, body })
    if (path === '/reports' && method === 'GET') return globalThis.__reports
    if (path === '/disasters' && method === 'GET') return globalThis.__disasters
    return null
}
`

const setup = async (reports, disasters) => {
    const { view } = installDom()
    globalThis.__reports = reports
    globalThis.__disasters = disasters
    const mod = await stage(new URL('../../../frontend/reports.js', import.meta.url), {
        "'./api.js'": "'./api.mjs'",
        "'./ui.js'": "'" + new URL('../../../frontend/ui.js', import.meta.url).href + "'"
    }, { 'api.mjs': apiStub })
    return { view, reports: mod.reports }
}

test('report shows its linked disaster title', async () => {
    const { view, reports } = await setup(
        [{ id: 1, description: 'Yardım', location: 'Hatay', user_id: 3, status: 'bekliyor', disaster_id: 7 }],
        [{ id: 7, title: 'Deprem' }]
    )
    await reports({ id: 1, role: 'admin' })
    const text = JSON.stringify(view.children, (k, v) => (k === 'onclick' || k === 'onsubmit' ? undefined : v))
    assert.match(text, /İlgili afet: Deprem/)
})

test('unlinked report says no connection', async () => {
    const { view, reports } = await setup(
        [{ id: 2, description: 'X', location: 'Y', user_id: 3, status: 'bekliyor', disaster_id: null }],
        []
    )
    await reports({ id: 1, role: 'admin' })
    const text = JSON.stringify(view.children, (k, v) => (k === 'onclick' || k === 'onsubmit' ? undefined : v))
    assert.match(text, /Bağlantı yok/)
})

test('status update sends PATCH and refreshes', async () => {
    const { view, reports } = await setup(
        [{ id: 3, description: 'X', location: 'Y', user_id: 3, status: 'bekliyor', disaster_id: null }],
        []
    )
    await reports({ id: 1, role: 'operator' })
    const article = view.children[2]
    const button = article.children.find(c => c.textContent === 'Durumu güncelle')
    globalThis.__calls.length = 0
    await button.onclick()
    assert.deepEqual(globalThis.__calls[0], { path: '/reports/3/status', method: 'PATCH', body: { status: 'bekliyor' } })
})

test('ekip_uyesi cannot change status', async () => {
    const { view, reports } = await setup(
        [{ id: 4, description: 'X', location: 'Y', user_id: 3, status: 'bekliyor', disaster_id: null }],
        []
    )
    await reports({ id: 1, role: 'ekip_uyesi' })
    const text = JSON.stringify(view.children, (k, v) => (k === 'onclick' || k === 'onsubmit' ? undefined : v))
    assert.doesNotMatch(text, /Durumu güncelle/)
})
