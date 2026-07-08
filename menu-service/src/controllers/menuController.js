const {
  createMenuItem,
  getMenuItemsByRestaurant,
  updateMenuItem,
  deleteMenuItem,
} = require('../services/menuService')

const addMenuItem = async (req, res, next) => {
  try {
    const menuItem = await createMenuItem(req.body)
    res.status(201).json(menuItem)
  } catch (error) {
    next(error)
  }
}

const listMenuItems = async (req, res, next) => {
  try {
    const items = await getMenuItemsByRestaurant(req.params.restaurantId)
    res.json(items)
  } catch (error) {
    next(error)
  }
}

const editMenuItem = async (req, res, next) => {
  try {
    const item = await updateMenuItem(req.params.id, req.body)
    res.json(item)
  } catch (error) {
    next(error)
  }
}

const removeMenuItem = async (req, res, next) => {
  try {
    await deleteMenuItem(req.params.id)
    res.status(204).end()
  } catch (error) {
    next(error)
  }
}

module.exports = {
  addMenuItem,
  listMenuItems,
  editMenuItem,
  removeMenuItem,
}
