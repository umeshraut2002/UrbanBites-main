const Restaurant = require('../models/Restaurant')

const getRestaurants = async () => await Restaurant.find()
const getRestaurant = async (id) => await Restaurant.findById(id)
const createRestaurant = async (data) => await Restaurant.create(data)

module.exports = { getRestaurants, getRestaurant, createRestaurant }
