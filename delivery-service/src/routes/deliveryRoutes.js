const express = require('express')
const { body } = require('express-validator')
const {
  scheduleDelivery,
  fetchDelivery,
  updateDelivery,
} = require('../controllers/deliveryController')

const router = express.Router()

router.post(
  '/',
  [
    body('orderId').notEmpty().withMessage('orderId is required'),
    body('driver.name').notEmpty().withMessage('Driver name is required'),
  ],
  scheduleDelivery
)

router.get('/order/:orderId', fetchDelivery)
router.patch('/order/:orderId', updateDelivery)

module.exports = router
