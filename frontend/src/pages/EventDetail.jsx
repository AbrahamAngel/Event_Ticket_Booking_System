import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getEvent, bookTickets } from '../api'
import { useAuth } from '../context/AuthContext'

export default function EventDetail() {
  const { id } = useParams()
  const { user } = useAuth()
  const navigate = useNavigate()
  const [event, setEvent] = useState(null)
  const [loading, setLoading] = useState(true)
  const [tickets, setTickets] = useState(1)
  const [booking, setBooking] = useState({ success: false, error: '' })

  useEffect(() => {
    const fetch = async () => {
      try {
        const res = await getEvent(id)
        setEvent(res.data)
      } catch {
        setEvent(null)
      }
      setLoading(false)
    }
    fetch()
  }, [id])

  const handleBook = async (e) => {
    e.preventDefault()
    setBooking({ success: false, error: '' })
    try {
      await bookTickets(id, { num_tickets: tickets })
      setBooking({ success: true, error: '' })
      // Refresh event data to update seat count
      const res = await getEvent(id)
      setEvent(res.data)
    } catch (err) {
      setBooking({
        success: false,
        error: err.response?.data?.error || err.response?.data?.detail || 'Booking failed',
      })
    }
  }

  const formatDate = (dt) => new Date(dt).toLocaleDateString('en-IN', {
    weekday: 'long', day: 'numeric', month: 'long', year: 'numeric',
    hour: '2-digit', minute: '2-digit'
  })

  if (loading) return <div className="text-center py-12 text-gray-500">Loading...</div>
  if (!event) return <div className="text-center py-12 text-red-500">Event not found</div>

  const isPast = new Date(event.date_time) < new Date()

  return (
    <div className="max-w-2xl mx-auto">
      <button
        onClick={() => navigate(-1)}
        className="text-indigo-600 hover:text-indigo-800 mb-4 inline-flex items-center gap-1 text-sm"
      >
        ← Back to events
      </button>

      <div className="bg-white rounded-lg shadow-md p-8">
        <div className="flex items-start justify-between mb-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-800">{event.name}</h1>
            <p className="text-sm text-gray-400 mt-1">Code: {event.event_code}</p>
          </div>
          <span className="text-2xl font-bold text-indigo-600">₹{event.ticket_price}</span>
        </div>

        <div className="space-y-3 mb-6">
          <p className="text-gray-600">📍 <span className="font-medium">{event.venue}</span></p>
          <p className="text-gray-600">📅 <span className="font-medium">{formatDate(event.date_time)}</span></p>
          <p className="text-gray-600">🏷️ <span className="font-medium capitalize">{event.category}</span></p>
          <p className="text-gray-600">
            💺 <span className="font-medium">{event.seats_available}</span> seats available
          </p>
        </div>

        {isPast ? (
          <div className="bg-gray-100 text-gray-600 p-4 rounded-lg text-center">
            This event has already passed
          </div>
        ) : !user ? (
          <div className="bg-indigo-50 text-indigo-700 p-4 rounded-lg text-center">
            <a href="/login" className="font-medium underline">Login</a> to book tickets
          </div>
        ) : event.seats_available === 0 ? (
          <div className="bg-red-50 text-red-600 p-4 rounded-lg text-center font-medium">
            Sold Out
          </div>
        ) : (
          <div>
            {booking.success && (
              <div className="bg-green-50 text-green-700 p-3 rounded mb-4 text-sm">
                Booking confirmed! <a href="/my-bookings" className="underline font-medium">View bookings</a>
              </div>
            )}
            {booking.error && (
              <div className="bg-red-50 text-red-600 p-3 rounded mb-4 text-sm">{booking.error}</div>
            )}
            <form onSubmit={handleBook} className="flex items-end gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Tickets</label>
                <input
                  type="number"
                  min={1}
                  max={event.seats_available}
                  value={tickets}
                  onChange={(e) => setTickets(parseInt(e.target.value) || 1)}
                  className="w-24 border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
              <div className="text-lg font-semibold text-gray-700">
                Total: ₹{(tickets * parseFloat(event.ticket_price)).toFixed(2)}
              </div>
              <button
                type="submit"
                className="bg-indigo-600 text-white px-6 py-2 rounded-md hover:bg-indigo-700 transition font-medium"
              >
                Book Now
              </button>
            </form>
          </div>
        )}
      </div>
    </div>
  )
}