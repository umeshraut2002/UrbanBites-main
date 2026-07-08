const express = require('express')
const { body } = require('express-validator')
const {
  fetchCart,
  addCartItem,
  removeCartItem,
  emptyCart,
} = require('../controllers/cartController')

const router = express.Router()

router.get('/:userId', fetchCart)

router.post(
  '/:userId',
  [
    body('menuItemId').notEmpty().withMessage('menuItemId is required'),
    body('quantity').isInt({ min: 1 }).withMessage('Quantity must be at least 1'),
  ],
  addCartItem
)

router.delete('/:userId/item/:menuItemId', removeCartItem)
router.delete('/:userId', emptyCart)

module.exports = router
