import React, { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { menuAPI, cartAPI } from '../api/endpoints'

export default function RestaurantDetail() {
  const { id } = useParams()
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchMenuItems()
  }, [id])

  const fetchMenuItems = async () => {
    try {
      const response = await menuAPI.getByRestaurant(id)
      setItems(response.data)
    } catch (error) {
      console.error('Error fetching menu:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleAddToCart = async (item) => {
    const userId = localStorage.getItem('userId')
    try {
      await cartAPI.add(userId, {
        menuItemId: item._id,
        quantity: 1,
        restaurantId: id,
      })
      alert('Item added to cart!')
    } catch (error) {
      console.error('Error adding to cart:', error)
    }
  }

  if (loading) return <p>Loading menu...</p>

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Menu Items</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {items.map((item) => (
            <div key={item._id} className="bg-white p-4 rounded-lg shadow">
              <h3 className="text-xl font-semibold mb-2">{item.name}</h3>
              <p className="text-gray-600 mb-2">{item.description}</p>
              <p className="text-orange-500 font-bold mb-4">${item.price}</p>
              <button
                onClick={() => handleAddToCart(item)}
                className="w-full bg-orange-500 text-white py-2 rounded hover:bg-orange-600"
              >
                Add to Cart
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
