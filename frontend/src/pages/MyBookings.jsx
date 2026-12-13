import { useState, useEffect } from 'react'
import { getMyBookings, cancelBooking } from '../api'

export default function MyBookings() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [msg, setMsg] = useState({ text: '', type: '' })

  useEffect(() => {
    fetchBookings()
  }, [])

  const fetchBookings = async () => {
    try {
      const res = await getMyBookings()
      setBookings(res.data.results || res.data)
    } catch {
      setBookings([])
    }
    setLoading(false)
  }

  const handleCancel = async (id) => {
    if (!window.confirm('Cancel this booking? Seats will be released.')) return
    setMsg({ text: '', type: '' })
    try {
      await cancelBooking(id)
      setMsg({ text: 'Booking cancelled successfully', type: 'success' })
      fetchBookings()
    } catch (err) {
      setMsg({
        text: err.response?.data?.error || 'Cancel failed',
        type: 'error',
      })
    }
  }

  const formatDate = (dt) => new Date(dt).toLocaleDateString('en-IN', {
    day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit'
  })

  if (loading) return <div className="text-center py-12 text-gray-500">Loading...</div>

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-800 mb-6">My Bookings</h1>

      {msg.text && (
        <div className={`p-3 rounded mb-4 text-sm ${
          msg.type === 'success' ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-600'
        }`}>
          {msg.text}
        </div>
      )}

      {bookings.length === 0 ? (
        <div className="bg-white rounded-lg shadow-sm p-8 text-center text-gray-500">
          No bookings yet. <a href="/" className="text-indigo-600 underline">Browse events</a>
        </div>
      ) : (
        <div className="space-y-4">
          {bookings.map((b) => (
            <div key={b.id} className="bg-white rounded-lg shadow-sm p-6">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="text-lg font-semibold text-gray-800">{b.event_name}</h3>
                  <p className="text-sm text-gray-500">Code: {b.event_code}</p>
                  <p className="text-sm text-gray-500 mt-1">📅 {formatDate(b.event_date)}</p>
                </div>
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  b.status === 'confirmed'
                    ? 'bg-green-100 text-green-800'
                    : 'bg-red-100 text-red-800'
                }`}>
                  {b.status}
                </span>
              </div>
              <div className="mt-4 flex items-center justify-between">
                <div className="text-sm text-gray-600">
                  <span className="font-medium">{b.num_tickets}</span> ticket(s) ·{' '}
                  <span className="font-medium">₹{b.total_price}</span>
                </div>
                {b.status === 'confirmed' && new Date(b.event_date) > new Date() && (
                  <button
                    onClick={() => handleCancel(b.id)}
                    className="text-red-600 hover:text-red-800 text-sm font-medium transition"
                  >
                    Cancel Booking
                  </button>
                )}
              </div>
              <p className="text-xs text-gray-400 mt-2">Booked: {formatDate(b.booking_date)}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}