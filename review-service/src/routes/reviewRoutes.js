const express = require('express')
const { body } = require('express-validator')
const {
  addReview,
  listRestaurantReviews,
  listUserReviews,
} = require('../controllers/reviewController')

const router = express.Router()

router.post(
  '/',
  [
    body('restaurantId').notEmpty().withMessage('restaurantId is required'),
    body('userId').notEmpty().withMessage('userId is required'),
    body('rating').isInt({ min: 1, max: 5 }).withMessage('rating is required between 1 and 5'),
  ],
  addReview
)

router.get('/restaurant/:restaurantId', listRestaurantReviews)
router.get('/user/:userId', listUserReviews)

module.exports = router
