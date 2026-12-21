// Yardım talebi ekranı (frontend/panel.js aidRequestsPage) testleri: listeleme, rol bazlı görünüm, eylem butonları.
// stage() yardımcıısı ile api.js ve map.js taklit edilir; panel.js modülü geçici klasöre kopyalanır.
import test from 'node:test'
import assert from 'node:assert/strict'
import { installDom, stage } from './helpers.mjs'

const apiStub = `
export const calls = []
globalThis.__calls = calls
export async function api(path, method = 'GET', body) {
    calls.push({ path, method, body })
    return null
}
`

const setup = async () => {
    globalThis.location = { protocol: 'http:' }
    globalThis.window = {}
    installDom()
    globalThis.document.addEventListener = () => {}
    const mod = await stage(new URL('../../../frontend/panel.js', import.meta.url), {
        "'./api.js'": "'./api.mjs'",
        "'./map.js'": "'./map.mjs'"
    }, { 'api.mjs': apiStub, 'map.mjs': 'export const land=""' })
    mod.__setTestState({ aidRequests: [], d: [] }, { id: 1, role: 'operator' })
    return mod
}

test('staff sees all aid requests with details', async () => {
    const mod = await setup()
    mod.__setTestState(
        { aidRequests: [{ id: 1, disaster_id: 7, user_id: 3, item: 'Su', quantity: 100, unit: 'adet', priority: 'yuksek', status: 'bekliyor', created_at: '2026-12-21T10:00:00' }], d: [{ id: 7, title: 'Deprem', location: 'Hatay' }] },
        { id: 1, role: 'operator' }
    )
    const html = mod.aidRequestsPage()
    assert.ok(html.includes('Su'))
    assert.ok(html.includes('Hatay'))
    assert.ok(html.includes('Yüksek'))
    assert.ok(html.includes('Bekliyor'))
    assert.ok(html.includes('100'))
    assert.ok(html.includes('adet'))
})

test('ekip_uyesi sees only their own requests', async () => {
    const mod = await setup()
    mod.__setTestState(
        {
            aidRequests: [
                { id: 1, disaster_id: 7, user_id: 3, item: 'Su', quantity: 100, unit: 'adet', priority: 'yuksek', status: 'bekliyor', created_at: '2026-12-21T10:00:00' },
                { id: 2, disaster_id: 7, user_id: 99, item: 'Battaniye', quantity: 50, unit: 'adet', priority: 'orta', status: 'bekliyor', created_at: '2026-12-21T11:00:00' }
            ],
            d: [{ id: 7, title: 'Deprem', location: 'Hatay' }]
        },
        { id: 3, role: 'ekip_uyesi' }
    )
    const html = mod.aidRequestsPage()
    assert.ok(html.includes('Su'))
    assert.ok(!html.includes('Battaniye'))
})

test('staff sees approve and reject buttons for pending requests', async () => {
    const mod = await setup()
    mod.__setTestState(
        { aidRequests: [{ id: 1, disaster_id: 7, user_id: 3, item: 'Su', quantity: 100, unit: 'adet', priority: 'yuksek', status: 'bekliyor', created_at: '2026-12-21T10:00:00' }], d: [{ id: 7, title: 'Deprem', location: 'Hatay' }] },
        { id: 1, role: 'operator' }
    )
    const html = mod.aidRequestsPage()
    assert.ok(html.includes('aid:decide:1:onaylandi'))
    assert.ok(html.includes('aid:decide:1:reddedildi'))
    assert.ok(!html.includes('aid:decide:1:karsilandi'))
})

test('staff sees fulfill button for approved requests', async () => {
    const mod = await setup()
    mod.__setTestState(
        { aidRequests: [{ id: 1, disaster_id: 7, user_id: 3, item: 'Su', quantity: 100, unit: 'adet', priority: 'yuksek', status: 'onaylandi', created_at: '2026-12-21T10:00:00' }], d: [{ id: 7, title: 'Deprem', location: 'Hatay' }] },
        { id: 1, role: 'operator' }
    )
    const html = mod.aidRequestsPage()
    assert.ok(html.includes('aid:decide:1:karsilandi'))
    assert.ok(!html.includes('aid:decide:1:onaylandi'))
    assert.ok(!html.includes('aid:decide:1:reddedildi'))
})

test('ekip_uyesi sees no action buttons', async () => {
    const mod = await setup()
    mod.__setTestState(
        { aidRequests: [{ id: 1, disaster_id: 7, user_id: 3, item: 'Su', quantity: 100, unit: 'adet', priority: 'yuksek', status: 'bekliyor', created_at: '2026-12-21T10:00:00' }], d: [{ id: 7, title: 'Deprem', location: 'Hatay' }] },
        { id: 3, role: 'ekip_uyesi' }
    )
    const html = mod.aidRequestsPage()
    assert.ok(!html.includes('aid:decide:1:onaylandi'))
    assert.ok(!html.includes('aid:decide:1:reddedildi'))
    assert.ok(!html.includes('aid:decide:1:karsilandi'))
})

test('empty list shows placeholder', async () => {
    const mod = await setup()
    mod.__setTestState({ aidRequests: [], d: [] }, { id: 1, role: 'operator' })
    const html = mod.aidRequestsPage()
    assert.ok(html.includes('Kayıt bulunamadı'))
})

test('Yeni Talep button is present', async () => {
    const mod = await setup()
    mod.__setTestState(
        { aidRequests: [], d: [{ id: 7, title: 'Deprem', location: 'Hatay' }] },
        { id: 1, role: 'operator' }
    )
    const html = mod.aidRequestsPage()
    assert.ok(html.includes('aid:new'))
    assert.ok(html.includes('Yeni Talep'))
})
