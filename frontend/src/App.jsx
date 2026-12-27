import { useState } from 'react'
import {
  Activity, ArrowUpRight, ChartNoAxesColumn, ClipboardCheck, Cross, Droplet,
  FlaskConical, HeartPulse, MessageCircle, Plus, QrCode, Scale, Search, Syringe,
} from 'lucide-react'
import { useApi } from './api'
import ReviewDialog from './ReviewDialog'
import { QrDialog } from './Emergency'
import WalletMenu from './Wallet'

function Pending({ result }) {
  return result.error
    ? <div role="alert">Couldn’t load data. <button onClick={result.retry}>Retry</button></div>
    : <p role="status">Loading…</p>
}

function PatientList({ patients, current, onSelect }) {
  const [query, setQuery] = useState('')
  const matches = patients.filter(p =>
    (p.name + ' ' + p.id).toLowerCase().includes(query.trim().toLowerCase())
  )
  return (
    <aside className="panel">
      <h2>Patients <span className="count">{patients.length}</span></h2>
      <label className="search">
        <Search size={17} />
        <input type="search" aria-label="Search patients" placeholder="Search name or ID"
          value={query} onChange={e => setQuery(e.target.value)} />
      </label>
      <div className="patients">
        {matches.map(p => (
          <button key={p.id} aria-pressed={current.id === p.id} onClick={() => onSelect(p.id)}>
            <span className="avatar">{p.name.split(' ').map(part => part[0]).join('')}</span>
            <span>{p.name}<small>{p.id}</small></span>
          </button>
        ))}
        {!matches.length && <p>No matching patients.</p>}
      </div>
    </aside>
  )
}

function Score({ id }) {
  const result = useApi('/predict/' + id)
  if (!result.data) return <Pending result={result} />
  const { probability, risk_level } = result.data.prediction
  const { impacts } = result.data.explanation
  const max = Math.max(...impacts.map(i => Math.abs(i.value)), 0.01)
  return (
    <div className="assessment">
      <section className="panel score">
        <h2><Activity /> Diabetes risk score</h2>
        <div className="gauge">
          <svg viewBox="0 0 200 108" aria-hidden="true">
            <path d="M9 99a91 91 0 0 1 182 0" />
            <path d="M9 99a91 91 0 0 1 182 0" pathLength="100"
              strokeDasharray={probability + ' 100'} />
          </svg>
          <strong>{probability}<span>%</span></strong>
        </div>
        <b className={'badge ' + risk_level}>{risk_level} risk</b>
      </section>
      <section className="panel factors">
        <h2><ChartNoAxesColumn /> Score factors</h2>
        {impacts.map(({ feature, value }) => (
          <div className="impact" key={feature}>
            {feature}
            <span className="track">
              <span style={{ width: Math.abs(value) / max * 100 + '%' }}
                className={value < 0 ? 'negative' : ''} />
            </span>
            <strong>{value > 0 && '+'}{value.toFixed(2)}</strong>
          </div>
        ))}
        <small>Illustrative effects on the simulated score</small>
      </section>
    </div>
  )
}

function Profile({ patient, open }) {
  const labs = patient.lab_values
  const metrics = [
    [<Droplet />, 'Glucose', labs.glucose, 'mg/dL'],
    [<Scale />, 'BMI', labs.bmi, 'kg/m²'],
    [<HeartPulse />, 'Blood pressure', labs.blood_pressure, 'mmHg'],
    [<Syringe />, 'Insulin', labs.insulin, 'µU/mL'],
  ]
  return (
    <article>
      <div className="row profile">
        <div>
          <h2>{patient.name}</h2>
          <p>{patient.id} · {patient.age} years · {patient.gender}</p>
        </div>
        <div className="actions">
          <button className="wallet-button" onClick={() => open('QR')}><QrCode /> Emergency QR</button>
          <button onClick={() => open('Ask assistant')}><MessageCircle /> Ask assistant</button>
          <button onClick={() => open('Feedback')}><ClipboardCheck /> Feedback</button>
        </div>
      </div>
      <Score id={patient.id} />
      <section className="panel records">
        <h2><FlaskConical /> Lab values</h2>
        <div className="metrics">
          {metrics.map(([icon, label, value, unit]) => (
            <div key={label}>
              <small>{icon} {label}</small>
              <strong>{value}</strong> {unit}
            </div>
          ))}
        </div>
        <dl>
          <dt>Symptoms</dt><dd>{patient.symptoms.join(', ')}</dd>
          <dt>Medical history</dt><dd>{patient.medical_history.join(', ') || 'None recorded'}</dd>
          <dt>Family history</dt><dd>{labs.family_history ? 'Yes' : 'No'}</dd>
        </dl>
      </section>
    </article>
  )
}

export default function App() {
  const result = useApi('/patients')
  const [id, select] = useState(null)
  const [dialog, open] = useState(null)
  const patients = result.data
  const current = patients?.find(p => p.id === id) ?? patients?.[0]
  return (
    <>
      <header>
        <div className="wrap row">
          <strong className="brand"><Cross /> MediLocker</strong>
          <div className="actions">
            <a href="/docs" target="_blank" rel="noreferrer">API docs <ArrowUpRight /></a>
            <WalletMenu />
          </div>
        </div>
      </header>
      <main className="wrap">
        <div className="row title">
          <div>
            <h1>Patient overview</h1>
            <p>Demo only · Synthetic records and simulated scores. Use fictional data only.</p>
          </div>
          <button className="primary" onClick={() => open('Manual assessment')}>
            <Plus /> Manual assessment
          </button>
        </div>
        {!patients ? <Pending result={result} /> : current ? (
          <div className="workspace">
            <PatientList patients={patients} current={current} onSelect={select} />
            <Profile patient={current} open={open} />
          </div>
        ) : <p>No sample patients available.</p>}
        {dialog === 'QR'
          ? <QrDialog code={current.emergency_code} name={current.name} close={() => open(null)} />
          : dialog && <ReviewDialog title={dialog} patient={current} close={() => open(null)} />}
      </main>
    </>
  )
}
