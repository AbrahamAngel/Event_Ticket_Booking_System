import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { createEvent } from '../api'
import { useAuth } from '../context/AuthContext'

export default function CreateEvent() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    event_code: '',
    name: '',
    venue: '',
    category: 'concert',
    date_time: '',
    ticket_price: '',
    seats_available: '',
  })
  const [error, setError] = useState('')

  if (!user?.is_staff) {
    return (
      <div className="text-center py-12 text-red-500">
        Admin access required
      </div>
    )
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const payload = {
        ...form,
        ticket_price: parseFloat(form.ticket_price),
        seats_available: parseInt(form.seats_available),
        date_time: new Date(form.date_time).toISOString(),
      }
      await createEvent(payload)
      navigate('/')
    } catch (err) {
      const data = err.response?.data
      if (data) {
        const msg = typeof data === 'string' ? data : Object.values(data).flat().join('. ')
        setError(msg)
      } else {
        setError('Failed to create event')
      }
    }
  }

  const update = (field, value) => setForm({ ...form, [field]: value })

  return (
    <div className="max-w-xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Create Event</h1>
      <div className="bg-white rounded-lg shadow-md p-8">
        {error && (
          <div className="bg-red-50 text-red-600 p-3 rounded mb-4 text-sm">{error}</div>
        )}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Event Code</label>
              <input
                type="text"
                value={form.event_code}
                onChange={(e) => update('event_code', e.target.value)}
                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
              <select
                value={form.category}
                onChange={(e) => update('category', e.target.value)}
                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                <option value="concert">Concert</option>
                <option value="conference">Conference</option>
                <option value="sports">Sports</option>
                <option value="theatre">Theatre</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Event Name</label>
            <input
              type="text"
              value={form.name}
              onChange={(e) => update('name', e.target.value)}
              className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Venue</label>
            <input
              type="text"
              value={form.venue}
              onChange={(e) => update('venue', e.target.value)}
              className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              required
            />
          </div>
          <div className="grid grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Date & Time</label>
              <input
                type="datetime-local"
                value={form.date_time}
                onChange={(e) => update('date_time', e.target.value)}
                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Price (₹)</label>
              <input
                type="number"
                step="0.01"
                min="0"
                value={form.ticket_price}
                onChange={(e) => update('ticket_price', e.target.value)}
                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Seats</label>
              <input
                type="number"
                min="1"
                value={form.seats_available}
                onChange={(e) => update('seats_available', e.target.value)}
                className="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                required
              />
            </div>
          </div>
          <button
            type="submit"
            className="w-full bg-indigo-600 text-white py-2 rounded-md hover:bg-indigo-700 transition font-medium"
          >
            Create Event
          </button>
        </form>
      </div>
    </div>
  )
}