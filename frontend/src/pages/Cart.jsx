import React, { useEffect, useState } from 'react'
import { cartAPI, ordersAPI } from '../api/endpoints'
import { useNavigate } from 'react-router-dom'

export default function Cart() {
  const [cart, setCart] = useState(null)
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()
  const userId = localStorage.getItem('userId')

  useEffect(() => {
    fetchCart()
  }, [])

  const fetchCart = async () => {
    try {
      const response = await cartAPI.get(userId)
      setCart(response.data)
    } catch (error) {
      console.error('Error fetching cart:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleRemoveItem = async (menuItemId) => {
    try {
      await cartAPI.remove(userId, menuItemId)
      fetchCart()
    } catch (error) {
      console.error('Error removing item:', error)
    }
  }

  const handleCheckout = async () => {
    if (!cart || cart.items.length === 0) {
      alert('Cart is empty!')
      return
    }

    const total = cart.items.reduce((sum, item) => sum + item.quantity * item.price, 0)

    try {
      const order = await ordersAPI.create({
        userId,
        restaurantId: cart.items[0].restaurantId,
        items: cart.items,
        total,
        status: 'pending',
        paymentStatus: 'pending',
      })
      alert('Order placed successfully!')
      navigate(`/order/${order.data._id}`)
    } catch (error) {
      console.error('Error placing order:', error)
    }
  }

  if (loading) return <p>Loading cart...</p>

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">Shopping Cart</h1>
        {!cart || cart.items.length === 0 ? (
          <p className="text-gray-600">Your cart is empty</p>
        ) : (
          <>
            <div className="bg-white rounded-lg shadow p-6 mb-6">
              {cart.items.map((item) => (
                <div key={item.menuItemId} className="flex justify-between items-center py-4 border-b">
                  <div>
                    <p className="font-semibold">{item.name || 'Item'}</p>
                    <p className="text-gray-600">Qty: {item.quantity}</p>
                  </div>
                  <div className="flex items-center gap-4">
                    <p className="font-bold">${item.price * item.quantity}</p>
                    <button
                      onClick={() => handleRemoveItem(item.menuItemId)}
                      className="text-red-500 hover:text-red-700"
                    >
                      Remove
                    </button>
                  </div>
                </div>
              ))}
            </div>
            <button
              onClick={handleCheckout}
              className="w-full bg-orange-500 text-white py-3 rounded-lg font-semibold hover:bg-orange-600"
            >
              Proceed to Checkout
            </button>
          </>
        )}
      </div>
    </div>
  )
}
