const mongoose = require('mongoose')

const deliverySchema = new mongoose.Schema(
  {
    orderId: {
      type: String,
      required: true,
    },
    status: {
      type: String,
      enum: ['assigned', 'picked-up', 'en-route', 'delivered', 'cancelled'],
      default: 'assigned',
    },
    driver: {
      name: String,
      vehicle: String,
      contact: String,
    },
    location: {
      lat: Number,
      lng: Number,
    },
    etaMinutes: Number,
  },
  {
    timestamps: true,
  }
)

module.exports = mongoose.model('Delivery', deliverySchema)
