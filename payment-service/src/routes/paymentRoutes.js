const express = require('express')
const { body } = require('express-validator')
const { processPayment, fetchPayment } = require('../controllers/paymentController')

const router = express.Router()

router.post(
  '/',
  [
    body('orderId').notEmpty().withMessage('orderId is required'),
    body('userId').notEmpty().withMessage('userId is required'),
    body('amount').isNumeric().withMessage('amount is required'),
  ],
  processPayment
)

router.get('/order/:orderId', fetchPayment)

module.exports = router
