import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { request } from '../api/client'

const AuthContext = createContext(null)
const sessionKey = 'gatherline-token'

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => sessionStorage.getItem(sessionKey))
  const [user, setUser] = useState(null)
  const [sessionError, setSessionError] = useState('')
  const [attempt, setAttempt] = useState(0)

  const signOut = useCallback(() => {
    sessionStorage.removeItem(sessionKey)
    setToken(null)
    setUser(null)
    setSessionError('')
  }, [])

  useEffect(() => {
    if (!token) return
    const controller = new AbortController()
    request('/auth/me', { token, signal: controller.signal })
      .then(setUser)
      .catch((error) => {
        if (controller.signal.aborted) return
        if (error.status === 401) signOut()
        else setSessionError(error.message)
      })
    return () => controller.abort()
  }, [token, signOut, attempt])

  const api = useCallback(async (path, options = {}) => {
    try {
      return await request(path, { ...options, token })
    } catch (error) {
      if (error.status === 401) signOut()
      throw error
    }
  }, [token, signOut])

  async function signIn(credentials) {
    const session = await request('/auth/login', { method: 'POST', body: credentials })
    const identity = await request('/auth/me', { token: session.access_token })
    sessionStorage.setItem(sessionKey, session.access_token)
    setUser(identity)
    setToken(session.access_token)
  }

  function retrySession() {
    setSessionError('')
    setAttempt((count) => count + 1)
  }

  return (
    <AuthContext.Provider value={{ user, token, api, signIn, signOut, sessionError, retrySession }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
