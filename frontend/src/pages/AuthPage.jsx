import { useState } from 'react'
import { request } from '../api/client'
import { Feedback } from '../components/Feedback'
import { useAuth } from '../context/AuthContext'

export function AuthPage() {
  const { signIn } = useAuth()
  const [register, setRegister] = useState(false)
  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)

  async function submit(event) {
    event.preventDefault()
    const values = Object.fromEntries(new FormData(event.currentTarget))
    const credentials = { email: values.email, password: values.password }
    setPending(true)
    setError('')
    try {
      if (register) {
        await request('/auth/register', { method: 'POST', body: values })
      }
      await signIn(credentials)
    } catch (failure) {
      setError(failure.message)
    } finally {
      setPending(false)
    }
  }

  return (
    <main className="auth-layout">
      <section className="auth-intro">
        <h1>Go where the good nights begin.</h1>
        <p>Find something worth going out for and keep your tickets in one place.</p>
      </section>
      <section className="auth-panel">
        <h2>{register ? 'Create your account' : 'Sign in'}</h2>
        <Feedback error={error} />
        <form onSubmit={submit} className="form-stack">
          {register && <label>Name<input name="name" autoComplete="name" required maxLength={100} /></label>}
          <label>Email<input name="email" type="email" autoComplete="email" required /></label>
          <label>Password<input name="password" type="password" required minLength={register ? 8 : undefined}
            autoComplete={register ? 'new-password' : 'current-password'} /></label>
          <button className="button primary" disabled={pending}>
            {pending ? 'Working…' : register ? 'Create account' : 'Sign in'}
          </button>
        </form>
        <button className="text-button" disabled={pending} onClick={() => {
          setError('')
          setRegister(!register)
        }}>{register ? 'Already registered? Sign in' : 'New here? Create an account'}</button>
      </section>
    </main>
  )
}
