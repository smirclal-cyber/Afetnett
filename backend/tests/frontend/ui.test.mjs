// UI yardımcıları (frontend/ui.js) testleri: el, button, select, field, form.
// jsdom yok; document/FormData küçük bir taklit DOM ile sağlanır.
import test from 'node:test'
import assert from 'node:assert/strict'

class El {
    constructor(tag) {
        this.tag = tag
        this.children = []
        this.attributes = {}
        this.value = ''
    }
    append(child) { this.children.push(child) }
    setAttribute(k, v) { this.attributes[k] = v }
    querySelector() { return new El('button') }
}
globalThis.document = { createElement: tag => new El(tag), querySelector: () => new El('div') }
globalThis.FormData = class { constructor() {} }

const { el, button, select, field, form, message } = await import('../../../frontend/ui.js')

test('el creates element with text and appends to parent', () => {
    const parent = new El('section')
    const e = el('h2', 'Başlık', parent)
    assert.equal(e.tag, 'h2')
    assert.equal(e.textContent, 'Başlık')
    assert.deepEqual(parent.children, [e])
})

test('button catches async errors and re-enables itself', async () => {
    const parent = new El('div')
    const b = button(parent, 'Dene', async () => { throw new Error('boom') })
    assert.equal(b.type, 'button')
    await b.onclick()
    assert.equal(b.disabled, false)
})

test('select fills options and keeps current value', () => {
    const s = select(new El('div'), 'rol', [['a', 'A'], ['b', 'B']], 'b')
    assert.equal(s.name, 'rol')
    assert.equal(s.value, 'b')
    assert.equal(s.children.length, 2)
    assert.equal(select(new El('div'), 'x', [['a', 'A']]).value, 'a')
})

test('field builds textarea without type and input with limits', () => {
    const ta = field(new El('form'), 'aciklama', 'Açıklama', 'textarea', 5000, 1, 'eski')
    assert.equal(ta.tag, 'textarea')
    assert.equal(ta.value, 'eski')
    const i = field(new El('form'), 'email', 'E-posta', 'email', 254)
    assert.equal(i.type, 'email')
    assert.equal(i.required, true)
    assert.equal(i.maxLength, 254)
})

test('form prevents default and submits FormData entries', async () => {
    const seen = []
    globalThis.FormData = class { constructor() {} entries() { return [['a', '1']] } [Symbol.iterator]() { return [['a', '1']][Symbol.iterator]() } }
    const f = form(new El('section'), 'Gönder', async data => seen.push(data))
    assert.equal(f.children[0].type, 'submit')
    await f.onsubmit({ preventDefault() {} })
    assert.deepEqual(seen, [{ a: '1' }])
})

test('message writes to the status element', () => {
    const target = new El('p')
    globalThis.document.querySelector = () => target
    message('hata')
    assert.equal(target.textContent, 'hata')
})
