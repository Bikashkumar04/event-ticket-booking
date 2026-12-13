import { useState } from 'react'
import { EventDetails, formatMoney } from './EventDetails'
import { Feedback } from './Feedback'

export function EventCard({ event, now, onBook }) {
  const [quantity, setQuantity] = useState('1')
  const [choosing, setChoosing] = useState(false)
  const [pending, setPending] = useState(false)
  const [error, setError] = useState('')
  const started = Date.parse(event.starts_at) <= now
  const soldOut = event.seats_available === 0

  async function submit(formEvent) {
    formEvent.preventDefault()
    setPending(true)
    setError('')
    try {
      await onBook(event.id, Number(quantity))
      setChoosing(false)
      setQuantity('1')
    } catch (failure) {
      setError(failure.message)
    } finally {
      setPending(false)
    }
  }

  return (
    <article className="event-card">
      <span className="category">{event.category}</span>
      <h3>{event.name}</h3>
      <EventDetails event={event} />
      <div className="event-meta">
        <strong>{formatMoney(event.ticket_price)}</strong>
        <span>{event.seats_available} seats available</span>
      </div>
      <Feedback error={error} />
      {choosing && !started && !soldOut ? (
        <form onSubmit={submit} className="quantity">
          <label>Tickets<input aria-label={`Tickets for ${event.name}`} type="number" min="1" max={Math.min(event.seats_available, 2147483647)}
            step="1" required value={quantity} onChange={(change) => setQuantity(change.target.value)} /></label>
          <button className="button primary" disabled={pending}>{pending ? 'Booking…' : 'Confirm booking'}</button>
          <button className="text-button" type="button" disabled={pending} onClick={() => setChoosing(false)}>Close</button>
        </form>
      ) : (
        <button className="button primary" disabled={started || soldOut} onClick={() => setChoosing(true)}>
          {started ? 'Event started' : soldOut ? 'Sold out' : 'Book'}
        </button>
      )}
    </article>
  )
}
