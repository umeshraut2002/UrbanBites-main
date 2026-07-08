import React, { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { ordersAPI, deliveryAPI, paymentsAPI } from '../api/endpoints'

export default function OrderDetail() {
  const { id } = useParams()
  const [order, setOrder] = useState(null)
  const [delivery, setDelivery] = useState(null)
  const [payment, setPayment] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchOrderDetails()
  }, [id])

  const fetchOrderDetails = async () => {
    try {
      const [orderRes, deliveryRes, paymentRes] = await Promise.all([
        ordersAPI.get(id),
        deliveryAPI.track(id),
        paymentsAPI.getByOrder(id),
      ])
      setOrder(orderRes.data)
      setDelivery(deliveryRes.data)
      setPayment(paymentRes.data)
    } catch (error) {
      console.error('Error fetching order details:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <p>Loading order details...</p>

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-2xl mx-auto bg-white rounded-lg shadow p-6">
        <h1 className="text-3xl font-bold mb-6">Order Details</h1>

        {order && (
          <>
            <div className="mb-6">
              <h2 className="text-xl font-semibold mb-2">Order Status: {order.status}</h2>
              <p>Order ID: {order._id}</p>
              <p>Total: ${order.total}</p>
            </div>

            <div className="mb-6">
              <h3 className="text-lg font-semibold mb-2">Items</h3>
              {order.items.map((item, idx) => (
                <p key={idx}>{item.name} x {item.quantity} - ${item.price * item.quantity}</p>
              ))}
            </div>
          </>
        )}

        {payment && (
          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-2">Payment</h3>
            <p>Status: {payment.status}</p>
            <p>Transaction ID: {payment.transactionId}</p>
          </div>
        )}

        {delivery && (
          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-2">Delivery</h3>
            <p>Status: {delivery.status}</p>
            <p>Driver: {delivery.driver?.name}</p>
            <p>ETA: {delivery.etaMinutes} minutes</p>
          </div>
        )}
      </div>
    </div>
  )
}
