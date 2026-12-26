import { useEffect, useRef, useState } from 'react'
import { X } from 'lucide-react'
import { request } from './api'

const fields = {
  age: 'Age (years)',
  glucose: 'Glucose (mg/dL)',
  bmi: 'BMI (kg/m²)',
  diabetes_pedigree: 'Diabetes pedigree',
  blood_pressure: 'Blood pressure (mmHg)',
  insulin: 'Insulin (µU/mL)',
  pregnancies: 'Pregnancies',
  skin_thickness: 'Skin thickness (mm)',
}

export default function ReviewDialog({ title, patient, close }) {
  const ref = useRef(null)
  const [pending, setPending] = useState(false)
  const [reply, setReply] = useState('')
  const manual = title === 'Manual assessment'
  const chat = title === 'Ask assistant'
  useEffect(() => {
    ref.current.showModal()
  }, [])

  async function submit(event) {
    event.preventDefault()
    setPending(true)
    setReply('')
    const values = Object.fromEntries(new FormData(event.currentTarget))
    try {
      if (manual) {
        const { prediction } = await request('/predict-manual', values)
        setReply(`Simulated score: ${prediction.probability}% · ${prediction.risk_level} risk`)
      } else {
        const data = await request(chat ? '/chat' : '/feedback', { patient_id: patient.id, ...values })
        setReply(chat ? data.response : data.message)
      }
    } catch (error) {
      setReply(error.message)
    } finally {
      setPending(false)
    }
  }

  return (
    <dialog ref={ref} onCancel={close} aria-labelledby="dialog-title">
      <div className="row">
        <h2 id="dialog-title">{title}</h2>
        <button onClick={close} aria-label="Close"><X /></button>
      </div>
      <p>{manual ? 'Use fictional values only. This demo cannot diagnose diabetes.'
        : patient.name + ' · ' + patient.id}</p>
      <form onSubmit={submit} onChange={() => setReply('')}>
        <fieldset disabled={pending}>
          {manual ? (
            <div className="inputs">
              {Object.entries(fields).map(([name, label]) => (
                <label key={name}>{label}
                  <input required type="number" min="0" step="any" name={name} />
                </label>
              ))}
            </div>
          ) : chat ? (
            <label>Ask about the score or lab values
              <input name="message" required placeholder="What affects the score?" />
            </label>
          ) : (
            <>
              <label>Reviewer ID<input required name="doctor_address" placeholder="Demo reviewer" /></label>
              <label>Decision<select name="status"><option>Approved</option><option>Rejected</option></select></label>
              <label>Comments (optional)<textarea name="comments" rows="3" /></label>
              <small>Feedback is cleared when the server restarts.</small>
            </>
          )}
          <button className="primary">{pending ? 'Sending…' : manual ? 'Calculate score' : chat ? 'Ask' : 'Submit feedback'}</button>
        </fieldset>
        {reply && <output>{reply}</output>}
      </form>
    </dialog>
  )
}
