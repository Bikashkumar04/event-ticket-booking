function localDateTime(iso) {
  if (!iso) return ''
  const date = new Date(iso)
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 19)
}

export function AdminEventForm({ event, busy, onSave, onClose }) {
  function submit(formEvent) {
    formEvent.preventDefault()
    const fields = Object.fromEntries(new FormData(formEvent.currentTarget))
    fields.starts_at = new Date(fields.starts_at).toISOString()
    if (!event) fields.seats_available = Number(fields.seats_available)
    onSave(fields)
  }

  return (
    <section className="panel">
      <h2>{event ? 'Edit event' : 'Create an event'}</h2>
      <form onSubmit={submit}>
        <div className="range-grid">
          <label>Event code<input name="code" required maxLength={40} pattern={String.raw`[a-zA-Z0-9_\-]+`} defaultValue={event?.code} /></label>
          <label>Name<input name="name" required maxLength={160} defaultValue={event?.name} /></label>
          <label>Venue<input name="venue" required maxLength={160} defaultValue={event?.venue} /></label>
          <label>Category<input name="category" required maxLength={80} defaultValue={event?.category} /></label>
          <label>Start time<input name="starts_at" type="datetime-local" step="1" required defaultValue={localDateTime(event?.starts_at)} /></label>
          <label>Ticket price (USD)<input name="ticket_price" type="number" min="0" step="0.01" required defaultValue={event?.ticket_price} /></label>
          {!event && <label>Initial seats<input name="seats_available" type="number" min="0" max="2147483647" step="1" required /></label>}
        </div>
        <div className="actions">
          <button className="button primary" disabled={busy}>{event ? 'Save changes' : 'Create event'}</button>
          <button type="button" className="text-button" disabled={busy} onClick={onClose}>Close form</button>
        </div>
      </form>
    </section>
  )
}
