import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { getEvents, searchEvents } from '../api'

export default function EventList() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState({ name: '', category: '', venue: '' })

  const fetchEvents = async () => {
    setLoading(true)
    try {
      const res = await getEvents()
      setEvents(res.data.results || res.data)
    } catch {
      setEvents([])
    }
    setLoading(false)
  }

  const handleSearch = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const params = {}
      if (search.name) params.name = search.name
      if (search.category) params.category = search.category
      if (search.venue) params.venue = search.venue
      const res = await searchEvents(params)
      setEvents(res.data.results || res.data)
    } catch {
      setEvents([])
    }
    setLoading(false)
  }

  useEffect(() => { fetchEvents() }, [])

  const formatDate = (dt) => new Date(dt).toLocaleDateString('en-IN', {
    day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit'
  })

  const categoryColors = {
    concert: 'bg-pink-100 text-pink-800',
    conference: 'bg-blue-100 text-blue-800',
    sports: 'bg-green-100 text-green-800',
    theatre: 'bg-purple-100 text-purple-800',
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Upcoming Events</h1>

      {/* Search bar */}
      <form onSubmit={handleSearch} className="bg-white rounded-lg shadow-sm p-4 mb-6 flex flex-wrap gap-3 items-end">
        <div className="flex-1 min-w-[150px]">
          <label className="block text-xs font-medium text-gray-500 mb-1">Name</label>
          <input
            type="text"
            placeholder="Search events..."
            value={search.name}
            onChange={(e) => setSearch({ ...search, name: e.target.value })}
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
        <div className="min-w-[140px]">
          <label className="block text-xs font-medium text-gray-500 mb-1">Category</label>
          <select
            value={search.category}
            onChange={(e) => setSearch({ ...search, category: e.target.value })}
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          >
            <option value="">All</option>
            <option value="concert">Concert</option>
            <option value="conference">Conference</option>
            <option value="sports">Sports</option>
            <option value="theatre">Theatre</option>
          </select>
        </div>
        <div className="flex-1 min-w-[150px]">
          <label className="block text-xs font-medium text-gray-500 mb-1">Venue</label>
          <input
            type="text"
            placeholder="Venue..."
            value={search.venue}
            onChange={(e) => setSearch({ ...search, venue: e.target.value })}
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
        <button
          type="submit"
          className="bg-indigo-600 text-white px-4 py-2 rounded text-sm hover:bg-indigo-700 transition"
        >
          Search
        </button>
        <button
          type="button"
          onClick={() => { setSearch({ name: '', category: '', venue: '' }); fetchEvents() }}
          className="text-gray-500 hover:text-gray-700 px-3 py-2 text-sm transition"
        >
          Clear
        </button>
      </form>

      {loading ? (
        <div className="text-center py-12 text-gray-500">Loading events...</div>
      ) : events.length === 0 ? (
        <div className="text-center py-12 text-gray-500">No events found</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {events.map((event) => (
            <Link
              key={event.id}
              to={`/events/${event.id}`}
              className="bg-white rounded-lg shadow-sm hover:shadow-md transition p-6 block"
            >
              <div className="flex items-start justify-between mb-3">
                <span className={`text-xs font-medium px-2 py-1 rounded-full ${categoryColors[event.category] || 'bg-gray-100 text-gray-800'}`}>
                  {event.category}
                </span>
                <span className="text-lg font-bold text-indigo-600">₹{event.ticket_price}</span>
              </div>
              <h3 className="text-lg font-semibold text-gray-800 mb-1">{event.name}</h3>
              <p className="text-sm text-gray-500 mb-1">📍 {event.venue}</p>
              <p className="text-sm text-gray-500 mb-3">📅 {formatDate(event.date_time)}</p>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600">
                  {event.seats_available} seats left
                </span>
                <span className="text-xs text-gray-400">{event.event_code}</span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}