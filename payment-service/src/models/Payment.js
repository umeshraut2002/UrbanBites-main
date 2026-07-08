const mongoose = require('mongoose')

const paymentSchema = new mongoose.Schema(
  {
    orderId: {
      type: String,
      required: true,
    },
    userId: {
      type: String,
      required: true,
    },
    amount: {
      type: Number,
      required: true,
    },
    currency: {
      type: String,
      default: 'USD',
    },
    status: {
      type: String,
      enum: ['pending', 'completed', 'failed'],
      default: 'pending',
    },
    provider: String,
    transactionId: String,
  },
  {
    timestamps: true,
  }
)

module.exports = mongoose.model('Payment', paymentSchema)
