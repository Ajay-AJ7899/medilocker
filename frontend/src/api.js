import { useEffect, useState } from 'react'

export async function request(path, data, signal) {
  const options = data ? {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  } : { signal }
  const response = await fetch('/api' + path, options)
  if (!response.ok) {
    const problem = await response.json().catch(() => ({}))
    const message = typeof problem.detail === 'string' ? problem.detail :
      response.status === 422 ? 'Check the entered values.' : 'Request failed. Please retry.'
    throw new Error(message)
  }
  return response.json()
}

export function useApi(path) {
  const [result, setResult] = useState({})
  const [attempt, setAttempt] = useState(0)
  useEffect(() => {
    const controller = new AbortController()
    request(path, null, controller.signal)
      .then(data => setResult({ path, data }))
      .catch(() => {
        if (!controller.signal.aborted) setResult({ path, error: true })
      })
    return () => controller.abort()
  }, [path, attempt])

  function retry() {
    setResult({})
    setAttempt(attempt + 1)
  }
  return { ...(result.path === path ? result : {}), retry }
}
