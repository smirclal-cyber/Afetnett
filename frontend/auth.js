import {api, storeToken, clearToken} from './api.js'
import {view, el, field, form, message} from './ui.js'

export function auth(register, onLogin) {
    view.replaceChildren()
    el('h1', register ? 'Kayıt ol' : 'Giriş yap', view)
    const f = form(view, register ? 'Kayıt ol' : 'Giriş yap', async data => {
        if (register) {
            await api('/auth/register', 'POST', data)
            auth(false, onLogin)
            message('Kayıt başarılı. Giriş yapabilirsiniz.')
        } else {
            const r = await api('/auth/login', 'POST', data)
            storeToken(r.access_token)
            try {
                await onLogin(await api('/auth/me'))
            } catch (e) {
                clearToken()
                throw e
            }
        }
    })
    if (register) field(f, 'name', 'Ad soyad', 'text', 120)
    field(f, 'email', 'E-posta', 'email', 254)
    field(f, 'password', 'Şifre', 'password', 128, register ? 12 : 1)
    f.append(f.querySelector('button'))
}
