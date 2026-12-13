import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <nav className="bg-indigo-600 text-white shadow-lg">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <Link to="/" className="text-xl font-bold tracking-tight">
          🎫 EventBook
        </Link>
        <div className="flex items-center gap-4">
          <Link to="/" className="hover:text-indigo-200 transition">Events</Link>
          {user ? (
            <>
              <Link to="/my-bookings" className="hover:text-indigo-200 transition">
                My Bookings
              </Link>
              {user.is_staff && (
                <Link to="/admin/create-event" className="hover:text-indigo-200 transition">
                  + Create Event
                </Link>
              )}
              <span className="text-indigo-200 text-sm">Hi, {user.username}</span>
              <button
                onClick={handleLogout}
                className="bg-indigo-500 hover:bg-indigo-400 px-3 py-1 rounded text-sm transition"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="hover:text-indigo-200 transition">Login</Link>
              <Link
                to="/register"
                className="bg-white text-indigo-600 px-3 py-1 rounded font-medium hover:bg-indigo-50 transition"
              >
                Sign Up
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  )
}