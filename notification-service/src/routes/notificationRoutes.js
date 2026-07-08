const express = require('express')
const { body } = require('express-validator')
const {
  sendNotification,
  fetchNotifications,
  readNotification,
} = require('../controllers/notificationController')

const router = express.Router()

router.post(
  '/',
  [
    body('userId').notEmpty().withMessage('userId is required'),
    body('message').notEmpty().withMessage('message is required'),
  ],
  sendNotification
)

router.get('/user/:userId', fetchNotifications)
router.patch('/:notificationId/read', readNotification)

module.exports = router
