const currency = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })
const date = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' })

export const formatMoney = (amount) => currency.format(Number(amount))
export const formatDate = (value) => date.format(new Date(value))

export function EventDetails({ event }) {
  return (
    <div className="event-details">
      <p>{formatDate(event.starts_at)}</p>
      <p>{event.venue}</p>
    </div>
  )
}
