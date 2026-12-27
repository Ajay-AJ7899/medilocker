import { Fragment, useEffect, useRef, useState } from 'react'
import { QRCodeCanvas } from 'qrcode.react'
import { Copy, Cross, Download, ExternalLink, Printer, QrCode, X } from 'lucide-react'
import { request } from './api'

export function QrDialog({ code, name, close }) {
  const dialog = useRef(null)
  const canvas = useRef(null)
  const [notice, setNotice] = useState('')
  const base = new URL(import.meta.env.VITE_EMERGENCY_ORIGIN || window.location.origin)
  const url = base.origin + '/#/emergency/' + code
  const local = ['127.0.0.1', 'localhost', '[::1]'].includes(base.hostname)

  useEffect(() => { dialog.current.showModal() }, [])

  function download() {
    const link = document.createElement('a')
    link.download = 'medilocker-emergency.png'
    link.href = canvas.current.toDataURL()
    link.click()
  }

  async function copy() {
    try {
      await navigator.clipboard.writeText(url)
      setNotice('Link copied')
    } catch {
      setNotice('Copy the link from the preview page.')
    }
  }

  return (
    <dialog ref={dialog} className="qr-dialog" aria-label="Emergency QR" onCancel={close}>
      <div className="row">
        <h2><QrCode /> Emergency QR</h2>
        <button onClick={close} aria-label="Close QR"><X /></button>
      </div>
      <div className="qr-body">
        <h3>{name}</h3>
        <p>Scan to open the read-only emergency summary.</p>
        <QRCodeCanvas value={url} ref={canvas} level="M" size={512} marginSize={4}
          aria-label={'Emergency QR code for ' + name} />
        <small>Demo only · Anyone with the link can read this summary.</small>
        {local && <small className="local">Local link · Use Preview on this device. A phone needs a reachable server.</small>}
      </div>
      <div className="qr-actions">
        <a className="primary" href={url} target="_blank" rel="noreferrer"><ExternalLink /> Preview</a>
        <button onClick={copy}><Copy /> Copy link</button>
        <button onClick={download}><Download /> Save PNG</button>
        <button onClick={() => window.print()}><Printer /> Print</button>
      </div>
      {notice && <output>{notice}</output>}
    </dialog>
  )
}

export default function Emergency({ code }) {
  const [card, setCard] = useState(null)
  const [error, setError] = useState('')
  useEffect(() => {
    let active = true
    request('/emergency', { code })
      .then(data => { if (active) setCard(data) })
      .catch(err => { if (active) setError(err.message) })
    return () => { active = false }
  }, [code])
  return (
    <main className="emergency">
      <strong className="brand"><Cross /> MediLocker</strong>
      <section className="panel">
        <small>Emergency summary · Read only</small>
        {error ? <p role="alert">{error}</p> : !card ? <p>Opening summary…</p> : (
          <>
            <h1>{card.name}</h1>
            <dl>
              {[
                ['Allergies', card.allergies], ['Medications', card.medications],
                ['Conditions', card.conditions], ['Emergency contact', card.contact],
              ].map(([label, value]) => (
                <Fragment key={label}>
                  <dt>{label}</dt>
                  <dd>{value || 'Not provided'}</dd>
                </Fragment>
              ))}
            </dl>
          </>
        )}
      </section>
      <p>Fictional demo data · Unverified · Do not use for medical care.</p>
    </main>
  )
}
