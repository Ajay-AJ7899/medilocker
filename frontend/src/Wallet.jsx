import { useEffect, useRef, useState } from 'react'
import { LogOut, QrCode, Wallet, X } from 'lucide-react'
import { QrDialog } from './Emergency'
import { request } from './api'

function metaMask() {
  let provider
  function announced({ detail }) {
    if (detail?.info?.rdns === 'io.metamask') provider = detail.provider
  }
  window.addEventListener('eip6963:announceProvider', announced)
  window.dispatchEvent(new Event('eip6963:requestProvider'))
  window.removeEventListener('eip6963:announceProvider', announced)
  return provider || (window.ethereum?.isMetaMask ? window.ethereum : null)
}

async function login() {
  const provider = metaMask()
  if (!provider) throw new Error('Open this page in a browser with the MetaMask extension enabled.')
  const [address] = await provider.request({ method: 'eth_requestAccounts' })
  const chain = await provider.request({ method: 'eth_chainId' })
  const { message } = await request('/auth/challenge', { address, chain_id: Number(chain) })
  const hex = Array.from(new TextEncoder().encode(message), b => b.toString(16).padStart(2, '0')).join('')
  const signature = await provider.request({ method: 'personal_sign', params: ['0x' + hex, address] })
  return request('/auth/verify', { signature })
}

function Locker({ initial, saved }) {
  const [qr, setQr] = useState(false)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')
  const [dirty, setDirty] = useState(false)
  async function submit(event) {
    event.preventDefault()
    const { notes, publish, ...summary } = Object.fromEntries(new FormData(event.currentTarget))
    setBusy(true)
    try {
      const record = await request('/locker', { address: initial.address, notes, publish: !!publish, summary })
      saved(record)
      setDirty(false)
      setNotice(record.code ? 'Saved. Your emergency QR is active.' :
        initial.code ? 'Saved. The old QR link has been revoked.' : 'Saved privately.')
    } catch (error) {
      setNotice(error.message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <>
      <p>Use fictional data only. Enter only what you want people to see on the emergency card.</p>
      <form onSubmit={submit} onChange={() => { setNotice(''); setDirty(true) }}>
        <fieldset disabled={busy}>
          <label>Display name<input name="name" required maxLength="100" defaultValue={initial.summary.name} /></label>
          <div className="inputs">
            {['allergies', 'medications', 'conditions', 'contact'].map(key => (
              <label key={key}>{key === 'contact' ? 'Emergency contact' : key[0].toUpperCase() + key.slice(1)}
                <input name={key} maxLength={key === 'contact' ? 150 : 300} defaultValue={initial.summary[key]} />
              </label>
            ))}
          </div>
          <label className="share">
            <input type="checkbox" name="publish" defaultChecked={!!initial.code} />
            Share the fields above with anyone who has the QR link
          </label>
          {initial.code && <small>Uncheck and save to revoke this code. Share again to create a new one.</small>}
          <label>Private record notes
            <textarea name="notes" rows="3" maxLength="10000" defaultValue={initial.notes}
              placeholder="These notes stay out of the QR summary." />
          </label>
          <div className="actions">
            <button className="primary">Save locker</button>
            {initial.code && <button type="button" disabled={dirty} onClick={() => setQr(true)}>
              <QrCode /> Emergency QR
            </button>}
          </div>
        </fieldset>
        {notice && <output>{notice}</output>}
      </form>
      {qr && <QrDialog code={initial.code} name={initial.summary.name} close={() => setQr(false)} />}
    </>
  )
}

export default function WalletMenu() {
  const dialog = useRef(null)
  const [address, setAddress] = useState(null)
  const [record, setRecord] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    request('/auth/session').then(session => {
      if (active) setAddress(session.address)
    }).catch(() => {})
    return () => { active = false }
  }, [])

  useEffect(() => {
    if (!address) return
    const provider = metaMask()
    function changed(accounts) {
      if (accounts[0]?.toLowerCase() === address.toLowerCase()) return
      setAddress(null)
      setRecord(null)
      request('/auth/logout', {}).catch(() => setError('Sign out failed. Reload and try again.'))
    }
    provider?.on?.('accountsChanged', changed)
    return () => provider?.removeListener?.('accountsChanged', changed)
  }, [address])

  async function authenticate(action) {
    setBusy(true)
    setError('')
    setRecord(null)
    try {
      const session = action === 'login' ? await login()
        : action === 'logout' ? await request('/auth/logout', {}) : await request('/auth/session')
      setAddress(session.address)
      if (session.address) {
        const current = await request('/locker')
        if (current.address !== session.address) throw new Error('Wallet changed. Please reopen your locker.')
        setRecord(current)
      }
      if (action === 'logout') dialog.current.close()
    } catch (err) {
      setError(err.code === 4001 ? 'Sign-in cancelled.' : err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <button className="wallet-button" onClick={() => {
        dialog.current.showModal()
        authenticate('session')
      }}>
        <Wallet /> {address ? 'My locker' : 'MetaMask login'}
      </button>
      <dialog className="locker" ref={dialog} aria-labelledby="locker-title"
        onClose={() => setRecord(null)} onCancel={event => { if (busy) event.preventDefault() }}>
        <div className="row">
          <h2 id="locker-title"><Wallet /> {address ? 'My locker' : 'MetaMask login'}</h2>
          <button disabled={busy} aria-label="Close" onClick={() => dialog.current.close()}><X /></button>
        </div>
        {address ? (
          <div className="row account">
            <small>{address.slice(0, 6)}…{address.slice(-4)}</small>
            <button disabled={busy} onClick={() => authenticate('logout')}><LogOut /> Sign out</button>
          </div>
        ) : (
          <>
            <p>Sign in to save private notes and manage your emergency QR. Use fictional records and a test wallet only.</p>
            <p>Choose your account and sign a one-time message in MetaMask. No transaction or payment is needed.</p>
            <button className="primary" disabled={busy} onClick={() => authenticate('login')}>
              {busy ? 'Please wait…' : 'Sign in with MetaMask'}
            </button>
          </>
        )}
        {address && record && <Locker initial={record} saved={setRecord} />}
        {error && <p role="alert">{error}</p>}
      </dialog>
    </>
  )
}
