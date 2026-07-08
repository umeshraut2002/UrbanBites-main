const { validationResult } = require('express-validator')
const { getRestaurants, getRestaurant, createRestaurant } = require('../services/restaurantService')

const listRestaurants = async (req, res, next) => {
  try {
    const restaurants = await getRestaurants()
    res.json({ success: true, data: restaurants })
  } catch (error) {
    next(error)
  }
}

const getRestaurantById = async (req, res, next) => {
  try {
    const restaurant = await getRestaurant(req.params.id)
    if (!restaurant) return res.status(404).json({ success: false, message: 'Not found' })
    res.json({ success: true, data: restaurant })
  } catch (error) {
    next(error)
  }
}

const addRestaurant = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) return res.status(400).json({ success: false, errors: errors.array() })
  try {
    const restaurant = await createRestaurant(req.body)
    res.status(201).json({ success: true, data: restaurant })
  } catch (error) {
    next(error)
  }
}

module.exports = { listRestaurants, getRestaurantById, addRestaurant }
