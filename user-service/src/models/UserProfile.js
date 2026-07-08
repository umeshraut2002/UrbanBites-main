const mongoose = require('mongoose')

const userProfileSchema = new mongoose.Schema(
  {
    userId: {
      type: String,
      required: true,
      unique: true,
    },
    name: {
      type: String,
      required: true,
    },
    email: {
      type: String,
      required: true,
      unique: true,
      lowercase: true,
      trim: true,
    },
    phone: {
      type: String,
      trim: true,
    },
    address: {
      street: String,
      city: String,
      state: String,
      postalCode: String,
      country: String,
    },
    preferences: {
      deliveryInstructions: String,
      favoriteCuisine: String,
    },
  },
  {
    timestamps: true,
  }
)

module.exports = mongoose.model('UserProfile', userProfileSchema)
