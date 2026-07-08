const mongoose = require('mongoose')

const RestaurantSchema = new mongoose.Schema({
  name: { type: String, required: true },
  description: { type: String, default: '' },
  location: { type: String, default: '' },
  rating: { type: Number, default: 4.5 },
  createdAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('Restaurant', RestaurantSchema)
