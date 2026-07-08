const express = require('express')
const { body } = require('express-validator')
const {
  addMenuItem,
  listMenuItems,
  editMenuItem,
  removeMenuItem,
} = require('../controllers/menuController')

const router = express.Router()

router.post(
  '/',
  [
    body('restaurantId').notEmpty().withMessage('restaurantId is required'),
    body('name').notEmpty().withMessage('Name is required'),
    body('price').isNumeric().withMessage('Price must be a number'),
  ],
  addMenuItem
)

router.get('/restaurant/:restaurantId', listMenuItems)
router.put('/:id', editMenuItem)
router.delete('/:id', removeMenuItem)

module.exports = router
