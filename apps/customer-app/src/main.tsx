import { useEffect, useState } from 'react'
import { api, mount, Orders, Price, som } from '../../../packages/shared'

type Place = { id: number; name: string; category: string; is_open: boolean }
type Item = { id: number; name: string; price_uzs: number }

function Customer() {
  const [tab, setTab] = useState<'menu' | 'orders'>('menu')
  const [places, setPlaces] = useState<Place[]>([])
  const [basket, setBasket] = useState<{ rid: number; cart: Record<number, number> }>(() => JSON.parse(localStorage.getItem('basket') ?? '{"rid":0,"cart":{}}'))
  const [menu, setMenu] = useState<Item[]>([])
  const [address, setAddress] = useState('')
  const [pos, setPos] = useState({ lat: 39.9606, lon: 68.3958, gps: false })
  const [price, setPrice] = useState<Price>()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const { rid, cart } = basket
  const fail = (e: Error) => setError(e.message)

  useEffect(() => { api<Place[]>('/restaurants').then(setPlaces).catch(fail) }, [])
  useEffect(() => { if (rid) api<Item[]>(`/restaurants/${rid}/menu`).then(setMenu).catch(fail) }, [rid])
  useEffect(() => { localStorage.setItem('basket', JSON.stringify(basket)) }, [basket])

  const lines = Object.entries(cart).filter(([, q]) => q > 0).map(([id, qty]) => ({ item_id: Number(id), qty }))
  const body = { restaurant_id: rid, address, lat: pos.lat, lon: pos.lon, lines }
  const add = (id: number, d: number) => { setPrice(undefined); setBasket({ rid, cart: { ...cart, [id]: Math.max(0, Math.min(50, (cart[id] ?? 0) + d)) } }) }
  function open(id: number) {
    if (id === rid) return
    if (lines.length && !confirm('Savat tozalansinmi?')) return
    setMenu([]); setPrice(undefined); setBasket({ rid: id, cart: {} })
  }
  async function send(order: boolean) {
    setBusy(true); setError('')
    try {
      if (order) { await api('/orders', body); setBasket({ rid, cart: {} }); setPrice(undefined); setTab('orders') }
      else setPrice(await api<Price>('/quote', body))
    } catch (e) { fail(e as Error) }
    setBusy(false)
  }

  return <>
    <div className="row">
      <button className={tab === 'menu' ? '' : 'alt'} onClick={() => setTab('menu')}>Menyu</button>
      <button className={tab === 'orders' ? '' : 'alt'} onClick={() => setTab('orders')}>Buyurtmalarim</button>
    </div>
    {tab === 'orders' ? <Orders role="CUSTOMER" /> : <>
      {places.map(p => <button className={p.id === rid ? '' : 'alt'} key={p.id} disabled={!p.is_open} onClick={() => open(p.id)}>{p.name} · {p.category}{!p.is_open && ' (yopiq)'}</button>)}
      {menu.map(i => <div className="card row" key={i.id}>
        <div><b>{i.name}</b><div className="note">{som(i.price_uzs)}</div></div>
        <div className="row"><button className="alt" aria-label="Kamaytirish" onClick={() => add(i.id, -1)}>−</button>{cart[i.id] ?? 0}<button aria-label="Qo‘shish" onClick={() => add(i.id, 1)}>+</button></div>
      </div>)}
      {lines.length > 0 && <div className="card">
        <input placeholder="Manzil" value={address} onChange={e => { setAddress(e.target.value); setPrice(undefined) }} />
        <button className="alt" onClick={() => navigator.geolocation?.getCurrentPosition(p => { setPos({ lat: p.coords.latitude, lon: p.coords.longitude, gps: true }); setPrice(undefined) }, () => setError('Joylashuv aniqlanmadi'))}>📍 {pos.gps ? 'Joylashuv olindi' : 'Joylashuvimni olish (hozir: Zomin markazi)'}</button>
        {price && <>
          <div className="row"><span>Taomlar</span><span>{som(price.food)}</span></div>
          <div className="row"><span>Xizmat haqi</span><span>{som(price.food_service_fee)}</span></div>
          <div className="row"><span>Yetkazish (~{price.distance_km} km)</span><span>{som(price.delivery)}</span></div>
          <div className="row"><span>Kuryer xizmati</span><span>{som(price.courier_service_fee)}</span></div>
          <div className="row"><b>Jami</b><b>{som(price.total)}</b></div>
        </>}
        <p className="note">Demo: to‘lov ulanmagan, pul olinmaydi.</p>
        <button disabled={busy || address.trim().length < 3} onClick={() => send(!!price)}>{price ? 'Buyurtma berish' : 'Narxni hisoblash'}</button>
      </div>}
    </>}
    {error && <p className="error">{error}</p>}
  </>
}

mount('CUSTOMER', 'Mijoz', '+998900000001', <Customer />)
