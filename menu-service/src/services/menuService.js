const MenuItem = require('../models/MenuItem')

const createMenuItem = async (data) => {
  const menuItem = new MenuItem(data)
  return await menuItem.save()
}

const getMenuItemsByRestaurant = async (restaurantId) => {
  return await MenuItem.find({ restaurantId, available: true })
}

const updateMenuItem = async (id, data) => {
  return await MenuItem.findByIdAndUpdate(id, data, { new: true })
}

const deleteMenuItem = async (id) => {
  return await MenuItem.findByIdAndDelete(id)
}

module.exports = {
  createMenuItem,
  getMenuItemsByRestaurant,
  updateMenuItem,
  deleteMenuItem,
}
