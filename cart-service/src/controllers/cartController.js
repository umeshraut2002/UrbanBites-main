const {
  getCart,
  addItemToCart,
  removeItemFromCart,
  clearCart,
} = require('../services/cartService')

const fetchCart = async (req, res, next) => {
  try {
    const cart = await getCart(req.params.userId)
    res.json(cart)
  } catch (error) {
    next(error)
  }
}

const addCartItem = async (req, res, next) => {
  try {
    const cart = await addItemToCart(req.params.userId, req.body)
    res.status(201).json(cart)
  } catch (error) {
    next(error)
  }
}

const removeCartItem = async (req, res, next) => {
  try {
    const cart = await removeItemFromCart(req.params.userId, req.params.menuItemId)
    res.json(cart)
  } catch (error) {
    next(error)
  }
}

const emptyCart = async (req, res, next) => {
  try {
    const cart = await clearCart(req.params.userId)
    res.json(cart)
  } catch (error) {
    next(error)
  }
}

module.exports = {
  fetchCart,
  addCartItem,
  removeCartItem,
  emptyCart,
}
