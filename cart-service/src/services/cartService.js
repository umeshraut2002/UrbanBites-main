const CartItem = require('../models/CartItem')

const getCart = async (userId) => {
  let cart = await CartItem.findOne({ userId })
  if (!cart) {
    cart = new CartItem({ userId, items: [] })
    await cart.save()
  }
  return cart
}

const addItemToCart = async (userId, item) => {
  const cart = await getCart(userId)
  const existingItem = cart.items.find((cartItem) => cartItem.menuItemId === item.menuItemId)

  if (existingItem) {
    existingItem.quantity += item.quantity || 1
  } else {
    cart.items.push(item)
  }

  return await cart.save()
}

const removeItemFromCart = async (userId, menuItemId) => {
  const cart = await getCart(userId)
  cart.items = cart.items.filter((item) => item.menuItemId !== menuItemId)
  return await cart.save()
}

const clearCart = async (userId) => {
  const cart = await getCart(userId)
  cart.items = []
  return await cart.save()
}

module.exports = {
  getCart,
  addItemToCart,
  removeItemFromCart,
  clearCart,
}
