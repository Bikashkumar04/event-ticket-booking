import { useState } from 'react'
import { AdminEventForm } from '../components/AdminEventForm'
import { EventDetails } from '../components/EventDetails'
import { Feedback, Loading } from '../components/Feedback'
import { useAuth } from '../context/AuthContext'
import { useCollection } from '../context/useCollection'

export function AdminPage() {
  const { api } = useAuth()
  const events = useCollection('/events/manage')
  const [editor, setEditor] = useState(null)
  const [seatEvent, setSeatEvent] = useState(null)
  const [busy, setBusy] = useState(false)
  const [feedback, setFeedback] = useState({})

  async function mutate(path, method, body, message, finish) {
    setBusy(true)
    setFeedback({})
    try {
      await api(path, { method, body })
      finish?.()
      events.reload()
      setFeedback({ message })
    } catch (error) {
      setFeedback({ error: error.message })
    } finally {
      setBusy(false)
    }
  }

  function save(payload) {
    const id = editor.id
    mutate(id ? `/events/${id}` : '/events', id ? 'PUT' : 'POST', payload,
      id ? 'Event updated.' : 'Event created.', () => setEditor(null))
  }

  function addSeats(event) {
    event.preventDefault()
    const seats = Number(new FormData(event.currentTarget).get('seats'))
    mutate(`/events/${seatEvent}/add-seats`, 'POST', { seats }, 'Seats added.', () => setSeatEvent(null))
  }

  function remove(event) {
    if (window.confirm(`Delete ${event.name}?`)) {
      mutate(`/events/${event.id}`, 'DELETE', undefined, 'Event deleted.')
    }
  }

  return (
    <main className="container inner-page">
      <div className="section-heading">
        <h1>Manage events</h1>
        <button className="button primary" disabled={busy} onClick={() => setEditor({})}>New event</button>
      </div>
      <Feedback error={events.error || feedback.error} message={feedback.message} />
      {editor && <AdminEventForm key={editor.id || 'new'} event={editor.id ? editor : null}
        busy={busy} onSave={save} onClose={() => setEditor(null)} />}
      {events.pending && <Loading>Loading events…</Loading>}
      {!events.pending && !events.items.length && !events.error && <p className="empty">No events have been created.</p>}
      <div className="booking-list">
        {events.items.map((event) => (
          <article className="booking-card" key={event.id}>
            <div>
              <span className="category">{event.code}</span>
              <h2>{event.name}</h2>
              <EventDetails event={event} />
              <p>{event.seats_available} seats available</p>
            </div>
            <div className="admin-actions">
              <div className="actions">
                <button className="button secondary" disabled={busy} onClick={() => setEditor(event)}>Edit</button>
                <button className="button secondary" disabled={busy} onClick={() => setSeatEvent(event.id)}>Add seats</button>
                <button className="button danger" disabled={busy} onClick={() => remove(event)}>Delete</button>
              </div>
              {seatEvent === event.id && (
                <form className="quantity" onSubmit={addSeats}>
                  <label>Seats<input name="seats" type="number" min="1" max="2147483647" step="1" required autoFocus /></label>
                  <button className="button primary" disabled={busy}>Confirm seats</button>
                  <button type="button" className="text-button" disabled={busy} onClick={() => setSeatEvent(null)}>Close</button>
                </form>
              )}
            </div>
          </article>
        ))}
      </div>
    </main>
  )
}
