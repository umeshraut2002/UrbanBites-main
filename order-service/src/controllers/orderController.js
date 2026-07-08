const {
  createOrder,
  getOrderById,
  getOrdersByUser,
  updateOrderStatus,
} = require('../services/orderService')

const placeOrder = async (req, res, next) => {
  try {
    const order = await createOrder(req.body)
    res.status(201).json(order)
  } catch (error) {
    next(error)
  }
}

const fetchOrder = async (req, res, next) => {
  try {
    const order = await getOrderById(req.params.orderId)
    if (!order) {
      return res.status(404).json({ message: 'Order not found' })
    }
    res.json(order)
  } catch (error) {
    next(error)
  }
}

const fetchUserOrders = async (req, res, next) => {
  try {
    const orders = await getOrdersByUser(req.params.userId)
    res.json(orders)
  } catch (error) {
    next(error)
  }
}

const changeOrderStatus = async (req, res, next) => {
  try {
    const order = await updateOrderStatus(req.params.orderId, req.body.status)
    res.json(order)
  } catch (error) {
    next(error)
  }
}

module.exports = {
  placeOrder,
  fetchOrder,
  fetchUserOrders,
  changeOrderStatus,
}
