import React, { useEffect, useState } from 'react'
import { restaurantsAPI } from '../api/endpoints'
import { Link } from 'react-router-dom'

export default function Restaurants() {
  const [restaurants, setRestaurants] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')

  useEffect(() => {
    fetchRestaurants()
  }, [])

  const fetchRestaurants = async () => {
    try {
      const response = await restaurantsAPI.getAll()
      setRestaurants(response.data)
    } catch (error) {
      console.error('Error fetching restaurants:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!searchQuery.trim()) {
      fetchRestaurants()
      return
    }
    try {
      const response = await restaurantsAPI.search(searchQuery)
      setRestaurants(response.data)
    } catch (error) {
      console.error('Search error:', error)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-md p-4 flex justify-between items-center">
        <h1 className="text-2xl font-bold text-orange-500">UrbanBites</h1>
        <Link to="/cart" className="bg-orange-500 text-white px-4 py-2 rounded">Cart</Link>
      </nav>

      <div className="max-w-6xl mx-auto p-6">
        <form onSubmit={handleSearch} className="mb-6">
          <input
            type="text"
            placeholder="Search restaurants..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full px-4 py-2 border rounded-lg"
          />
          <button type="submit" className="mt-2 w-full bg-orange-500 text-white py-2 rounded">
            Search
          </button>
        </form>

        {loading ? (
          <p>Loading restaurants...</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {restaurants.map((restaurant) => (
              <Link key={restaurant._id} to={`/restaurant/${restaurant._id}`}>
                <div className="bg-white rounded-lg shadow hover:shadow-lg transition p-4">
                  <h3 className="text-xl font-semibold mb-2">{restaurant.name}</h3>
                  <p className="text-gray-600 text-sm mb-2">{restaurant.address}</p>
                  <p className="text-yellow-500">⭐ {restaurant.rating || 'N/A'}</p>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
