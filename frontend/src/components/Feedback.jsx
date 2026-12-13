export function Feedback({ error, message }) {
  if (error) return <p className="feedback error" role="alert">{error}</p>
  if (message) return <p className="feedback success" role="status">{message}</p>
  return null
}

export function Loading({ children = 'Loading…' }) {
  return <p className="empty" role="status">{children}</p>
}
