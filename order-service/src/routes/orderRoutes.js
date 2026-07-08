const express = require('express')
const { body } = require('express-validator')
const {
  placeOrder,
  fetchOrder,
  fetchUserOrders,
  changeOrderStatus,
} = require('../controllers/orderController')

const router = express.Router()

router.post(
  '/',
  [
    body('userId').notEmpty().withMessage('userId is required'),
    body('restaurantId').notEmpty().withMessage('restaurantId is required'),
    body('items').isArray({ min: 1 }).withMessage('At least one order item is required'),
    body('total').isNumeric().withMessage('Total is required'),
  ],
  placeOrder
)

router.get('/:orderId', fetchOrder)
router.get('/user/:userId', fetchUserOrders)
router.patch('/:orderId/status', changeOrderStatus)

module.exports = router
