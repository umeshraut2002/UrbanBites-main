const Payment = require('../models/Payment')

const createPayment = async ({ orderId, userId, amount, currency, provider }) => {
  const payment = new Payment({
    orderId,
    userId,
    amount,
    currency,
    provider,
    status: 'completed',
    transactionId: `txn_${Date.now()}`,
  })
  return await payment.save()
}

const getPaymentByOrder = async (orderId) => {
  return await Payment.findOne({ orderId })
}

module.exports = {
  createPayment,
  getPaymentByOrder,
}
