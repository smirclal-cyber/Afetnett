// Frontend modül testleri için ortak yardımcılar.
// jsdom bağımlılığı yok: küçük bir DOM taklidi kurulur ve modüller geçici klasöre
// kopyalanıp bağımlılıkları taklit modüllere yönlendirilir.
import { mkdtemp, readFile, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'

export class El {
    constructor(tag) {
        this.tag = tag
        this.children = []
        this.attributes = {}
        this.value = ''
        this.textContent = undefined
    }
    append(child) { this.children.push(child) }
    setAttribute(k, v) { this.attributes[k] = v }
    querySelector() { return new El('button') }
    replaceChildren() { this.children = [] }
}

let shared = null

export function installDom() {
    // ui.js `view`'i modül yüklenirken bir kez yakalar; bu yüzden her testte
    // aynı örnek yeniden kullanılır ve içeriği sıfırlanır.
    if (!shared) shared = { view: new El('section'), message: new El('p') }
    shared.view.replaceChildren()
    shared.message.textContent = undefined
    globalThis.document = {
        createElement: tag => new El(tag),
        querySelector: selector => (selector === '#view' ? shared.view : shared.message)
    }
    return shared
}

/** Kaynak modülü geçici klasöre kopyalar; verilen metin değişimlerini uygular. */
export async function stage(sourcePath, replacements, files = {}) {
    const dir = await mkdtemp(join(tmpdir(), 'afetnet-fe-'))
    const source = await readFile(sourcePath, 'utf-8')
    let rewritten = source
    for (const [from, to] of Object.entries(replacements)) rewritten = rewritten.split(from).join(to)
    const name = 'module.mjs'
    await writeFile(join(dir, name), rewritten)
    for (const [file, content] of Object.entries(files)) await writeFile(join(dir, file), content)
    return import(pathToFileURL(join(dir, name)).href + '?t=' + Date.now())
}
