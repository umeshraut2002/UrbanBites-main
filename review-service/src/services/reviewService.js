const Review = require('../models/Review')

const createReview = async (data) => {
  const review = new Review(data)
  return await review.save()
}

const getReviewsByRestaurant = async (restaurantId) => {
  return await Review.find({ restaurantId, approved: true }).sort({ createdAt: -1 })
}

const getUserReviews = async (userId) => {
  return await Review.find({ userId }).sort({ createdAt: -1 })
}

module.exports = {
  createReview,
  getReviewsByRestaurant,
  getUserReviews,
}
