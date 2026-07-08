const Order = require('../models/Order')

const createOrder = async (orderData) => {
  const order = new Order(orderData)
  return await order.save()
}

const getOrderById = async (orderId) => {
  return await Order.findById(orderId)
}

const getOrdersByUser = async (userId) => {
  return await Order.find({ userId })
}

const updateOrderStatus = async (orderId, status) => {
  return await Order.findByIdAndUpdate(orderId, { status }, { new: true })
}

module.exports = {
  createOrder,
  getOrderById,
  getOrdersByUser,
  updateOrderStatus,
}
