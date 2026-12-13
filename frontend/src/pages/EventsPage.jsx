import { useState } from 'react'
import { EventCard } from '../components/EventCard'
import { EventFilters } from '../components/EventFilters'
import { Feedback, Loading } from '../components/Feedback'
import { useAuth } from '../context/AuthContext'
import { useClock } from '../context/useClock'
import { useCollection } from '../context/useCollection'

export function EventsPage() {
  const { api } = useAuth()
  const now = useClock()
  const [query, setQuery] = useState('')
  const [confirmation, setConfirmation] = useState('')
  const events = useCollection(query ? `/events/search?${query}` : '/events')

  async function book(id, tickets) {
    setConfirmation('')
    const booking = await api(`/events/${id}/book`, { method: 'POST', body: { tickets } })
    events.replace(booking.event)
    setConfirmation(`Booked ${booking.tickets} ${booking.tickets === 1 ? 'ticket' : 'tickets'} for ${booking.event.name}.`)
  }

  function search(filters) {
    if (filters === query) events.reload()
    else setQuery(filters)
  }

  return (
    <main className="container">
      <section className="hero">
        <div>
          <h1>Find your<br />next event.</h1>
          <p>Discover upcoming concerts, conferences, sports and theatre.</p>
        </div>
        <div className="hero-art" aria-hidden="true"><div className="ticket-art"><i /><i /><i /></div></div>
      </section>
      <section aria-labelledby="events-heading">
        <div className="section-heading"><h2 id="events-heading">{query ? 'Search results' : 'Upcoming events'}</h2></div>
        <EventFilters onSearch={search} disabled={events.pending} />
        <Feedback error={events.error} message={confirmation} />
        {events.pending && <Loading>Finding events…</Loading>}
        {!events.pending && !events.items.length && !events.error && <p className="empty">No events match your search.</p>}
        <div className="event-grid" aria-busy={events.pending}>
          {events.items.map((event) => <EventCard key={event.id} event={event} now={now} onBook={book} />)}
        </div>
      </section>
    </main>
  )
}
