import { ReactNode, StrictMode, useCallback, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'

export type Role = 'CUSTOMER' | 'RESTAURANT_OWNER' | 'COURIER'
export type Price = { food: number; food_service_fee: number; delivery: number; courier_service_fee: number; total: number; distance_km: string }
type Order = { id: number; number: string; status: string; version: number; address?: string; items?: { name: string; qty: number }[]; pricing?: Price }

export const som = (n: number) => `${n.toLocaleString('ru-RU')} so‘m`

export async function api<T>(path: string, body?: unknown): Promise<T> {
  const token = localStorage.getItem('token')
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (token) headers.Authorization = `Bearer ${token}`
  const res = await fetch(`/api/v1${path}`, { method: body ? 'POST' : 'GET', headers, body: body ? JSON.stringify(body) : undefined })
  const data = await res.json().catch(() => null)
  if (res.status === 401 && token) { localStorage.removeItem('token'); location.reload() }
  if (!res.ok) throw new Error(data?.error?.message ?? 'Server bilan aloqa yo‘q')
  return data
}

const STATUS: Record<string, string> = { RESTAURANT_PENDING: 'Restoran javobi kutilmoqda', ACCEPTED: 'Qabul qilindi', PREPARING: 'Tayyorlanmoqda', READY_FOR_PICKUP: 'Kuryer kutilmoqda', COURIER_ASSIGNED: 'Kuryer biriktirildi', PICKED_UP: 'Kuryer oldi', ON_THE_WAY: 'Yo‘lda', DELIVERED: 'Yetkazildi', REJECTED: 'Rad etildi', CANCELLED: 'Bekor qilindi' }
const ACTION: Record<string, string> = { ACCEPTED: 'Qabul qilish', REJECTED: 'Rad etish', CANCELLED: 'Bekor qilish', PREPARING: 'Tayyorlashni boshlash', READY_FOR_PICKUP: 'Tayyor', COURIER_ASSIGNED: 'Buyurtmani olaman', PICKED_UP: 'Restorandan oldim', ON_THE_WAY: 'Yo‘lga chiqdim', DELIVERED: 'Yetkazdim' }
const NEXT: Record<Role, Record<string, string[]>> = {
  CUSTOMER: { RESTAURANT_PENDING: ['CANCELLED'], ACCEPTED: ['CANCELLED'] },
  RESTAURANT_OWNER: { RESTAURANT_PENDING: ['ACCEPTED', 'REJECTED'], ACCEPTED: ['PREPARING'], PREPARING: ['READY_FOR_PICKUP'] },
  COURIER: { READY_FOR_PICKUP: ['COURIER_ASSIGNED'], COURIER_ASSIGNED: ['PICKED_UP'], PICKED_UP: ['ON_THE_WAY'], ON_THE_WAY: ['DELIVERED'] },
}

export function Orders({ role }: { role: Role }) {
  const [orders, setOrders] = useState<Order[]>()
  const [error, setError] = useState('')
  const [offline, setOffline] = useState(false)
  const [busy, setBusy] = useState(false)
  const load = useCallback(() => api<Order[]>('/orders').then(o => { setOrders(o); setOffline(false) }).catch(() => setOffline(true)), [])
  useEffect(() => { load(); const t = setInterval(load, 4000); return () => clearInterval(t) }, [load])

  async function move(o: Order, to: string) {
    let reason = ''
    if (to === 'REJECTED' || to === 'CANCELLED') {
      reason = prompt('Sababini yozing')?.trim() ?? ''
      if (!reason) return
    } else if (to === 'DELIVERED' && !confirm('Yetkazilganini tasdiqlaysizmi?')) return
    setBusy(true); setError('')
    try { await api(`/orders/${o.id}/transition`, { to, version: o.version, reason }) } catch (e) { setError((e as Error).message) }
    await load(); setBusy(false)
  }

  return <>
    {offline && <p className="error">Aloqa yo‘q, qayta urinilmoqda…</p>}
    {error && <p className="error">{error}</p>}
    {!orders ? <p>Yuklanmoqda…</p> : !orders.length && <p className="note">Hozircha buyurtma yo‘q</p>}
    {orders?.map(o => <div className="card" key={o.id}>
      <div className="row"><b>{o.number}</b><span>{STATUS[o.status] ?? o.status}</span></div>
      {o.items?.map(i => <div key={i.name}>{i.qty} × {i.name}</div>)}
      {o.address && <div className="note">📍 {o.address}</div>}
      {o.pricing && <b>{som(o.pricing.total)}</b>}
      {NEXT[role][o.status]?.map(to => <button key={to} disabled={busy} className={to === 'REJECTED' || to === 'CANCELLED' ? 'alt' : ''} onClick={() => move(o, to)}>{ACTION[to]}</button>)}
    </div>)}
  </>
}

function Shell({ role, title, demo, children }: { role: Role; title: string; demo: string; children: ReactNode }) {
  const [signed, setSigned] = useState(!!localStorage.getItem('token'))
  const [phone, setPhone] = useState(demo)
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  async function login() {
    try {
      const r = await api<{ token: string; roles: string[] }>('/auth/login', { phone, password })
      if (!r.roles.includes(role)) throw new Error('Bu akkaunt ushbu ilova uchun emas')
      localStorage.setItem('token', r.token); setSigned(true)
    } catch (e) { setError((e as Error).message) }
  }
  return <>
    <header><b>ZaaminEats · {title}</b>{signed && <button onClick={() => { localStorage.clear(); setSigned(false) }}>Chiqish</button>}</header>
    <main>{signed ? children : <form className="card" onSubmit={e => { e.preventDefault(); login() }}>
      <input aria-label="Telefon" value={phone} onChange={e => setPhone(e.target.value)} />
      <input aria-label="Parol" type="password" placeholder="Parol" value={password} onChange={e => setPassword(e.target.value)} />
      {error && <p className="error">{error}</p>}
      <button>Kirish</button>
    </form>}</main>
  </>
}

export function mount(role: Role, title: string, demo: string, app: ReactNode) {
  createRoot(document.getElementById('root')!).render(<StrictMode><Shell role={role} title={title} demo={demo}>{app}</Shell></StrictMode>)
}
