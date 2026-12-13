export function EventFilters({ onSearch, disabled }) {
  function submit(event) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    for (const field of ['date_from', 'date_to']) {
      if (data.get(field)) data.set(field, new Date(data.get(field)).toISOString())
    }
    onSearch(new URLSearchParams([...data].filter(([, value]) => value.trim())).toString())
  }

  return (
    <form className="filters" onSubmit={submit} onReset={() => onSearch('')}>
      <div className="filter-grid">
        <label>Event name<input name="name" placeholder="Search by name" /></label>
        <label>Venue<input name="venue" placeholder="Any venue" /></label>
        <label>Category<input name="category" placeholder="Any category" /></label>
        <button className="button primary" disabled={disabled}>Search</button>
      </div>
      <details>
        <summary>Dates and prices</summary>
        <div className="range-grid">
          <label>From<input type="datetime-local" name="date_from" /></label>
          <label>To<input type="datetime-local" name="date_to" /></label>
          <label>Min price (₹)<input type="number" min="0" step="0.01" name="min_price" /></label>
          <label>Max price (₹)<input type="number" min="0" step="0.01" name="max_price" /></label>
        </div>
      </details>
      <button className="text-button reset" type="reset">Clear filters</button>
    </form>
  )
}
