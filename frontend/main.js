import {api, getToken, clearToken} from './api.js'
import {view, el, button, message} from './ui.js'
import {auth} from './auth.js'
import {users} from './users.js'
import {disasters} from './disasters.js'
import {reports} from './reports.js'

const nav = document.querySelector('#nav')

function home(me) {
    view.replaceChildren()
    el('h1', `Hoş geldiniz, ${me.name}`, view)
    el('p', `Rol: ${me.role}. Menüden işlem seçebilirsiniz.`, view)
}

function logged(me) {
    nav.replaceChildren()
    button(nav, 'Operasyon paneli', () => import('./panel.js?v=10').then(m => m.openPanel(me)).catch(e => { console.error(e); alert('Panel hatasi: ' + (e.stack || e.message || e)); }))
    button(nav, 'Ana sayfa', () => home(me))
    if (['admin', 'yonetici'].includes(me.role)) button(nav, 'Kullanıcılar', () => users(me))
    button(nav, 'Afetler', () => disasters(me))
    button(nav, 'İhbarlar', () => reports(me))
    button(nav, 'Çıkış', () => {
        clearToken()
        start()
        message('Çıkış yapıldı.')
    })
    home(me)
}

function start() {
    nav.replaceChildren()
    button(nav, 'Giriş', () => auth(false, logged))
    button(nav, 'Kayıt', () => auth(true, logged))
    button(nav, 'Örnek veri paneli (salt okunur)', () => import('./panel.js?v=10').then(m => m.openDemo()))
    auth(false, logged)
}

window.addEventListener('session-expired', () => {
    start()
    message('Oturum sona erdi. Yeniden giriş yapın.')
})

// Sayfa yenilendiğinde sessionStorage'daki jetonla oturumu geri yükle.
if (getToken()) {
    api('/auth/me')
        .then(logged)
        .catch(() => start())
} else {
    start()
}
