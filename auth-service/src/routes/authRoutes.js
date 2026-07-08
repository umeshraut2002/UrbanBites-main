const express = require('express')
const { body } = require('express-validator')
const { register, login, profile } = require('../controllers/authController')
const { protect } = require('../middlewares/authMiddleware')
const router = express.Router()

router.post(
  '/register',
  [
    body('name').notEmpty().withMessage('Name is required'),
    body('email').isEmail().withMessage('Valid email is required'),
    body('password').isLength({ min: 6 }).withMessage('Password must be 6+ chars'),
  ],
  register
)
router.post(
  '/login',
  [body('email').isEmail(), body('password').exists()],
  login
)
router.get('/me', protect, profile)

module.exports = router
