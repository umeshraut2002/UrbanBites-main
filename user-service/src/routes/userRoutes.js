const express = require('express')
const { body } = require('express-validator')
const {
  saveProfile,
  fetchProfile,
  removeProfile,
} = require('../controllers/userController')

const router = express.Router()

router.post(
  '/',
  [
    body('userId').notEmpty().withMessage('userId is required'),
    body('name').notEmpty().withMessage('Name is required'),
    body('email').isEmail().withMessage('Valid email is required'),
  ],
  saveProfile
)

router.get('/:userId', fetchProfile)
router.delete('/:userId', removeProfile)

module.exports = router
