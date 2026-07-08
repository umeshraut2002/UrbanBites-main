const { createPayment, getPaymentByOrder } = require('../services/paymentService')

const processPayment = async (req, res, next) => {
  try {
    const payment = await createPayment(req.body)
    res.status(201).json(payment)
  } catch (error) {
    next(error)
  }
}

const fetchPayment = async (req, res, next) => {
  try {
    const payment = await getPaymentByOrder(req.params.orderId)
    if (!payment) {
      return res.status(404).json({ message: 'Payment record not found' })
    }
    res.json(payment)
  } catch (error) {
    next(error)
  }
}

module.exports = {
  processPayment,
  fetchPayment,
}
