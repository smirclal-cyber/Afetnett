const KEY = 'afetnet-token'

export function getToken() {
    try {
        return sessionStorage.getItem(KEY)
    } catch {
        return null
    }
}

export function setToken(value) {
    try {
        if (value) sessionStorage.setItem(KEY, value)
        else sessionStorage.removeItem(KEY)
    } catch {}
}

let token = getToken()

export async function api(path, method = 'GET', body) {
    const headers = {}
    if (token) headers.Authorization = `Bearer ${token}`
    if (body !== undefined) headers['Content-Type'] = 'application/json'
    const r = await fetch('/api/v1' + path, {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body)
    })
    if (r.status === 204) return null
    const data = await r.json()
    if (!r.ok) {
        if (r.status === 401 && token) {
            setToken(null)
            token = null
            window.dispatchEvent(new Event('session-expired'))
        }
        throw new Error(typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail ?? data))
    }
    return data
}

export function storeToken(value) {
    setToken(value)
    token = value
}

export function clearToken() {
    setToken(null)
    token = null
}
