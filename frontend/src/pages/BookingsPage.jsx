import { useState } from 'react'
import { EventDetails, formatDate, formatMoney } from '../components/EventDetails'
import { Feedback, Loading } from '../components/Feedback'
import { useAuth } from '../context/AuthContext'
import { useClock } from '../context/useClock'
import { useCollection } from '../context/useCollection'

export function BookingsPage() {
  const { api } = useAuth()
  const now = useClock()
  const bookings = useCollection('/bookings/me')
  const [pendingId, setPendingId] = useState(null)
  const [feedback, setFeedback] = useState({})

  async function cancel(booking) {
    if (!window.confirm(`Cancel your booking for ${booking.event.name}?`)) return
    setPendingId(booking.id)
    setFeedback({})
    try {
      const updated = await api(`/bookings/${booking.id}/cancel`, { method: 'POST' })
      bookings.replace(updated)
      setFeedback({ message: 'Booking cancelled. Your seats have been released.' })
    } catch (error) {
      setFeedback({ error: error.message })
    } finally {
      setPendingId(null)
    }
  }

  return (
    <main className="container inner-page">
      <h1>My Bookings</h1>
      <Feedback error={bookings.error || feedback.error} message={feedback.message} />
      {bookings.pending && <Loading>Loading your bookings…</Loading>}
      {!bookings.pending && !bookings.items.length && !bookings.error && (
        <p className="empty">You have no bookings yet. <a href="#events">Find an event</a>.</p>
      )}
      <div className="booking-list">
        {bookings.items.map((booking) => {
          const canCancel = booking.status === 'confirmed' && Date.parse(booking.event.starts_at) > now
          return (
            <article className="booking-card" key={booking.id}>
              <div>
                <span className={`status ${booking.status}`}>{booking.status}</span>
                <h2>{booking.event.name}</h2>
                <EventDetails event={booking.event} />
              </div>
              <div className="booking-summary">
                <strong>{booking.tickets} × {booking.tickets === 1 ? 'ticket' : 'tickets'} · {formatMoney(booking.total_price)}</strong>
                <p>Booked {formatDate(booking.booked_at)}</p>
                {canCancel && <button className="button secondary" disabled={pendingId !== null} onClick={() => cancel(booking)}>
                  {pendingId === booking.id ? 'Cancelling…' : 'Cancel booking'}
                </button>}
              </div>
            </article>
          )
        })}
      </div>
    </main>
  )
}
