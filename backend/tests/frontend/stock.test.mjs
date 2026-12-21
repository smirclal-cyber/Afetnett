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
    mod.__setTestState({ stockLevels: [], stockAlerts: [], stockMovements: [] }, { id: 1, role: 'operator' })
    return mod
}

test('ekip_uyesi cannot access stock management page', async () => {
    const mod = await setup()
    mod.__setTestState({ stockLevels: [], stockAlerts: [], stockMovements: [] }, { id: 3, role: 'ekip_uyesi' })
    const html = mod.stockPage()
    assert.ok(html.includes('admin, yonetici ve operator'))
    assert.ok(!html.includes('stock:in'))
    assert.ok(!html.includes('stock:out'))
})

test('staff sees stock levels, critical badge and movement history', async () => {
    const mod = await setup()
    mod.__setTestState(
        {
            stockLevels: [
                { id: 1, warehouse: 'Ana Depo', item: 'Su', unit: 'adet', quantity: 10, threshold: 20, version: 1 },
                { id: 2, warehouse: 'Buca Depo', item: 'Battaniye', unit: 'adet', quantity: 50, threshold: 10, version: 1 }
            ],
            stockAlerts: [
                { id: 1, warehouse: 'Ana Depo', item: 'Su', unit: 'adet', quantity: 10, threshold: 20, version: 1 }
            ],
            stockMovements: [
                { id: 10, warehouse: 'Ana Depo', item: 'Su', kind: 'giris', delta: 25, before_qty: 0, after_qty: 25, reference: 'demo_in_001', created_at: '2026-12-21T12:00:00' }
            ]
        },
        { id: 1, role: 'operator' }
    )
    const html = mod.stockPage()
    assert.ok(html.includes('Ana Depo'))
    assert.ok(html.includes('Su'))
    assert.ok(html.includes('Battaniye'))
    assert.ok(html.includes('KRİTİK'))
    assert.ok(html.includes('Normal'))
    assert.ok(html.includes('demo_in_001'))
    assert.ok(html.includes('Kritik Stok Uyarıları (1)'))
})

test('manager sees warehouse, product and count buttons', async () => {
    const mod = await setup()
    mod.__setTestState(
        {
            stockLevels: [{ id: 1, warehouse: 'Ana Depo', item: 'Su', unit: 'adet', quantity: 100, threshold: 20, version: 1 }],
            stockAlerts: [],
            stockMovements: []
        },
        { id: 1, role: 'admin' }
    )
    const html = mod.stockPage()
    assert.ok(html.includes('stock:in'))
    assert.ok(html.includes('stock:out'))
    assert.ok(html.includes('stock:count'))
    assert.ok(html.includes('stock:warehouse'))
    assert.ok(html.includes('stock:product'))
})

test('operator does not see manager-only buttons', async () => {
    const mod = await setup()
    mod.__setTestState(
        {
            stockLevels: [{ id: 1, warehouse: 'Ana Depo', item: 'Su', unit: 'adet', quantity: 100, threshold: 20, version: 1 }],
            stockAlerts: [],
            stockMovements: []
        },
        { id: 2, role: 'operator' }
    )
    const html = mod.stockPage()
    assert.ok(html.includes('stock:in'))
    assert.ok(html.includes('stock:out'))
    assert.ok(!html.includes('stock:count'))
    assert.ok(!html.includes('stock:warehouse'))
    assert.ok(!html.includes('stock:product'))
})

test('empty stock tables show placeholders', async () => {
    const mod = await setup()
    mod.__setTestState({ stockLevels: [], stockAlerts: [], stockMovements: [] }, { id: 1, role: 'yonetici' })
    const html = mod.stockPage()
    assert.ok(html.includes('Stok kaydı bulunamadı.'))
    assert.ok(html.includes('Henüz stok hareketi yok.'))
    assert.ok(!html.includes('Kritik Stok Uyarıları'))
})
