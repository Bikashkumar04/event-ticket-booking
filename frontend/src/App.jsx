import { useEffect, useState } from 'react'
import { Loading, Feedback } from './components/Feedback'
import { useAuth } from './context/AuthContext'
import { AdminPage } from './pages/AdminPage'
import { AuthPage } from './pages/AuthPage'
import { BookingsPage } from './pages/BookingsPage'
import { EventsPage } from './pages/EventsPage'

const readPage = () => window.location.hash.slice(1) || 'events'

export function App() {
  const { user, token, signOut, sessionError, retrySession } = useAuth()
  const [page, setPage] = useState(readPage)

  useEffect(() => {
    function navigate() {
      setPage(readPage())
      window.scrollTo(0, 0)
    }
    window.addEventListener('hashchange', navigate)
    return () => window.removeEventListener('hashchange', navigate)
  }, [])

  const admin = user?.role === 'admin'
  const currentPage = page === 'bookings' || (page === 'admin' && admin) ? page : 'events'
  let content = <AuthPage />
  if (user) {
    if (currentPage === 'bookings') content = <BookingsPage />
    else if (currentPage === 'admin') content = <AdminPage />
    else content = <EventsPage />
  } else if (token) {
    content = (
      <main className="container inner-page">
        {sessionError ? (
          <>
            <Feedback error={sessionError} />
            <div className="actions">
              <button className="button secondary" onClick={retrySession}>Retry</button>
              <button className="text-button" onClick={signOut}>Sign out</button>
            </div>
          </>
        ) : <Loading>Restoring your session…</Loading>}
      </main>
    )
  }

  return (
    <>
      <header className="site-header">
        <div className="container masthead">
          <a href="#events" className="wordmark"><span aria-hidden="true" />Gatherline</a>
          {user && (
            <>
              <nav aria-label="Main navigation">
                <a href="#events" aria-current={currentPage === 'events' ? 'page' : undefined}>Events</a>
                <a href="#bookings" aria-current={currentPage === 'bookings' ? 'page' : undefined}>My Bookings</a>
                {admin && <a href="#admin" aria-current={currentPage === 'admin' ? 'page' : undefined}>Admin</a>}
              </nav>
              <button className="text-button sign-out" onClick={() => {
                window.location.hash = 'events'
                signOut()
              }}>Sign out</button>
            </>
          )}
        </div>
      </header>
      {content}
    </>
  )
}
