const {
  createReview,
  getReviewsByRestaurant,
  getUserReviews,
} = require('../services/reviewService')

const addReview = async (req, res, next) => {
  try {
    const review = await createReview(req.body)
    res.status(201).json(review)
  } catch (error) {
    next(error)
  }
}

const listRestaurantReviews = async (req, res, next) => {
  try {
    const reviews = await getReviewsByRestaurant(req.params.restaurantId)
    res.json(reviews)
  } catch (error) {
    next(error)
  }
}

const listUserReviews = async (req, res, next) => {
  try {
    const reviews = await getUserReviews(req.params.userId)
    res.json(reviews)
  } catch (error) {
    next(error)
  }
}

module.exports = {
  addReview,
  listRestaurantReviews,
  listUserReviews,
}
