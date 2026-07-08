const express = require('express')
const { body } = require('express-validator')
const { listRestaurants, getRestaurantById, addRestaurant } = require('../controllers/restaurantController')
const router = express.Router()

router.get('/', listRestaurants)
router.get('/:id', getRestaurantById)
router.post(
  '/',
  [body('name').notEmpty().withMessage('Name required')],
  addRestaurant
)

module.exports = router
