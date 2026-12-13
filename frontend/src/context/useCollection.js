import { useEffect, useState } from 'react'
import { useAuth } from './AuthContext'

export function useCollection(path) {
  const { api } = useAuth()
  const [state, setState] = useState({ items: [], pending: true, error: '' })
  const [revision, setRevision] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    setState((current) => ({ ...current, pending: true, error: '' }))
    api(path, { signal: controller.signal })
      .then((items) => {
        if (!controller.signal.aborted) setState({ items, pending: false, error: '' })
      })
      .catch((error) => {
        if (!controller.signal.aborted) setState({ items: [], pending: false, error: error.message })
      })
    return () => controller.abort()
  }, [api, path, revision])

  function reload() {
    setRevision((value) => value + 1)
  }

  function replace(item) {
    setState((current) => ({
      ...current,
      items: current.items.map((entry) => entry.id === item.id ? item : entry),
    }))
  }

  return { ...state, reload, replace }
}
