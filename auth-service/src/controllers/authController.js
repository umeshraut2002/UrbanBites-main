const { validationResult } = require('express-validator')
const { registerUser, loginUser } = require('../services/authService')

const register = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() })
  }
  try {
    const { name, email, password, role } = req.body
    const { user, token } = await registerUser({ name, email, password, role })
    res.status(201).json({ success: true, data: { user, token } })
  } catch (error) {
    next(error)
  }
}

const login = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() })
  }
  try {
    const { email, password } = req.body
    const { user, token } = await loginUser({ email, password })
    res.json({ success: true, data: { user, token } })
  } catch (error) {
    next(error)
  }
}

const profile = async (req, res, next) => {
  try {
    res.json({ success: true, data: req.user })
  } catch (error) {
    next(error)
  }
}

module.exports = { register, login, profile }
