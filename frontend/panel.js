import {
    api
} from './api.js'
import {
    land
} from './map.js'
const icons = {
    home: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
    map: 'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2z M9 3v16 M15 5v16',
    priority: 'M4 18v-5 M10 18V9 M16 18V4 M2 21h20',
    team: 'M3 21v-2a6 5 0 0 1 12 0v2 M13 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M17 5a4 4 0 0 1 0 7 M18 15q4 1 4 6',
    report: 'M5 2h9l5 5v15H5z M14 2v6h5 M9 12h6 M9 16h6',
    bell: 'M4 17h16l-2-3V9a6 6 0 0 0-12 0v5z M10 20q2 3 4 0 M12 2v1',
    book: 'M2 4q5-2 10 1 5-3 10-1v16q-5-2-10 1-5-3-10-1z M12 5v16',
    alert: 'M12 3L2 21h20z M12 10v4 M12 17v.2',
    box: 'M3 7l9-5 9 5v10l-9 5-9-5z M3 7l9 5 9-5 M12 12v10 M7 5l9 5',
    radio: 'M14 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0 M8 7q-5 5 0 10 M16 7q5 5 0 10 M5 4q-8 8 0 16 M19 4q8 8 0 16',
    refresh: 'M20 10a8 8 0 1 0-2 8 M20 4v6h-6',
    menu: 'M3 6h18M3 12h18M3 18h18',
    expand: 'M4 10V4h6 M14 4h6v6 M20 14v6h-6 M10 20H4v-6',
    task: 'M3 4h18v16H3z M7 12l3 3 7-7',
    exit: 'M12 4H4v16h8 M10 12h12l-5 5 M22 12l-5-5',
    stock: 'M3 3v18h18V3H3z M6 6h12v12H6z M9 9h6v2H9z M9 12h6v2H9z M15 15h-6v-2h6z'
}
const ico = k => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="${icons[k]}"/></svg>`
const pages = ['Genel bakış', 'Operasyon haritası', 'Önceliklendirme', 'Ekip ve görevler', 'Raporlar', 'Bildirimler', 'Kullanım kılavuzu', 'Yardım Talepleri', 'Stok Yönetimi']
const symbols = Object.keys(icons),
    colors = ['#ed4f5f', '#f59834', '#4484ed', '#08a38c', '#72839a'],
    levels = ['Yüksek', 'Orta', 'Düşük', 'Puansız']
const esc = x => String(x ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", "&#39;")
const $ = q => document.querySelector(q),
    level = n => n == null ? 3 : n >= 75 ? 0 : n >= 50 ? 1 : 2
const btn = (a, t, c = '', title = '') => `<button type="button" data-action="${esc(a)}" class="${c}" ${title?'aria-label="'+title+'" title="'+title+'"':''}>${t}</button>`
const pill = (t, c = colors[3]) => `<span class="badge" style="color:${c};background:${c}14">${esc(t)}</span>`
const head = (t, b = '') => `<div class="head row"><h2 class="grow">${t}</h2>${b}</div>`
const empty = t => `<p class="empty">${t}</p>`
const status = {
    atandi: 'Atandı',
    devam_ediyor: 'Devam ediyor',
    tamamlandi: 'Tamamlandı',
    iptal: 'İptal',
    bekliyor: 'Bekliyor',
    inceleniyor: 'İnceleniyor',
    reddedildi: 'Reddedildi',
    onaylandi: 'Onaylandı'
}
const sample = () => {
    const events = [
        ['Hatay', 36.2, 36.16, 'Deprem', 94],
        ['Rize', 41.02, 40.52, 'Sel', 86],
        ['Muğla', 37.2, 28.36, 'Orman yangını', 78],
        ['Malatya', 38.36, 38.31, 'Deprem', 69],
        ['Bursa', 40.19, 29.06, 'Sel', 55],
        ['Van', 38.49, 43.38, 'Çığ', 49],
        ['Bolu', 40.73, 31.6, 'Heyelan', 37],
        ['Antalya', 36.89, 30.71, 'Orman yangını', 31],
        ['Sivas', 39.75, 37.02, 'Deprem', 19],
        ['İzmir', 38.42, 27.14, 'Sel', 12],
        ['Samsun', 41.3, 36.33, 'Sel', 10],
        ['Konya', 37.87, 32.49, 'Fırtına', 8]
    ]
    let d = events.map(([location, lat, lon, category, score], i) => ({
        id: i + 1,
        location,
        lat,
        lon,
        title: category,
        category,
        score,
        day: '2026-12-' + (18 - Math.floor(i / 2))
    }))
    let r = [
        ['Ankara', 39.92, 32.85],
        ['İstanbul', 41, 28.97],
        ['Kayseri', 38.72, 35.48],
        ['Adana', 37, 35.32],
        ['Erzurum', 39.9, 41.27],
        ['Diyarbakır', 37.9, 40.22],
        ['Çanakkale', 40.15, 26.4],
        ['Tokat', 40.31, 36.55]
    ].map(([location, lat, lon], i) => ({
        id: i + 1,
        location,
        lat,
        lon,
        title: 'Saha ihbarı',
        category: 'İhbar',
        day: '2026-12-18',
        status: 'bekliyor'
    }))
    let teams = ['Atlas', 'Poyraz', 'Kuzey', 'Ufuk', 'Işık', 'Güney', 'Deniz', 'Bulut', 'Mavi', 'Şafak'].map((name, i) => ({
        id: i + 1,
        name,
        specialty: ['Arama kurtarma', 'Lojistik', 'Sağlık'][i % 3],
        member_ids: [i + 1],
        disaster_id: i < 6 ? i + 1 : null
    }))
    return {
        d,
        r,
        teams,
        users: teams.map(t => ({
            id: t.id,
            name: 'Saha üyesi ' + t.id,
            role: 'ekip_uyesi'
        })),
        stock: [
            ['Su', 'Hatay', 160, 250],
            ['Battaniye', 'Rize', 45, 100],
            ['Hijyen seti', 'Muğla', 70, 80]
        ].map(([item, warehouse, quantity, threshold], i) => ({
            id: i + 1,
            item,
            warehouse,
            quantity,
            threshold
        })),
        tasks: teams.slice(0, 5).map((t, i) => ({
            id: i + 1,
            team_id: t.id,
            disaster_id: t.disaster_id,
            title: ['Bölge taraması', 'Malzeme dağıtımı', 'Mobil sağlık noktası', 'Saha kontrolü', 'Depo hazırlığı'][i],
            status: i < 2 ? 'devam_ediyor' : 'atandi',
            history: ['atandi', ...(i < 2 ? ['devam_ediyor'] : [])]
        }))
    }
}
let me, demo, state, page = 0,
    filter = {},
    timer, zoom = 1,
    dx = 0,
    dy = 0,
    read = [],
    busy = false,
    readonly = false
export function __setTestState(s, m) { state = s; me = m }
const manager = () => ['admin', 'yonetici'].includes(me.role),
    staff = () => manager() || me.role === 'operator'
const key = () => 'afetnet-read-' + (demo ? 'demo' : me.id)
const get = (arr, id) => arr.find(o => o.id == id)
const eventName = o => o ? o.location + ' · ' + o.title : 'Atama yok'
const ranked = () => [...state.d].sort((a, b) => (b.score ?? -1) - (a.score ?? -1))

let historyItems = new Map(),
    originalNodes;

function notices() {
    let active = [...state.tasks.map(t => ({
        key: 't' + t.id,
        title: 'Görev atandı · ' + t.title,
        sub: get(state.teams, t.team_id)?.name + ' • ' + status[t.status],
        go: 'page:3'
    })), ...state.stock.map(s => ({
        key: 's' + s.id + '-' + s.quantity,
        title: 'Kritik stok · ' + s.item,
        sub: s.warehouse + ' • ' + s.quantity + ' kaldı, eşik ' + s.threshold,
        go: 'page:0'
    }))]
    const ids = new Set(active.map(x => x.key))
    for (const n of active) historyItems.set(n.key, n)
    return [...active, ...[...historyItems.values()].filter(n => !ids.has(n.key)).map(n => ({
        ...n,
        sub: "Geçmiş · " + n.sub
    }))]
}
async function sync() {
    if (demo) return
    let [d, r, teams, tasks, stockLevels, stockAlerts, stockMovements, priorities, places, users, kpi, report, aidRequests] = await Promise.all(['/disasters', '/reports', '/teams', '/tasks', staff() && '/stock/levels', staff() && '/stock/alerts', staff() && '/stock/movements', staff() && '/priorities', staff() && '/locations', manager() && '/users', staff() && '/dashboard/kpis', '/analytics/disasters-summary', '/aid-requests'].map(p => p ? api(p) : []))
    for (let [list, k] of [
            [d, 'disaster_id'],
            [r, 'report_id']
        ])
        for (let o of list) {
            let p = places.find(x => x[k] === o.id);
            if (p) Object.assign(o, {
                lat: p.lat,
                lon: p.lon,
                day: p.day,
                category: p.category
            });
            if (list === r) o.title = o.description;
            else Object.assign(o, {
                score: priorities.find(x => x.disaster_id === o.id)?.score,
                factors: priorities.find(x => x.disaster_id === o.id)?.factors
            })
        }
    state = {
        d,
        r,
        teams,
        tasks,
        stockLevels,
        stockAlerts,
        stockMovements,
        users,
        kpi,
        report,
        aidRequests
    }
}

function toast(t) {
    let n = $('#toast');
    n.textContent = t;
    n.hidden = false;
    clearTimeout(timer);
    timer = setTimeout(() => n.hidden = true, 3300)
}

Object.assign(icons, {
    search: 'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',
    calendar: 'M4 5h16v16H4zM8 3v5M16 3v5M4 11h16',
    plus: 'M12 5v14M5 12h14',
    next: 'M9 6l6 6-6 6',
    arrow: 'M4 12h16m-6-6 6 6-6 6',
    locate: 'M12 2v4m0 12v4M2 12h4m12 0h4M19 12a7 7 0 1 1-14 0 7 7 0 1 1 14 0M12 12h.1',
    earthquake: 'M2 12h5l3-8 4 16 3-8h5',
    flood: 'M2 7q3-3 6 0t6 0 7 0M2 12q3-3 6 0t6 0 7 0M2 17q3-3 6 0t6 0 7 0',
    fire: 'M12 22C1 21 4 10 8 8q-1 4 2 4 4-4 1-10 8 4 8 12 0 6-7 8Z M12 21q-4-2 1-7 4 5-1 7Z',
    mountain: 'M2 19 9 5l4 8 3-5 6 11ZM7 10l2 2 2-2',
    pin: 'M12 22S4 14 4 10a8 8 0 1 1 16 0c0 4-8 12-8 12ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
    stack: 'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
    close: 'M6 6l12 12M6 18 18 6'
})
const brand = `<svg viewBox="0 0 42 42" aria-hidden="true"><path fill="#39ddc5" d="M21 2 41 37H31L21 19 11 37H1Z"/><path fill="#fff" d="M21 25 28 37H14Z"/></svg>`
const eventIcon = o => ico(({
    'Deprem': 'earthquake',
    'Orman yangını': 'fire',
    'Sel': 'flood',
    'Çığ': 'mountain',
    'Heyelan': 'mountain'
})[category(o)] || 'alert')
const orderBadge = o => `<span class="grade l${level(o.score)}"><i></i>${levels[level(o.score)]}</span>`
const detail = (n, go) => btn('page:' + go, n + ico('arrow'), 'link')
let layer = 'all'
const miniHistory = [
    [4, 5, 5, 7, 6, 8, 8, 7, 10, 9, 10, 12],
    [4, 3, 5, 4, 6, 5, 5, 7, 6, 9, 7, 8],
    [3, 3, 4, 4, 3, 5, 4, 6, 5, 5, 6, 6],
    [6, 5, 6, 5, 4, 5, 3, 3, 4, 2, 4, 3]
]

function trend(i, value) {
    if (!demo) return ''
    const y = miniHistory[i].slice();
    y[y.length - 1] = value
    let high = Math.max(...y),
        low = Math.min(...y)
    let ys = y.map(n => 32 - 26 * (n - low) / (high - low || 1)),
        curve = 'M0 ' + ys[0]
    for (let j = 1; j < ys.length; j++) curve += ` C${j*10-5} ${ys[j-1]} ${j*10-5} ${ys[j]} ${j*10} ${ys[j]}`
    return `<svg class="trend" viewBox="-2 0 118 43" aria-label="Örnek değişim grafiği"><title>Örnek seri · ${y.join(' → ')}</title><defs><linearGradient id="area${i}" x2="0" y2="1"><stop stop-color="currentColor" stop-opacity=".21"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></linearGradient></defs><path fill="url(#area${i})" d="${curve} V43 H0 Z"/><path d="${curve}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/><circle cx="110" cy="${ys.at(-1)}" r="3" fill="currentColor"/></svg>`
}

// Public earthquake feeds are read-only and never written to project tables.
const snapshotMode = !['http:', 'https:'].includes(location.protocol)
const savedAfad = window.afadSnapshot
const feeds = {
    afad: {
        label: 'AFAD',
        url: '/api/v1/earthquakes/afad',
        credit: '<a href="https://deprem.afad.gov.tr/map" target="_blank" rel="noreferrer">AFAD Deprem Dairesi Başkanlığı</a> · Son 100 kayıt'
    },
    kandilli: {
        label: 'Kandilli',
        url: 'https://api.orhanaydogdu.com.tr/deprem/kandilli/live?limit=500',
        credit: '<a href="https://www.koeri.boun.edu.tr/scripts/lst0.asp" target="_blank" rel="noreferrer">Kandilli Rasathanesi</a> · <a href="https://api.orhanaydogdu.com.tr/deprem/api-docs/" target="_blank" rel="noreferrer">Orhan Aydoğdu API</a>'
    },
    usgs: {
        label: 'USGS',
        url: 'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson',
        credit: '<a href="https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php" target="_blank" rel="noreferrer">USGS Earthquake Hazards Program</a>'
    }
}
const trDate = new Intl.DateTimeFormat('tr-TR', {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
    timeZone: 'Europe/Istanbul'
})
const trTime = new Intl.DateTimeFormat('tr-TR', {
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    timeZone: 'Europe/Istanbul'
})
const formatM = m => m.toFixed(1).replace('.', ',')
const colorM = m => m >= 4 ? '#d73350' : m >= 3 ? '#e37514' : m >= 2 ? '#137cd9' : '#007f73'
let mode = 'records',
    baseLayer = 'local',
    source = 'afad',
    hours = 24,
    minMag = 0,
    orderBy = 'recent'
let atlas, tiles, pins, poller, request, resizeObserver, feedData = null,
    failed = false,
    shown = [],
    dots = [],
    memoryView = null,
    focusProject = null
const area = [
    [34, 24],
    [44, 46]
]

function readQuakes(data, src, now) {
    if (src === 'afad') {
        if (!Array.isArray(data.events) || !Number.isFinite(data.asOf) || data.asOf > now + 300000) throw Error('AFAD yanıtı geçersiz')
        const events = data.events.filter(o => Number.isFinite(o.time) && Number.isFinite(o.mag) && o.lon >= 24 && o.lon <= 46 && o.lat >= 34 && o.lat <= 44).map(o => ({
            ...o,
            name: o.title
        }))
        return {
            src,
            events,
            asOf: data.asOf,
            downloaded: now
        }
    }
    const us = src === 'usgs',
        rows = us ? data.features : data.result
    if (!Array.isArray(rows) || (!us && data.status !== true) || (us && data.type !== 'FeatureCollection')) throw Error('Geçersiz veri')
    const asOf = us ? data.metadata?.generated : Date.parse(String(data.metadata?.date_ends).replace(' ', 'T') + '+03:00')
    if (!Number.isFinite(asOf) || asOf > now + 300000 || asOf < 1e12) throw Error('Geçersiz kaynak zamanı')
    let events = [],
        seen = new Set(),
        valid = 0
    for (const item of rows) {
        if (!item) continue
        const [lon, lat, depth] = (us ? item.geometry : item.geojson)?.coordinates || []
        const p = us ? item.properties : item
        if (!p || !Number.isFinite(p.mag) || !Number.isFinite(lon) || !Number.isFinite(lat)) continue
        const time = us ? p.time : p.created_at * 1000
        if (!Number.isFinite(time) || time < 1e12 || time > now + 300000) continue
        valid++
        if (us && p.type !== 'earthquake') continue
        if (lon < 24 || lon > 46 || lat < 34 || lat > 44) continue
        const id = String((us ? item.id : p.earthquake_id) || [time, lat, lon])
        if (seen.has(id)) continue
        seen.add(id)
        const name = String((us ? p.place : p.title) || 'Konum belirtilmedi').slice(0, 180)
        events.push({
            id,
            time,
            lon,
            lat,
            depth: us ? depth : p.depth,
            mag: p.mag,
            name
        })
    }
    if (rows.length && !valid) throw Error('Satırlar okunamadı')
    return {
        events,
        asOf,
        downloaded: now,
        src
    }
}

function teardownAtlas() {
    clearInterval(poller)
    request?.abort()
    request = null
    resizeObserver?.disconnect()
    if (atlas) atlas.remove()
    atlas = tiles = pins = null
    dots = [];
    shown = []
}

function mapTabs() {
    return `<div class="mapTabs">${[['records','map','Kayıtlar'],['field','stack','Saha haritası'],['quake','earthquake','Son depremler']].map(([k,s,n])=>btn('mode:'+k,ico(s)+n,mode===k?'activeTab':'')).join('')}</div>`
}

function mapPage() {
    if (mode === 'records') return mapTabs() + recordPage()
    const q = mode === 'quake'
    const options = (pairs, value) => pairs.map(([k, v]) => `<option value="${k}" ${value==k?'selected':''}>${v}</option>`).join('')
    return mapTabs() + `<div class="atlasTools">
 ${q?`<label>Kaynak<select id="provider">${options([['afad',snapshotMode?'AFAD · Arşiv':'AFAD'],['kandilli','Kandilli'],['usgs','USGS']],source)}</select></label>
 <label>Zaman<select id="period">${options([[1,'Son 1 saat'],[6,'Son 6 saat'],[12,'Son 12 saat'],[24,'Son 24 saat']],hours)}</select></label>
 <label>Büyüklük<select id="minimum">${options([[0,'Tümü'],[2,'M ≥ 2'],[3,'M ≥ 3'],[4,'M ≥ 4'],[5,'M ≥ 5']],minMag)}</select></label>`:
 `<span class="badge">${demo?'Örnek kayıtlar':'Proje kayıtları'}</span><label>Göster<select id="kinds">${options([['all','Tüm kayıtlar'],['disaster','Afetler'],['report','İhbarlar']],'all')}</select></label>`}
 <div class="grow"></div>
 <div id="fresh" role="status"></div></div>
 <div class="atlasWrap"><div class="card globe">
 <div class="atlasTop"><div class="basemaps">${btn('base:local','Temel')+btn('base:street','Sokak')+btn('base:sat','Uydu')}</div>${btn('fit',ico('locate'),'','Türkiye’ye dön')}</div>
 <div id="atlas"></div>
 <div id="tileAlert" hidden></div>
 <div class="mapFoot">${q?`<b>Büyüklük</b>${[[1,'< 2'],[2,'2 – 2,9'],[3,'3 – 3,9'],[4,'≥ 4']].map(([m,n])=>`<span><i style="color:${colorM(m)}"></i>${n}</span>`).join('')}`:'<span><i style="color:#d9364c"></i>Afet</span><span><i style="color:#257ae4"></i>İhbar</span>'}<small id="baseInfo"></small></div></div>
 <div class="card feedCard"><div class="head row"><h2 class="grow">${q?'Depremler':'Konumlar'} <span id="qty"></span></h2>
 ${q?`<select id="sort" aria-label="Depremleri sırala">${options([['recent','En yeni'],['max','En büyük']],orderBy)}</select>`:''}</div>
 <div id="seismicList"></div></div></div>
 <div class="feedNotes">${q?`<p id="feedCredit"></p><p>Türkiye ve çevresi (34–44° K, 24–46° D) · Saatler Türkiye saatiyle gösterilir. Kaynakların kapsamı ve yayımlama gecikmesi farklı olabilir. Erken uyarı amacı taşımaz.</p>`:'<p>Yalnızca koordinatı kaydedilmiş noktalar gösterilir. Konumları Kayıtlar ekranından düzenleyebilirsiniz.</p>'}
 <p>Çevrimiçi haritada görüntülenen bölge için EOX sunucularından harita parçaları alınır. Uydu görüntüsü 2025 mozaiğidir.</p></div>`
}

function fitCountry() {
    if (!atlas) return
    atlas.closePopup();
    markedRow(-1)
    atlas.fitBounds(area, {
        padding: [12, 14],
        animate: false
    })
}

function embeddedMap(){
    const project=lat=>180/Math.PI*Math.asinh(Math.tan(lat*Math.PI/180))
    const north=project(57),height=40*(north-project(21))
    const y=lat=>40*(north-project(lat))
    const svg=document.createElementNS("http://www.w3.org/2000/svg","svg")
    svg.setAttribute('viewBox','-640 0 2200 '+height)
    svg.setAttribute('preserveAspectRatio','none')
    const outlines=land.replaceAll('url(#terrain)','#fffdf4').replace(/(-?\d+),(-?\d+)/g,(_,x,v)=>x+','+y(44-Number(v)/52).toFixed(2))
    svg.innerHTML='<g fill-rule="evenodd">'+outlines+'</g>'
    const group=L.layerGroup([L.svgOverlay(svg,[[21,8],[57,63]],{interactive:false,attribution:'Natural Earth'})])
    for(const [name,x,lat] of [['İstanbul',28.97,41.01],['İzmir',27.14,38.42],['Ankara',32.85,39.92],['Antalya',30.71,36.89],['Samsun',36.33,41.3],['Van',43.38,38.49],['Erzurum',41.27,39.9],['Adana',35.32,37],['Sivas',37.02,39.75],['Diyarbakır',40.22,37.91]]){
      group.addLayer(L.marker([lat,x],{icon:L.divIcon({className:'city',html:name,iconSize:[70,14],iconAnchor:[35,18]}),interactive:false,keyboard:false,zIndexOffset:-2000}))
    }
    return group
}
function changeBase(which) {
    if (!atlas) return
    baseLayer = which
    if (tiles) tiles.remove()
    const sat = which === 'sat'
    $('#baseInfo').textContent = sat ? 'Sentinel-2 · 2025' : 'OpenStreetMap'
    document.querySelectorAll('.basemaps button').forEach(b => b.setAttribute('aria-pressed', b.dataset.action === 'base:' + which))
    $('#tileAlert').hidden=true
    if(which==='local'){
        $('#baseInfo').textContent='Çevrimdışı · Natural Earth'
        tiles=embeddedMap().addTo(atlas)
        return
    }
    const credit = '<a href="https://maps.eox.at/" target="_blank" rel="noreferrer">EOX Maps</a> · ' + (sat ? '<a href="https://cloudless.eox.at/" target="_blank" rel="noreferrer">EOxCloudless by EOX IT Services GmbH</a> · Contains modified Copernicus Sentinel data 2025 · <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" target="_blank" rel="noreferrer">CC BY-NC-SA 4.0</a>' : '© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap</a> contributors · Rendering © <a href="https://eox.at" target="_blank" rel="noreferrer">EOX</a> / <a href="https://github.com/mapserver/basemaps" target="_blank" rel="noreferrer">MapServer</a>')
    const layer = L.tileLayer('https://tiles.maps.eox.at/wmts/1.0.0/' + (sat ? 's2cloudless-2025' : 'osm') + '_3857/default/g/{z}/{y}/{x}.jpg', {
        attribution: credit,
        maxNativeZoom: sat ? 13 : 14,
        maxZoom: 18,
        updateWhenIdle: true,
        keepBuffer: 1,
        noWrap: true
    })
    tiles = layer
    const note = $('#tileAlert')
    let problems = 0
    note.hidden = true
    layer.on('loading', () => {
        problems = 0;
        if (tiles === layer) note.hidden = true
    })
    layer.on('tileerror',()=>{
        if(tiles!==layer)return
        setTimeout(()=>{
            if(tiles!==layer||!atlas)return
            changeBase('local')
            toast('Çevrimiçi katman yüklenemedi. Temel haritaya geçildi.')
        },0)
    })
    layer.addTo(atlas)
}

function mountAtlas() {
    let el = $('#atlas')
    if (!el) return
    atlas = L.map(el, {
        zoomControl: false,
        preferCanvas: false,
        minZoom: 3,
        maxZoom: 18,
        zoomSnap: .25,
        zoomDelta: 1,
        scrollWheelZoom: false,
        attributionControl: true,
        worldCopyJump: false
    })
    atlas.attributionControl.setPrefix(false)
    L.control.zoom({
        position: 'bottomright',
        zoomInTitle: 'Yaklaş',
        zoomOutTitle: 'Uzaklaş'
    }).addTo(atlas)
    if (memoryView) atlas.setView(memoryView.center, memoryView.zoom, {
        animate: false
    })
    else fitCountry()
    atlas.on('moveend', () => {
        if (atlas) memoryView = {
            center: atlas.getCenter(),
            zoom: atlas.getZoom()
        }
    })
    let lastWidth = el.clientWidth
    resizeObserver = new ResizeObserver(() => {
        if (!atlas || !el.isConnected) return
        if (lastWidth !== el.clientWidth) atlas.closePopup()
        lastWidth = el.clientWidth
        atlas.invalidateSize({
            pan: true,
            animate: false
        })
    })
    resizeObserver.observe(el)
    pins = L.layerGroup().addTo(atlas)
    changeBase(baseLayer)
    if (mode === 'field') {
        $('#kinds').onchange = fillMap
        fillMap()
        if (focusProject) {
            const idx = shown.findIndex(o => o.kind === focusProject.kind && o.id == focusProject.id)
            focusProject = null
            if (idx >= 0) locateRow(idx, 14)
        }
        return
    }
    $('#provider').onchange = e => {
        source = e.target.value;
        $('.title h1').textContent = snapshotMode && source === 'afad' ? 'AFAD arşivi' : 'Son depremler';
        feedData = null;
        failed = false;
        request?.abort();
        request = null;
        fillMap();
        fetchQuakes()
    }
    $('#minimum').onchange = e => {
        minMag = +e.target.value;
        fillMap()
    }
    $('#period').onchange = e => {
        hours = +e.target.value;
        fillMap()
    }
    $('#sort').onchange = e => {
        orderBy = e.target.value;
        fillMap()
    }
    fillMap()
    fetchQuakes()
    poller = setInterval(() => {
        if (!document.hidden) fetchQuakes()
    }, 60000)
}

function indicate() {
    if (!$('#fresh') || mode !== 'quake') return
    const now = Date.now(),
        old = feedData && (now - feedData.asOf > 900000 || now - feedData.downloaded > 150000)
    if (source === 'afad' && snapshotMode) {
        $('#fresh').innerHTML = '<span class="badge late">Sabit kayıt · ' + trDate.format(savedAfad.asOf) + ' ' + new Date(savedAfad.asOf).getUTCFullYear() + ' TSİ</span>'
        $('#feedCredit').innerHTML = feeds.afad.credit + ' · Arşiv görünümü. Zaman filtresi kayıt anına göredir. Güncel AFAD verisi için paketteki AFAD.py dosyasını çalıştırın.'
        return
    }
    const note = request ? 'Güncelleniyor…' : failed ? (feedData ? 'Bağlantı kesildi · Son alınan veri' : 'Kaynağa ulaşılamadı') : old ? 'Gecikmiş veri' : feedData ? 'Son kontrol ' + trTime.format(feedData.downloaded) : 'Bağlanıyor…'
    $('#fresh').innerHTML = `<span class="badge ${failed||old?'late':''}"><i></i>${note}</span>`
    $('#feedCredit').innerHTML = feeds[source].credit + ' · ' + (feedData ? (source === 'afad' ? 'Veri alımı ' : 'Kaynak zamanı ') + trDate.format(feedData.asOf) + ' · ' : '') + 'Sayfa açıkken 60 saniyede bir kontrol edilir.'
}
async function fetchQuakes() {
    if (mode !== 'quake' || !atlas || request) return
    if (snapshotMode && source === 'afad') {
        feedData = readQuakes(savedAfad, source, savedAfad.asOf)
        failed = false
        fillMap()
        return
    }
    const ctrl = new AbortController(),
        src = source
    request = ctrl
    indicate()
    const timer = setTimeout(() => ctrl.abort(), 14000)
    try {
        const res = await fetch(feeds[src].url, {
            signal: ctrl.signal,
            cache: 'no-store',
            credentials: 'omit',
            referrerPolicy: 'no-referrer'
        })
        if (!res.ok) throw Error('HTTP ' + res.status)
        const data = readQuakes(await res.json(), src, Date.now())
        if (request !== ctrl) return
        if (feedData && feedData.asOf > data.asOf) throw Error('Eski yanıt')
        feedData = data;
        failed = false
    } catch (e) {
        if (request === ctrl) failed = true
    } finally {
        clearTimeout(timer)
        if (request === ctrl) {
            request = null;
            fillMap()
        }
    }
}

function markedRow(i) {
    document.querySelectorAll('.quakeRow').forEach((item, k) => item.classList.toggle('selected', k === i))
}

function locateRow(i, z) {
    if (!Number.isInteger(i) || !dots[i]) return
    if (innerWidth <= 850) $('#atlas').scrollIntoView({
        block: 'center'
    })
    atlas.setView(dots[i].getLatLng(), z || Math.max(9, atlas.getZoom()), {
        animate: false
    })
    dots[i].openPopup()
    markedRow(i)
}

function fillMap() {
    if (!atlas) return
    const q = mode === 'quake',
        now = source === 'afad' && snapshotMode ? savedAfad.asOf : Date.now()
    const list = $('#seismicList'),
        scroll = list.scrollTop
    const open = dots.findIndex(o => o.isPopupOpen())
    const selected = open >= 0 ? shown[open]?.id : null
    pins.clearLayers()
    if (q) {
        indicate()
        shown = (feedData?.events || []).filter(o => o.time <= now + 60000 && o.time >= now - hours * 3600000 && (minMag === 0 || o.mag >= minMag)).sort((a, b) => (orderBy === 'max' ? b.mag - a.mag : 0) || b.time - a.time)
    } else {
        const type = $('#kinds').value
        shown = points().filter(o => (type === 'all' || type === o.kind) && Number.isFinite(o.lat) && Number.isFinite(o.lon))
    }
    $('#qty').textContent = feedData || !q ? shown.length : '—'
    const summaries = []
    dots = shown.map((o, i) => {
        const c = q ? colorM(o.mag) : o.kind === 'report' ? '#257ae4' : '#d9364c'
        const name = q ? o.name : eventName(o)
        const mag = q ? (o.magType ? esc(o.magType) : 'M') + ' ' + formatM(o.mag) : o.kind === 'report' ? 'İhbar' : 'Afet'
        const depth = Number.isFinite(o.depth) ? formatM(o.depth) + ' km' : 'Bilinmiyor'
        const sub = q ? trDate.format(o.time) + ' · ' + depth : esc(o.day || 'Tarih yok')
        const point = [o.lat, o.lon]
        const detail = q ? `${feeds[source].label} · ${trDate.format(o.time)} TSİ<br>Derinlik ${depth}${source==='afad'?'<br>AFAD #'+esc(o.id):''}` : sub
        const href = `https://www.openstreetmap.org/?mlat=${o.lat}&mlon=${o.lon}#map=16/${o.lat}/${o.lon}`
        const popup = `<div class="quakePopup"><span style="color:${c}">${mag}</span><h3>${esc(name)}</h3>${detail}<small>${o.lat.toFixed(4)}°, ${o.lon.toFixed(4)}°</small>
  <a href="${href}" target="_blank" rel="noreferrer">Sokak ayrıntısını aç ↗</a></div>`
        const size = q ? Math.max(12, Math.min(34, 9 + o.mag * 4)) : 19
        const icon = L.divIcon({
            className: 'epicentre',
            iconSize: [size, size],
            html: `<span style="--ring:${c}"></span>`
        })
        const marker = L.marker(point, {
            icon,
            title: mag + ' · ' + name,
            zIndexOffset: q ? Math.round(100 * o.mag) : 0
        }).addTo(pins).bindPopup(popup, {
            maxWidth: Math.min(215, window.innerWidth - 124),
            minWidth: 148,
            autoPanPaddingTopLeft: [14, 68],
            autoPanPaddingBottomRight: [14, 40]
        })
        marker.on('popupopen', () => markedRow(i))
        marker.on('popupclose', () => markedRow(-1))
        marker.getElement().setAttribute('aria-label', mag + ' · ' + name)
        summaries.push(btn('event:' + i, `<span class="mag" style="--ring:${c}">${mag}</span><span class="grow">${esc(name)}<small>${sub}</small></span>${ico('next')}`, 'quakeRow'))
        return marker
    })
    let msg = !q ? 'Konum bilgisi bulunan kayıt yok.' : !feedData ? (failed ? 'Bağlantı kurulamadı. Yenile’yi deneyin veya kaynak değiştirin.' : 'Deprem listesi alınıyor…') : 'Bu kaynaktan seçili aralık ve bölgede eşleşen kayıt alınmadı.'
    list.innerHTML = summaries.join('') || empty(msg)
    list.scrollTop = scroll
    if (q && selected != null) {
        const i = shown.findIndex(x => x.id === selected);
        dots[i]?.openPopup()
    }
}
document.addEventListener('visibilitychange', () => {
    if (atlas && mode === 'quake' && !document.hidden) {
        indicate()
        if (!feedData || Date.now() - feedData.downloaded >= 60000) fetchQuakes()
    }
})


icons.satellite = 'M6 8 3 11l4 4 3-3m4-4 3-3 4 4-3 3M8 7l7 7-4 4-7-7zM2 17q1 5 6 5m-2-6 3 3'

function draw() {
    teardownAtlas()
    const isFeed = page === 1 && mode === 'quake'
    const count = notices().filter(n => !read.includes(n.key)).length
    const nav = pages.map((p, i) => (staff() || [3, 5, 6, 7].includes(i)) ? (i === 0 ? '<small>OPERASYON</small>' : i === 4 ? '<small>YÖNETİM</small>' : '') + btn('page:' + i, ico(symbols[i]) + p + (i === 5 && count ? ' <span class="count">' + count + '</span>' : ''), page === i ? 'on' : '') : '').join('')
    const subtitle = ['Afetler, saha ekipleri ve kaynakların güncel durumu', 'Afetleri ve ihbarları konuma göre inceleyin', 'Eğitim amaçlı karar desteği • Otomatik sevk yapılmaz', 'Ekip atamaları ve görev geçmişi', 'Afet bazında görev ve kaynak özeti', 'Görev atamaları ve kritik stok uyarıları', 'Kullanıcı ve yönetici adımları', 'Yardım talepleri oluşturma, listeleme ve işlem', 'Stok seviyeleri, düşük stok uyarıları ve hareket geçmişi'][page]
    const date = demo ? '18 Aralık 2026' : new Date().toLocaleDateString('tr-TR', {
        day: 'numeric',
        month: 'long',
        year: 'numeric'
    })
    const motif = Array.from({
        length: 18
    }, (_, j) => `<path d="M-30 ${38+j*7} Q48 ${-10+j*6} 99 ${60+j*6} T260 ${18+j*6}"/>`).join('')
    $('#panel').innerHTML = `<aside><div class="brand">${brand}<div>AFET<span>NET</span></div>${btn('close',ico('close'),'mobile','Kapat')}</div>
 ${nav}<div class="grow"></div><svg class="motif" viewBox="0 0 230 190" fill="none" stroke="#29ad9c" opacity=".19">${motif}</svg>
 <div class="asideBottom">${demo?btn('reset',ico('refresh')+'Demoyu sıfırla'):btn('exit',ico('exit')+'Ana uygulama')}</div></aside>
 <main><header>${btn('menu',ico('menu'),'mobile','Menü')}<div class="mobile wordmark">AFET<span>NET</span></div>
 <div class="crumb hide">${ico('home')} Afet Koordinasyon Merkezi</div>
 <span class="badge demo"><i></i>${isFeed?'Deprem verisi':demo?'Demo':'Bağlı'}</span><div class="grow"></div>
 ${btn('search',ico('search')+'<span>Ara</span><kbd>Ctrl K</kbd>','search','Ara')}
 ${btn('page:5',ico('bell')+(count?'<span class="notif"></span>':''),'plain bell','Bildirimler')}
 <div class="profile row"><div class="avatar">${esc(me.name.split(' ').map(s=>s[0]).join('').slice(0,2))}</div><div class="hide"><b>${esc(me.name)}</b><small>${manager()?'Yönetici':staff()?'Operatör':'Ekip üyesi'}</small></div></div></header>
 <section><div class="title row"><div class="grow"><h1>${isFeed?(source==='afad'&&snapshotMode?'AFAD arşivi':'Son depremler'):pages[page]}</h1><p>${isFeed?'Türkiye ve çevresi · Kaynak kayıtları proje verilerinden ayrı gösterilir.':subtitle}</p></div>
 <div class="buttons">${!page?`<span class="date">${ico('calendar')}${date}</span>`:''}
 ${btn('refresh',ico('refresh'),'refresh','Yenile') }
 ${[0,3].includes(page)&&staff()?btn('task',ico('plus')+'Görev oluştur','primary'):''}</div></div>
 ${[dashboard,mapPage,priorityPage,teamPage,reportPage,noticePage,guide,aidRequestsPage,stockPage][page]()}</section></main>`
    if ($('.map')) bindMap();
    if ($('#atlas')) mountAtlas()
    if (!page) document.querySelectorAll('.ranked').forEach(el => {
        const highlight = flag => document.querySelector('.pin[data-action="point:disaster:' + el.dataset.id + '"]')?.classList.toggle('highlight', flag)
        el.onmouseenter = el.onfocusin = () => highlight(true)
        el.onmouseleave = el.onfocusout = () => highlight(false)
    })
}

function dashboard() {
    const {
        d,
        r,
        stockAlerts,
        teams,
        kpi: k
    } = state
    const assigned = teams.filter(t => t.disaster_id).length
    const data = [
        ['Toplam afet', k?.disasters ?? d.length, 'alert', '#eb4956', 'page:2'],
        ['Aktif ihbar', k?.active_reports ?? r.length, 'radio', '#387ae9', 'reportsMap'],
        ['Görevdeki ekip', k?.assigned_teams ?? assigned, 'team', '#059f8b', 'page:3'],
        ['Kritik stok', k?.critical_stock ?? stockAlerts.length, 'box', '#ed881f', 'stock']
    ]
    const chart = levels.map((l, i) => [l, d.filter(o => level(o.score) === i).length, i]).filter(x => x[1] || x[2] < 4)
    let total = 0
    const arcs = chart.map(([l, n, i]) => {
        let len = 100 * n / (d.length || 1);
        let start = total;
        total += len;
        return n ? `<circle cx="60" cy="60" r="50" pathLength="100" stroke="${colors[i]}" stroke-dasharray="${Math.max(.1,len-1.1)} 100" stroke-dashoffset="-${start}" transform="rotate(-90 60 60)"><title>${l} · ${n}</title></circle>` : ''
    }).join('')
    return `<div class="stats">${data.map(([text,n,icon,col,go],i)=>`<button data-action="${go}" class="card metric" style="--metric:${col}"><span class="symbol">${ico(icon)}</span><span>${text}</span><strong>${n}</strong>${trend(i,n)}</button>`).join('')}</div>
 <div class="grid primaryGrid"><div class="card mapcard">${head('Operasyon haritası','<div>'+btn('mode:quake',ico('earthquake')+' Son depremler','link quakeLink')+btn('page:1',ico('expand')+' Haritayı aç','link')+'</div>')}${mapView()}</div>
 <div class="card ranking">${head('Öncelikli afetler',detail('Tümü',2))}${priorityRows(5)}</div></div>
 <div class="bottomGrid"><div class="card">${head('Öncelik dağılımı')}<div class="donutrow"><div class="donut"><svg viewBox="0 0 120 120" fill="none" stroke-width="16"><circle cx="60" cy="60" r="50" stroke="#eff3f6"/>${arcs}</svg><div><b>${d.length}</b><small>Afet</small></div></div><div class="key">${chart.map(([l,n,i])=>`<div><i style="color:${colors[i]}"></i>${l}<b>${n}</b></div>`).join('')}</div></div></div>
 <div class="card">${head('Ekip durumu',btn('page:3',ico('arrow'),'link','Ekiplere git'))}<div class="teamgraph">
 <div class="bigNumber">%${Math.round(100*assigned/(teams.length||1))} <small>doluluk</small></div>
 <div class="segments">${Array.from({length:Math.min(teams.length,40)},(_,i)=>'<span class="'+(i<Math.round(assigned/teams.length*Math.min(teams.length,40))?'used':'')+'"></span>').join('')}</div>
 <div class="key"><div><i style="color:#079b8b"></i>Görevde<b>${assigned}</b></div><div><i style="color:#cad9e2"></i>Müsait<b>${teams.length-assigned}</b></div></div></div></div>
 <div class="card">${head('Kritik stoklar',btn('stock','Tümü '+ico('arrow'),'link'))}<div class="stocklist">${stockRows(stockAlerts.slice(0,3))}</div></div></div>`
}

function stockRows(list) {
    return list.map(s => `<div class="stockrow"><div class="row"><b>${esc(s.item)}</b><small>${esc(s.warehouse)}</small><div class="grow"></div><b>${s.quantity} <span>/ ${s.threshold}</span></b></div><div class="bar"><div style="width:${s.threshold?100*s.quantity/s.threshold:0}%;background:${s.quantity<s.threshold/2?'#ee5360':'#f59a39'}"></div></div></div>`).join('') || empty('Kritik seviyede ürün yok.')
}

function priorityRows(n) {
    return ranked().slice(0, n).map(o => `<article class="ranked tap" data-action="score:${o.id}" data-id="${o.id}">
 <span class="symbol l${level(o.score)}">${eventIcon(o)}</span>
 <div class="grow"><h3>${esc(o.location)}</h3><small>${esc(o.title)}</small></div>${orderBadge(o)}
 ${btn('score:'+o.id,(o.score??'—')+ico('next'),'plain rating',o.location+' puanını incele')}</article>`).join('') || empty('Afet kaydı yok.')
}

function priorityPage() {
    return '<div class="card ranking">' + head('Afetler · 100 üzerinden puan', '<small>Puanı düzenlemek için kayıt seçin</small>') + priorityRows(state.d.length) + '</div>'
}

function searchDialog() {
    const items = [...pages.map((p, i) => [p, 'Menü', 'page:' + i, symbols[i]]).filter((_, i) => staff() || [3, 5, 6].includes(i)),
        ...state.tasks.map(t => [t.title, 'Görev · ' + (get(state.teams, t.team_id)?.name || ''), 'history:' + t.id, 'task']),
        ...state.teams.map(t => [t.name, t.specialty, staff() ? 'assign:' + t.id : 'page:3', 'team'])
    ]
    if (staff()) items.push(...state.d.map(o => [eventName(o), 'Afet · ' + levels[level(o.score)], 'score:' + o.id, 'alert']), ...state.r.map(o => [eventName(o), 'İhbar', 'point:report:' + o.id, 'radio']), ...state.stock.map(o => [o.item, o.warehouse, 'stock', 'box']))
    modal('Panelde ara', '<input type="search" id="lookup" aria-label="Arama" placeholder="Konum, görev, ekip veya sayfa…" autocomplete="off"><div id="results"></div>')
    const normalize = s => s.toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replaceAll('ı', 'i')
    const input = $('#lookup')
    input.oninput = () => {
        const query = normalize(input.value.trim())
        const relevance = ([text]) => normalize(text) === query ? 0 : normalize(text).startsWith(query) ? 1 : normalize(text).includes(query) ? 2 : 3
        const hits = items.filter(([a, b]) => normalize(a + ' ' + b).includes(query)).sort((a, b) => relevance(a) - relevance(b))
        $('#results').innerHTML = hits.map(([a, b, go, icon]) => btn('hit:' + go, ico(icon) + `<div class="grow">${esc(a)}<small>${esc(b)}</small></div>` + ico('next'), 'plain')).join('') || empty('Eşleşme yok.')
    }
    input.onkeydown = e => {
        if (e.key === 'Enter') {
            e.preventDefault();
            $('#results button')?.click()
        }
    }
    input.oninput();
    input.focus()
}

function select(k, label, options) {
    return `<label>${label}<select data-filter="${k}"><option value="">Tümü</option>${options.map(x=>`<option ${x===filter[k]?'selected':''}>${esc(x)}</option>`).join('')}</select></label>`
}

function category(o) {
    return o.category || 'Belirtilmedi'
}

function matches(o) {
    return (!filter.category || category(o) === filter.category) && (!filter.priority || levels[level(o.score)] === filter.priority) && (!filter.start || o.day && o.day >= filter.start) && (!filter.end || o.day && o.day <= filter.end)
}

function layerOf(o) {
    return o.kind === 'report' ? 'radio' : level(o.score) < 2 ? 'urgent' : 'other'
}

function points() {
    return [...state.d.map(o => ({
        ...o,
        kind: 'disaster'
    })), ...state.r.map(o => ({
        ...o,
        kind: 'report'
    }))].filter(o => (!filter.active || ['bekliyor', 'inceleniyor'].includes(o.status)) && matches(o) && (!filter.kind || filter.kind === (o.kind === 'report' ? 'İhbar' : 'Afet')))
}

function mapView() {
    const cats = [
        ['urgent', 'Kritik / yüksek', '#ec4754'],
        ['other', 'Diğer afet', '#059a86'],
        ['radio', 'İhbar', '#337bf0']
    ]
    const rows = points().filter(o => o.lat != null && o.lon != null)
    const labels = [
        [29, 41, 'İstanbul', -5, -24],
        [32.85, 39.92, 'Ankara', 0, 34],
        [27.14, 38.42, 'İzmir', -16, 32],
        [30.71, 36.89, 'Antalya', 0, 34],
        [36.33, 41.3, 'Samsun', 0, -25],
        [41.27, 39.9, 'Erzurum', 0, -25],
        [38.31, 38.36, 'Malatya', 0, 33],
        [36.16, 36.2, 'Hatay', 5, 33],
        [43.38, 38.49, 'Van', 24, 6],
        [28.36, 37.2, 'Muğla', -30, 30],
        [40.52, 41.02, 'Rize', 0, -25]
    ]
    return `<div class="map ${page?'big':''}"><svg viewBox="0 0 880 540" preserveAspectRatio="xMidYMid meet" aria-label="Türkiye olay haritası"><defs><linearGradient id="terrain" x2=".5" y2="1"><stop stop-color="#fcfcf6"/><stop offset="1" stop-color="#f7f8ee"/></linearGradient></defs><g id="world"><g fill-rule="evenodd">${land}</g>
 <text class="sea" x="425" y="69" text-anchor="middle">KARADENİZ</text><text class="sea" x="330" y="469" text-anchor="middle">AKDENİZ</text>
 ${labels.map(([x,y,t,a,b])=>`<text text-anchor="${x===43.38?'start':'middle'}" x="${(x-24)*40+a}" y="${(44-y)*52+b}">${t}</text>`).join('')}
 ${rows.map(o=>{
 let [kind,,c]=cats[o.kind==='report'?2:level(o.score)<2?0:1]
 let title=eventName(o)+(o.kind==='report'?'':' • '+levels[level(o.score)])
 return `<g class="pin" data-type="${kind}" data-action="point:${o.kind}:${o.id}" role="button" tabindex="0" aria-label="${esc(title)}" transform="translate(${(o.lon-24)*40} ${(44-o.lat)*52})" style="color:${c}">
 <title>${esc(title)}</title><circle class="halo" r="21" fill="currentColor" opacity=".18"/><circle r="12" fill="currentColor" stroke="white" stroke-width="3"/><circle r="3.6" fill="white"/></g>`}).join('')}</g></svg>
 <div class="zoom">${btn('in','+','','Yaklaş')+btn('out','−','','Uzaklaş')+btn('center',ico('locate'),'','Türkiye')}</div>
 <span class="credit">Natural Earth</span></div>
 <div class="legend">${cats.map(([v,name,col])=>btn('layer:'+v,`<i style="color:${col}"></i>${name}`,'plain layer '+v)).join('')}<span id="shown"></span></div>`
}

function setLayers() {
    let visible = 0
    document.querySelectorAll('.pin').forEach(p => {
        let show = layer === 'all' || p.dataset.type === layer;
        p.style.display = show ? '' : 'none';
        if (show) visible++
    })
    document.querySelectorAll('.layer').forEach(b => {
        let on = b.classList.contains(layer);
        b.setAttribute('aria-pressed', on);
        b.classList.toggle('dim', layer !== 'all' && !on)
    })
    $('#shown').textContent = visible + ' nokta'
}

function transform() {
    let g = $('#world');
    if (!g) return;
    g.setAttribute('transform', `translate(${440+dx} ${270+dy}) scale(${zoom}) translate(-440 -270)`);
    g.querySelectorAll('.pin').forEach(p => p.setAttribute('transform', p.getAttribute('transform').split(' scale')[0] + ' scale(' + 1 / zoom + ')'))
}

function bindMap() {
    setLayers()
    transform();
    let m = $('.map>svg'),
        p;
    m.onpointerdown = e => {
        p = [e.clientX, e.clientY, dx, dy];
        if (!e.target.closest('.pin')) m.setPointerCapture(e.pointerId)
    };
    m.onpointermove = e => {
        if (!p) return;
        let s = m.getScreenCTM().a;
        dx = p[2] + (e.clientX - p[0]) / s;
        dy = p[3] + (e.clientY - p[1]) / s;
        transform()
    };
    m.onpointerup = m.onpointercancel = () => p = null
}

function recordPage() {
    const listed = points().filter(o => layer === 'all' || layerOf(o) === layer)
    return `<div class="filters">${filter.active?pill('Yalnızca aktif ihbarlar'):''}${select('kind','Kayıt',['Afet','İhbar'])+select('category','Kategori',[...new Set([...state.d,...state.r].map(category))])+select('priority','Afet önceliği',levels)+btn('clear','Temizle')}</div><div class="card">${mapView()}</div><div class="card stack">${head(listed.length+' kayıt','<small>Koordinatsız kayıtlar yalnızca listede görünür.</small>')}${listed.map(o=>`<article><div class="grow"><b>${esc(eventName(o))}</b><small>${o.kind==='report'?'İhbar':'Afet'} · ${esc(o.day||'Tarih yok')}</small></div>${btn('point:'+o.kind+':'+o.id,o.lat==null?'Konum ekle':'Detay')}</article>`).join('')}</div>`
}

function teamPage() {
    let {
        teams,
        tasks,
        d
    } = state;
    return `<div class="grid"><div class="card">${head('Görevler',pill(tasks.length+' kayıt'))}${tasks.map(t=>`<article><div class="grow"><h3>${esc(t.title)}</h3><small>${esc(get(teams,t.team_id)?.name)} · ${esc(get(d,t.disaster_id)?.location)} · ${t.assignee_id?'Üye #'+t.assignee_id:'Tüm ekip'}</small></div>${pill(status[t.status],t.status==='atandi'?colors[2]:colors[3])}${btn('history:'+t.id,'İncele')}</article>`).join('')||empty('Görev bulunamadı.')}</div><div class="card">${head('Ekipler',manager()?btn('team','+ Yeni ekip','link'):'')}${teams.map(t=>`<article><div class="grow"><h3>${esc(t.name)}</h3><small>${esc(t.specialty)} · ${t.member_ids.length} üye</small><small>${esc(get(d,t.disaster_id)?.location||'Müsait')}</small></div>${staff()?btn('assign:'+t.id,'Ata'):''}${manager()?btn('team:'+t.id,'Düzenle','link'):''}</article>`).join('')||empty('Ekip bulunamadı.')}</div></div>`
}

function reportPage() {
    const visibleDisasters = !demo && !staff()
        ? state.d.filter(o => state.report?.some(x => x.id === o.id))
        : state.d
    const rows = visibleDisasters.filter(matches)
    const levelLabel = {dusuk: 'Düşük', orta: 'Orta', yuksek: 'Yüksek'}

    return `<div class="filters">${['start','end'].map((k,i)=>`<label>${i?'Bitiş':'Başlangıç'}<input type="date" data-filter="${k}" value="${esc(filter[k])}"></label>`).join('')}${select('category','Kategori',[...new Set(visibleDisasters.map(category))])+btn('clear','Temizle')+btn('print','PDF / Yazdır','primary')}</div>
    <div class="card">
        ${head('Afet durum raporu', rows.length + ' afet kaydı')}
        <div class="tab">
            <table>
                <thead><tr>${['Olay tarihi','Kayıt tarihi','Konum','Afet','Kategori','Öncelik','Puan','Ekip','Yardım talebi','Tamamlanan / Toplam görev'].map(t=>'<th>'+t+'</th>').join('')}</tr></thead>
                <tbody>${rows.map(o=>{
                    const a = state.report?.find(x => x.id === o.id)
                    const t = state.tasks.filter(x => x.disaster_id === o.id)
                    const scoreVal = a?.score ?? o.score ?? null
                    const derivedLevel = scoreVal === null ? null : (scoreVal >= 75 ? 'yuksek' : scoreVal >= 50 ? 'orta' : 'dusuk')
                    const lvl = a?.level ?? derivedLevel
                    const completed = a?.completed ?? t.filter(x => x.status === 'tamamlandi').length
                    const total = a?.tasks ?? t.length
                    const teamsCount = a?.teams ?? state.teams.filter(x => x.disaster_id === o.id).length
                    const aidCount = a?.aid_requests ?? '—'
                    const createdText = o.created_at ? new Date(o.created_at).toLocaleDateString('tr-TR') : '—'
                    return '<tr>'+[
                        o.day || '—',
                        createdText,
                        o.location,
                        o.title,
                        category(o),
                        lvl ? (levelLabel[lvl] ?? '—') : 'Değerlendirilmedi',
                        scoreVal ?? '—',
                        teamsCount,
                        aidCount,
                        completed + ' / ' + total
                    ].map(v=>'<td>'+esc(v)+'</td>').join('')+'</tr>'
                }).join('')}</tbody>
            </table>
        </div>
        ${rows.length?'':empty('Bu filtrelere uyan kayıt bulunamadı.')}
    </div>
    <p class="foot">Tarih filtreleri harita detayından girilen olay tarihine göre çalışır; olayı tarihsiz kayıtlar tarih filtrelerinde yer almaz. Rapor verileri afet, öncelik, ekip, görev ve yardım talebi kayıtlarından oluşturulur. PDF / Yazdır seçeneğiyle kaydedilebilir.</p>`
}

export function aidRequestsPage() {

    const list = state.aidRequests || []
    const isStaff = staff()
    const isMember = me.role === 'ekip_uyesi'

    const statusFilter = filter.aidStatus || ''
    let visible = statusFilter ? list.filter(a => a.status === statusFilter) : list
    if (isMember) visible = visible.filter(a => a.user_id === me.id)

    const statusLabel = { bekliyor: 'Bekliyor', onaylandi: 'Onaylandı', reddedildi: 'Reddedildi', karsilandi: 'Karşılandı' }
    const priorityLabel = { dusuk: 'Düşük', orta: 'Orta', yuksek: 'Yüksek', kritik: 'Kritik' }

    const disasterMap = {}
    for (const d of (state.d || [])) disasterMap[d.id] = d

       return `<div class="filters">${select('aidStatus','Durum',[['','Tümü'],['bekliyor','Bekliyor'],['onaylandi','Onaylandı'],['reddedildi','Reddedildi'],['karsilandi','Karşılandı']])}${btn('aid:new',ico('plus')+'Yeni Talep','primary')}</div>
    <div class="card">
        ${head('Yardım Talepleri',visible.length+' kayıt')}
        <div class="tab">
            <table>
                <thead><tr>${['#','Afet','Eşya','Miktar','Birim','Öncelik','Durum','Talep Eden','Oluşturulma','İşlem'].map(t=>'<th>'+t+'</th>').join('')}</tr></thead>
                <tbody>${visible.map(a=>{
                    const d = disasterMap[a.disaster_id]
                    const actions = []
                    if (isStaff && a.status === 'bekliyor') {
                        actions.push(btn('aid:decide:'+a.id+':onaylandi','Onayla'))
                        actions.push(btn('aid:decide:'+a.id+':reddedildi','Reddet'))
                    }
                    if (isStaff && a.status === 'onaylandi') {
                        actions.push(btn('aid:decide:'+a.id+':karsilandi','Karşılama'))
                    }
                    return '<tr>'+[
                        esc(a.id),
                        esc(d ? d.location : '—'),
                        esc(a.item),
                        esc(a.quantity),
                        esc(a.unit),
                        priorityLabel[a.priority] || '—',
                        statusLabel[a.status] || '—',
                        '#'+esc(a.user_id),
                        a.created_at ? new Date(a.created_at).toLocaleDateString('tr-TR') : '—',
                        actions.join('')
                    ].map(v=>'<td>'+v+'</td>').join('')+'</tr>'
                }).join('')||'<tr><td colspan="10">'+empty('Kayıt bulunamadı.')+'</td></tr>'}</tbody>
            </table>
        </div>
    </div>`
}

function aidRequestForm() {
    const disasters = state.d || []
    if (!disasters.length) return toast('Önce bir afet kaydı oluşturun.')
    modal('Yeni Yardım Talebi',
        choose('disaster_id','Afet',disasters.map(d=>[d.id,d.location+' · '+d.title]),'')+
        field('item','Eşya / Malzeme Adı','')+
        field('unit','Birim','')+
        field('quantity','Miktar','','number','min="1" max="2000000000"')+
        choose('priority','Öncelik',[['dusuk','Düşük'],['orta','Orta'],['yuksek','Yüksek'],['kritik','Kritik']],'orta'),
        async data => {
            const quantity = +data.quantity
            if (!data.disaster_id) throw Error('Afet seçilmedi.')
            if (!data.item || !data.item.trim()) throw Error('Eşya adı gerekli.')
            if (!data.unit || !data.unit.trim()) throw Error('Birim gerekli.')
            if (!quantity || quantity < 1) throw Error('Miktar 1 veya daha fazla olmalı.')
            if (!data.priority) throw Error('Öncelik seçilmedi.')
            return api('/aid-requests','POST',{
                disaster_id:+data.disaster_id,
                item:data.item.trim(),
                unit:data.unit.trim(),
                quantity:quantity,
                priority:data.priority
            })
        },'Talebi Oluştur')
}

async function aidDecisionModal(id,status) {
    const row = (state.aidRequests||[]).find(a=>a.id==id)
    if(!row) return toast('Talep bulunamadı.')
    const statusLabel = {bekliyor:'Bekliyor',onaylandi:'Onaylandı',reddedildi:'Reddedildi',karsilandi:'Karşılandı'}
    if(status==='karsilandi'){
        const warehouses = await api('/warehouses')
        if(!warehouses||!warehouses.length) return toast('Karşılama için depo bulunamadı.')
        modal('Talebi Karşılama · #'+id,
            choose('warehouse_id','Depo',warehouses.map(w=>[w.id,w.name]),''),
            async data=>{
                if(!data.warehouse_id) throw Error('Depo seçilmedi.')
                return api('/aid-requests/'+id+'/status','PATCH',{status:status,warehouse_id:+data.warehouse_id})
            },'Karşılama İşlemi')
    } else {
        modal(status==='onaylandi'?'Talebi Onayla · #'+id:'Talebi Reddet · #'+id,
            '<p>Bu işlem geri alınamaz. Talep: <b>'+esc(row.item)+'</b> ('+esc(row.quantity)+' '+esc(row.unit)+')</p>',
            async data=>{
                return api('/aid-requests/'+id+'/status','PATCH',{status:status})
            },status==='onaylandi'?'Onayla':'Reddet')
    }
}

export function stockPage() {
    if (!staff()) {
        return `<div class="card">${head('Stok Yönetimi')}${empty('Bu ekran yalnızca admin, yonetici ve operator rollerine açıktır.')}</div>`
    }

    const levels = state.stockLevels || []
    const critical = state.stockAlerts || []
    const movements = state.stockMovements || []
    const isMgr = manager()

    const actions = [
        btn('stock:in', '+ Stok Girişi', 'primary'),
        btn('stock:out', '− Stok Çıkışı'),
        ...(isMgr ? [
            btn('stock:count', 'Sayım / Seviye Güncelle'),
            btn('stock:warehouse', '+ Depo Ekle'),
            btn('stock:product', '+ Ürün Ekle')
        ] : [])
    ].join(' ')

    const criticalRows = critical.map(l => `
        <tr>
            <td>${esc(l.warehouse)}</td>
            <td>${esc(l.item)}</td>
            <td><b style="color:#d73350">${l.quantity}</b> ${esc(l.unit || '')}</td>
            <td>${l.threshold}</td>
            <td><span style="color:#d73350;font-weight:bold">KRİTİK</span></td>
        </tr>
    `).join('') || `<tr><td colspan="5">${empty('Kritik stok uyarısı yok.')}</td></tr>`

    const levelRows = levels.map(l => {
        const isCrit = l.quantity <= l.threshold
        return `
        <tr>
            <td>${esc(l.warehouse)}</td>
            <td>${esc(l.item)}</td>
            <td>${esc(l.unit || '—')}</td>
            <td>${l.quantity}</td>
            <td>${l.threshold}</td>
            <td>${isCrit
                ? '<span style="color:#d73350;font-weight:bold">KRİTİK</span>'
                : '<span style="color:#059a86">Normal</span>'}</td>
            <td>${isMgr ? btn('stock:count:' + l.id, 'Sayım', 'link') : '—'}</td>
        </tr>`
    }).join('') || `<tr><td colspan="7">${empty('Stok kaydı bulunamadı.')}</td></tr>`

    const movementRows = movements.slice(0, 50).map(m => {
        const kindLabel = m.kind === 'giris'
            ? '<span style="color:#059a86;font-weight:bold">Giriş</span>'
            : m.kind === 'cikis'
                ? '<span style="color:#d73350;font-weight:bold">Çıkış</span>'
                : '<span style="color:#387ae9;font-weight:bold">Sayım</span>'
        return `
        <tr>
            <td>${esc(m.created_at ? String(m.created_at).replace('T', ' ').slice(0, 16) : '—')}</td>
            <td>${esc(m.warehouse || m.warehouse_id || '—')}</td>
            <td>${esc(m.item || m.product_id || '—')}</td>
            <td>${kindLabel}</td>
            <td>${m.delta ?? m.quantity ?? '—'}</td>
            <td>${m.before_qty ?? '—'} → ${m.after_qty ?? '—'}</td>
            <td><code>${esc(m.reference || '—')}</code></td>
        </tr>`
    }).join('') || `<tr><td colspan="7">${empty('Henüz stok hareketi yok.')}</td></tr>`

    return `
        <div class="card">
            ${head('Stok Yönetimi', `<div class="toolbar">${actions}</div>`)}
            <p class="muted">Depo stok seviyeleri, kritik eşik uyarıları ve giriş/çıkış hareket geçmişi.</p>
        </div>
        ${critical.length ? `
        <div class="card" style="border-left:4px solid #d73350">
            ${head('Kritik Stok Uyarıları (' + critical.length + ')')}
            <div class="tablewrap">
                <table>
                    <thead><tr><th>Depo</th><th>Ürün</th><th>Miktar</th><th>Eşik</th><th>Durum</th></tr></thead>
                    <tbody>${criticalRows}</tbody>
                </table>
            </div>
        </div>` : ''}
        <div class="card">
            ${head('Mevcut Stok Seviyeleri (' + levels.length + ')')}
            <div class="tablewrap">
                <table>
                    <thead><tr><th>Depo</th><th>Ürün</th><th>Birim</th><th>Miktar</th><th>Eşik</th><th>Durum</th><th>İşlem</th></tr></thead>
                    <tbody>${levelRows}</tbody>
                </table>
            </div>
        </div>
        <div class="card">
            ${head('Stok Hareket Geçmişi (' + movements.length + ')')}
            <div class="tablewrap">
                <table>
                    <thead><tr><th>Tarih</th><th>Depo</th><th>Ürün</th><th>Tür</th><th>Değişim</th><th>Önce → Sonra</th><th>Referans</th></tr></thead>
                    <tbody>${movementRows}</tbody>
                </table>
            </div>
        </div>
    `
}

async function stockMovementModal(kind) {
    const [warehouses, products] = await Promise.all([api('/warehouses'), api('/products')])
    if (!warehouses.length || !products.length) {
        return modal(
            kind === 'giris' ? 'Stok Girişi' : 'Stok Çıkışı',
            '<p>Önce en az bir depo ve bir ürün tanımlanmış olmalıdır.</p>'
        )
    }
    const wOpts = warehouses.map(w => `<option value="${w.id}">${esc(w.name)}</option>`).join('')
    const pOpts = products.map(p => `<option value="${p.id}">${esc(p.name)} (${esc(p.unit)})</option>`).join('')
    const defaultRef = `${kind}_${Date.now().toString().slice(-6)}`
    modal(
        kind === 'giris' ? 'Stok Girişi' : 'Stok Çıkışı',
        `<form id="stockMovementForm">
            <label>Depo <select name="warehouse_id" required>${wOpts}</select></label>
            <label>Ürün <select name="product_id" required>${pOpts}</select></label>
            <label>Miktar <input name="quantity" type="number" min="1" step="1" required /></label>
            <label>Referans (harf, rakam, _ veya -)
                <input name="reference" pattern="[A-Za-z0-9_-]{1,80}" maxlength="80" value="${defaultRef}" required />
            </label>
            <div class="actions"><button class="primary" type="submit">${kind === 'giris' ? 'Giriş Kaydet' : 'Çıkış Kaydet'}</button></div>
        </form>`
    )
    document.getElementById('stockMovementForm')?.addEventListener('submit', async e => {
        e.preventDefault()
        const fd = new FormData(e.target)
        const payload = {
            warehouse_id: Number(fd.get('warehouse_id')),
            product_id: Number(fd.get('product_id')),
            kind,
            quantity: Number(fd.get('quantity')),
            reference: String(fd.get('reference') || '').trim()
        }
        try {
            await api('/stock/movements', 'POST', payload)
            closeModal()
            await sync()
            draw()
        } catch (err) {
            alert('Stok hareketi kaydedilemedi: ' + (err?.message || err))
        }
    })
}

async function stockCountModal(levelId) {
    if (!manager()) return alert('Bu işlem yalnızca yönetici (Manager) rolüne açıktır.')
    const levels = state.stockLevels || []
    const current = levelId ? levels.find(l => String(l.id) === String(levelId)) : null
    modal(
        'Stok Sayım / Seviye Güncelle',
        `<form id="stockCountForm">
            <label>Depo Adı <input name="warehouse" value="${esc(current?.warehouse || '')}" required /></label>
            <label>Ürün Adı <input name="item" value="${esc(current?.item || '')}" required /></label>
            <label>Birim <input name="unit" value="${esc(current?.unit || 'adet')}" required /></label>
            <label>Mevcut Miktar <input name="quantity" type="number" min="0" step="1" value="${current?.quantity ?? 0}" required /></label>
            <label>Kritik Eşik <input name="threshold" type="number" min="0" step="1" value="${current?.threshold ?? 10}" required /></label>
            <input type="hidden" name="expected_version" value="${current?.version ?? ''}" />
            <div class="actions"><button class="primary" type="submit">Sayımı Kaydet</button></div>
        </form>`
    )
    document.getElementById('stockCountForm')?.addEventListener('submit', async e => {
        e.preventDefault()
        const fd = new FormData(e.target)
        const ev = fd.get('expected_version')
        const payload = {
            warehouse: String(fd.get('warehouse') || '').trim(),
            item: String(fd.get('item') || '').trim(),
            unit: String(fd.get('unit') || 'adet').trim(),
            quantity: Number(fd.get('quantity')),
            threshold: Number(fd.get('threshold'))
        }
        if (ev !== '') payload.expected_version = Number(ev)
        try {
            await api('/stock/levels', 'PUT', payload)
            closeModal()
            await sync()
            draw()
        } catch (err) {
            alert('Stok sayımı güncellenemedi: ' + (err?.message || err))
        }
    })
}

function stockWarehouseModal() {
    if (!manager()) return alert('Depo ekleme yalnızca yönetici (Manager) rolüne açıktır.')
    modal(
        'Yeni Depo Ekle',
        `<form id="warehouseForm">
            <label>Depo Adı <input name="name" placeholder="Örn: Ana Depo" required /></label>
            <div class="actions"><button class="primary" type="submit">Depo Oluştur</button></div>
        </form>`
    )
    document.getElementById('warehouseForm')?.addEventListener('submit', async e => {
        e.preventDefault()
        const name = String(new FormData(e.target).get('name') || '').trim()
        try {
            await api('/warehouses', 'POST', { name })
            closeModal()
            await sync()
            draw()
        } catch (err) {
            alert('Depo oluşturulamadı: ' + (err?.message || err))
        }
    })
}

function stockProductModal() {
    if (!manager()) return alert('Ürün ekleme yalnızca yönetici (Manager) rolüne açıktır.')
    modal(
        'Yeni Ürün Ekle',
        `<form id="productForm">
            <label>Ürün Adı <input name="name" placeholder="Örn: Su" required /></label>
            <label>Birim <input name="unit" placeholder="Örn: adet, koli, lt" value="adet" required /></label>
            <div class="actions"><button class="primary" type="submit">Ürün Oluştur</button></div>
        </form>`
    )
    document.getElementById('productForm')?.addEventListener('submit', async e => {
        e.preventDefault()
        const fd = new FormData(e.target)
        const payload = {
            name: String(fd.get('name') || '').trim(),
            unit: String(fd.get('unit') || 'adet').trim()
        }
        try {
            await api('/products', 'POST', payload)
            closeModal()
            await sync()
            draw()
        } catch (err) {
            alert('Ürün oluşturulamadı: ' + (err?.message || err))
        }
    })
}


function noticePage() {
    return `<div class="card">${head('Bildirim merkezi',btn('readAll','Tümünü okundu olarak işaretle','link'))}${notices().map((n,i)=>`<article>${ico(n.key[0]==='s'?'box':'task')}<div class="grow"><b>${esc(n.title)}</b><small>${esc(n.sub)}</small></div>${!read.includes(n.key)?pill('Yeni'):''}${btn('notice:'+i,'Görüntüle')}</article>`).join('')||empty('Bildirim yok.')}</div>`
}
const steps = [
    ['Giriş ve güvenlik', 'Ana uygulamada kayıt olun ve giriş yapın. Operasyon panelini açın. Yeni hesap ekip üyesidir. Yönetici rolünü yalnızca admin verebilir. Ortak cihazda ana uygulamaya dönüp çıkış yapın.'],
    ['Ekip üyesi', 'Ekip ve görevler ekranında İncele ile geçmişi açın. Atanan işi başlatın ve bittiğinde tamamlayın. Tamamlanan görev yeniden açılamaz.'],
    ['Yönetici', 'Ana uygulamada afet kaydı açın. Yeni ekip ile uzmanlık ve üye seçin. Ata ile afeti bağlayıp Görev oluştur ile ekip veya üye seçin. Açık görev varken ekip ataması değişmez.'],
    ['Son depremler', 'Operasyon haritasından Son depremler sekmesine geçin. AFAD, Kandilli veya USGS verilerini zaman ve büyüklükle süzün. Satıra dokunarak odağa yaklaşın. Nokta ayrıntılarındaki bağlantı sokakları açar. Liste kaynak tarafından bildirilen kayıtları gösterir. Erken uyarı sistemi değildir.'],
    ['Harita katmanları', 'Saha haritası yalnızca proje konumlarını, Son depremler yalnızca seçili kaynağı gösterir. Sokak veya Uydu seçerek aynı konumu inceleyin. Uydu görüntüsü 2025 yılına aittir. Kayıtlar sekmesinin temel haritası çevrimdışı çalışır.'],
    ['Operatör', 'Harita listesinden Detay ile enlem, boylam, kategori ve olay tarihini kaydedin. Konum yalnızca koordinat girildiğinde haritaya eklenir. Nokta detayından OpenStreetMap açılabilir.'],
    ['Önceliklendirme', 'Puanı tıklayın ve kişi sayılarını, aciliyet, hasar ve yayılımı girin. 50 ve 75 sınırları Orta ve Yüksek sınıflarını başlatır (AFETT-39). Eğitim örneğidir. Gerçek müdahale kararında kullanmayın.'],
    ['Rapor ve bildirim', 'Başlangıç, bitiş ve kategori seçin. PDF / Yazdır ile tarayıcıda PDF olarak kaydedin. Yenile güncel görev ve kritik stok listesini getirir. Okundu bilgisi bu tarayıcıda tutulur.']
]

function guide() {
    return '<div class="card">' + steps.map(([t, s], i) => `<article><b class="rank">0${i+1}</b><div><h3>${t}</h3><p>${s}</p></div></article>`).join('') + '</div>'
}

function field(k, t, v = '', type = 'text', attrs = '') {
    return `<label>${t}<input name="${k}" type="${type}" value="${esc(v)}" required ${attrs}></label>`
}

function choose(k, t, list, v, multi = false) {
    return `<label>${t}<select name="${k}" ${multi?'multiple':''}>${list.map(([id,name])=>`<option value="${esc(id)}" ${multi?v.includes(id)?'selected':'':id==v?'selected':''}>${esc(name)}</option>`).join('')}</select></label>`
}

function modal(title, html, save, label = 'Kaydet') {
    let dlg = $('dialog');
    dlg.innerHTML = head(title, btn('dismiss', '×', '', 'Kapat')) + `<form>${html}<div class="error" role="alert"></div>${save?'<button class="primary">'+label+'</button>':''}</form>`;
    dlg.showModal()
    $('dialog form').onsubmit = async e => {
        e.preventDefault();
        if (!save || busy) return;
        busy = true;
        try {
            let f = new FormData(e.target);
            await save(Object.fromEntries(f), f);
            dlg.close();
            await sync();
            draw();
            toast('Kaydedildi')
        } catch (err) {
            if (dlg.open) $('.error').textContent = err.message;
            else toast(err.message)
        } finally {
            busy = false
        }
    }
}

function scoreForm(id) {
    let o = get(state.d, id),
        keys = ['affected', 'injured', 'urgency', 'infrastructure', 'spread']
    modal(esc(eventName(o)), `<p>Örnek puanlama • Karar desteği</p>` + keys.map((k, i) => field(k, ['Etkilenen kişi', 'Yaralı kişi', 'Aciliyet (0–5)', 'Altyapı hasarı (0–5)', 'Yayılım (0–5)'][i], o.factors?.[k] ?? '', 'number', 'min="0" max="' + (i < 2 ? 2e9 : 5) + '"')).join(''), async data => {
        let f = Object.fromEntries(keys.map(k => [k, +data[k]]));
        if (f.injured > f.affected) throw Error('Yaralı sayısı etkilenenleri aşamaz.')
        if (!demo) return api('/disasters/' + id + '/priority', 'POST', f)
        o.factors = f;
        // Demo sadece: gerçek API (backend/app/scoring.py, P = 0.35A + 0.30K + 0.25Y + 0.10I)
        // formülünün sadeleştirilmiş kopyasıdır; farklı sınırlar kullanır ve yalnızca
        // demo modunda etkili. Gerçek puanlama API üzerinden hesaplanır.
        o.score = Math.round(Math.min(1000, f.affected) / 40 + Math.min(100, f.injured) / 4 + 5 * f.urgency + 3 * f.infrastructure + 2 * f.spread)
    }, 'Puanı hesapla ve kaydet')
}

function pointForm(kind, id) {
    let o = get(kind === 'report' ? state.r : state.d, id)
    modal(esc(eventName(o)), (o.lat != null ? `<a target="_blank" rel="noreferrer" href="https://www.openstreetmap.org/?mlat=${o.lat}&mlon=${o.lon}#map=12/${o.lat}/${o.lon}">OpenStreetMap’te aç ↗</a><button type="button" data-action="street:${kind}:${id}">Sokak haritasını yükle</button><button type="button" data-action="onsite:${kind}:${id}">Saha haritasında aç</button><div id="street"></div>` : '') + field('lat', 'Enlem', o.lat, 'number', 'min="-90" max="90" step="any"') + field('lon', 'Boylam', o.lon, 'number', 'min="-180" max="180" step="any"') + field('category', 'Kategori', o.category) + field('day', 'Olay tarihi', o.day, 'date'), async data => {
        data.lat = +data.lat;
        data.lon = +data.lon;
        if (!demo) return api('/locations/' + kind + '/' + id, 'PUT', data);
        Object.assign(o, data)
    })
}

function idle(id) {
    if (demo) return
    if (state.tasks.some(t => t.team_id === id && ['atandi', 'devam_ediyor'].includes(t.status))) throw Error('Ekibin açık görevi var.')
}

function teamForm(id) {
    let t = get(state.teams, id)
    modal(t ? 'Ekibi düzenle' : 'Yeni ekip', field('name', 'Ekip adı', t?.name) + field('specialty', 'Uzmanlık', t?.specialty) + choose('members', 'Üyeler • Çoklu seçim', state.users.filter(u => u.role === 'ekip_uyesi').map(u => [u.id, u.name]), t?.member_ids || [], true), async (data, f) => {
        let row = {
            name: data.name.trim(),
            specialty: data.specialty.trim(),
            member_ids: f.getAll('members').map(Number)
        }
        if (!row.name || !row.specialty) throw Error('Alanlar boş bırakılamaz.')
        if (!demo) return api('/teams' + (id ? '/' + id : ''), id ? 'PUT' : 'POST', row)
        if (state.teams.some(x => x.name === row.name && x !== t)) throw Error('Ekip adı kullanılıyor.')
        if (t) {
            idle(t.id);
            Object.assign(t, row)
        } else state.teams.push({
            ...row,
            id: state.teams.length + 1,
            disaster_id: null
        })
    })
}

function assignForm(id) {
    let t = get(state.teams, id);
    modal(esc(t.name), choose('disaster_id', 'Afet', [
        ['', 'Atamayı kaldır'], ...state.d.map(o => [o.id, eventName(o)])
    ], t.disaster_id), async data => {
        let disaster_id = +data.disaster_id || null;
        if (!demo) return api('/teams/' + id + '/assignment', 'PUT', {
            disaster_id
        });
        idle(t.id);
        t.disaster_id = disaster_id
    })
}

function taskForm() {
    let list = state.teams.filter(t => t.disaster_id);
    if (!list.length) return toast('Önce bir ekibi afete atayın.')
    modal('Görev oluştur', field('title', 'Görev adı') + choose('team_id', 'Ekip ve afet', list.map(t => [t.id, t.name + ' · ' + eventName(get(state.d, t.disaster_id))])) + '<div id="members"></div>', async data => {
        let t = get(list, data.team_id),
            row = {
                title: data.title.trim(),
                team_id: t.id,
                disaster_id: t.disaster_id,
                assignee_id: +data.assignee_id || null
            }
        if (!row.title) throw Error('Görev adı gerekli.')
        if (!demo) return api('/tasks', 'POST', row)
        state.tasks.unshift({
            ...row,
            id: state.tasks.length + 1,
            status: 'atandi',
            history: ['atandi']
        })
    })
    let select = $('[name=team_id]');
    select.onchange = () => $('#members').innerHTML = choose('assignee_id', 'Sorumlu', [
        ['', 'Tüm ekip'], ...get(list, select.value).member_ids.map(i => [i, get(state.users, i)?.name || 'Üye #' + i])
    ]);
    select.onchange()
}
async function historyForm(id) {
    let t = get(state.tasks, id),
        history = demo ? t.history.map(status => ({
            status
        })) : await api('/tasks/' + id + '/history')
    let next = {
        atandi: 'devam_ediyor',
        devam_ediyor: 'tamamlandi'
    } [t.status]
    modal(esc(t.title), '<b>Görev geçmişi</b>' + history.map(h => `<div>${pill(status[h.status])} ${h.created_at?esc(h.created_at.slice(0,16).replace('T',' '))+' UTC · #'+h.actor_id:''}</div>`).join('') + (next ? choose('status', 'Yeni durum', [
        [next, status[next]], ...(staff() ? [
            ['iptal', 'İptal']
        ] : [])
    ]) : ''), next ? async data => {
        if (!demo) return api('/tasks/' + id + '/status', 'PATCH', data);
        t.status = data.status;
        t.history.push(data.status)
    }: null, 'Durumu güncelle')
}

function mark(keys) {
    read = [...new Set([...read, ...keys])];
    try {
        localStorage.setItem(key(), JSON.stringify(read))
    } catch {}
}
async function action(cmd) {
    if (cmd.startsWith('hit:')) cmd = cmd.slice(4)
    if (readonly && !/^(search|page:\d+|mode:|base:|event:\d+|fit|in|out|center|layer:|clear|dismiss|notice:|readAll|street:|refresh)/.test(cmd)) {
        toast('Örnek veri görünümü salt okunurdur.')
        return
    }
    let [a, b, c] = cmd.split(':')
    switch (a) {
        case 'hit':
            $('dialog').close()
            return action(cmd.slice(4))
        case 'search':
            searchDialog();
            break
        case 'reportsMap':
            await action('page:1')
            filter.kind = 'İhbar';
            filter.active = true
            draw()
            break
        case 'stock':
            modal('Kritik stoklar', '<p>Mevcut miktar / uyarı eşiği</p><div class="stocklist">' + stockRows(state.stockAlerts) + '</div>')
            break
        case 'layer':
            layer = layer === b ? 'all' : b
            if (page === 1) draw();
            else setLayers()
            break
        case 'mode':
            if (!staff()) return
            mode = b;
            page = 1;
            layer = 'all';
            filter = {};
            zoom = 1;
            dx = dy = 0;
            memoryView = null
            draw();
            window.scrollTo(0, 0);
            break
        case 'base':
            changeBase(b);
            break
        case 'event':
            locateRow(+b);
            break
        case 'fit':
            fitCountry();
            break
        case 'onsite':
            $('dialog').close()
            focusProject = {
                kind: b,
                id: c
            }
            return action('mode:field')
        case 'page':
            mode = 'records';
            memoryView = null
            layer = 'all'
            page = +b;
            filter = {};
            zoom = 1;
            dx = dy = 0;
            draw();
            window.scrollTo(0, 0);
            break
        case 'menu':
            $('aside').classList.add('open');
            break
        case 'close':
            $('aside').classList.remove('open');
            break
        case 'exit':
            teardownAtlas();
            clearTimeout(timer);
            document.onkeydown = document.onclick = document.onchange = null;
            document.body.replaceChildren(...originalNodes);
            $('link[href="panel.css"]').remove();
            $('link[href="style.css"]').disabled = false;
            originalNodes = null;
            state = null;
            historyItems.clear();
            break;
        case 'reset':
            state = sample();
            historyItems.clear();
            read = [];
            mark([]);
            action('page:0');
            break
        case 'refresh':
            if (atlas && mode === 'quake') {
                if (!document.getElementById('tileAlert').hidden) tiles?.redraw?.();
                await fetchQuakes();
                return
            }
            await sync();
            draw();
            toast(demo ? 'Örnek veriler gösteriliyor' : 'Veriler güncellendi');
            break
        case 'in':
        case 'out':
        case 'center':
            zoom = a === 'center' ? 1 : Math.max(.5, Math.min(8, zoom * (a === 'in' ? 1.35 : 1 / 1.35)));
            if (a === 'center') dx = dy = 0;
            transform();
            break
        case 'clear':
            layer = 'all';
            filter = {};
            draw();
            break
        case 'street': {
            let o = get(b === 'disaster' ? state.d : state.r, c)
            let iframe = document.createElement('iframe')
            iframe.title = "OpenStreetMap"
            iframe.referrerPolicy = "no-referrer"
            iframe.style = "width:100%;height:220px;border:0"
            let bounds = [o.lon - .04, o.lat - .03, o.lon + .04, o.lat + .03]
            iframe.src = "https://www.openstreetmap.org/export/embed.html?" + new URLSearchParams({
                bbox: bounds.join(','),
                layer: 'mapnik',
                marker: [o.lat, o.lon].join(',')
            })
            $('#street').replaceChildren(iframe)
            break
        }
        case 'point':
            pointForm(b, c);
            break
        case 'score':
            scoreForm(b);
            break
        case 'team':
            teamForm(b);
            break
        case 'assign':
            assignForm(b);
            break
        case 'task':
            taskForm();
            break
        case 'history':
            await historyForm(b);
            break
        case 'aid':
            if (b === 'new') {
                aidRequestForm()
            } else if (b === 'decide') {
                const decideStatus = cmd.split(':').slice(3).join(':')
                aidDecisionModal(+c, decideStatus)
            }
            break
                case 'stock:in':
            await stockMovementModal('giris')
            break
        case 'stock:out':
            await stockMovementModal('cikis')
            break
        case 'stock:count':
            await stockCountModal(b)
            break
        case 'stock:warehouse':
            stockWarehouseModal()
            break
        case 'stock:product':
            stockProductModal()
            break
        case 'dismiss':
            $('dialog').close();
            break
        case 'print':
            window.print();
            break
        case 'notice': {
            let n = notices()[+b];
            mark([n.key]);
            await action(n.go);
            break
        }
        case 'readAll':
            mark(notices().map(n => n.key));
            draw();
            break
    }
}
export async function openPanel(user) {
    if (!user || !user.role) throw Error('Operasyon paneli için oturum açmanız gerekir.')
    demo = false
    readonly = false
    me = user
    await launch()
}

export async function openDemo() {
    demo = true
    readonly = true
    me = {
        name: 'Örnek kullanıcı',
        role: 'operator'
    }
    state = sample()
    await launch()
}

async function launch() {
    mode = 'records';
    page = 0;
    layer = 'all';
    filter = {};
    zoom = 1;
    dx = dy = 0;
    read = [];
    historyItems.clear();
    if (!staff()) page = 3
    if (!demo) {
        try {
            await sync()
        } catch (e) {
            alert(e.message);
            return
        }
    }
    if (!demo) {
        let css = document.createElement('link');
        css.rel = 'stylesheet';
        css.href = 'panel.css';
        document.head.append(css);
        originalNodes = [...document.body.childNodes];
        $('link[href="style.css"]').disabled = true;
        window.addEventListener('session-expired', () => location.reload(), true)
    }
    document.body.innerHTML = '<div id="panel"></div><dialog></dialog><div id="toast" role="status" hidden></div>'
    try {
        read = JSON.parse(localStorage.getItem(key()) || '[]')
    } catch {}
    document.onkeydown = e => {
        if ($('dialog')?.open) return
        if (e.key === 'Escape') $('aside')?.classList.remove('open')
        if (e.key.toLowerCase() === 'k' && (e.ctrlKey || e.metaKey)) {
            e.preventDefault();
            searchDialog()
        }
        if (e.target.closest('.pin') && ['Enter', ' '].includes(e.key)) {
            e.preventDefault();
            action(e.target.closest('.pin').dataset.action)
        }
    }
    document.onclick = e => {
        if ($('aside.open') && !e.target.closest('aside')) {
            $('aside').classList.remove('open');
            return
        }
        let a = e.target.closest('[data-action]');
        if (a) action(a.dataset.action).catch(err => toast(err.message));
        else if (!e.target.closest('aside')) $('aside')?.classList.remove('open')
    }
    document.onchange = e => {
        let k = e.target.dataset.filter;
        if (k) {
            layer = 'all';
            if (k === 'kind') delete filter.active;
            filter[k] = e.target.value;
            if (filter.start && filter.end && filter.start > filter.end) {
                filter[k] = '';
                toast('Başlangıç tarihi bitişi geçemez.')
            }
            draw()
        }
    }
    draw()
}


