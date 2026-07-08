const bcrypt = require('bcryptjs')
const jwt = require('jsonwebtoken')
const User = require('../models/User')

const generateToken = (user) => {
  return jwt.sign({ id: user._id, role: user.role, email: user.email }, process.env.JWT_SECRET, {
    expiresIn: '7d',
  })
}

const registerUser = async ({ name, email, password, role }) => {
  const existing = await User.findOne({ email })
  if (existing) {
    const error = new Error('User already exists')
    error.statusCode = 400
    throw error
  }
  const salt = await bcrypt.genSalt(10)
  const hashed = await bcrypt.hash(password, salt)
  const user = await User.create({ name, email, password: hashed, role })
  return { user, token: generateToken(user) }
}

const loginUser = async ({ email, password }) => {
  const user = await User.findOne({ email })
  if (!user) {
    const error = new Error('Invalid credentials')
    error.statusCode = 401
    throw error
  }
  const verified = await bcrypt.compare(password, user.password)
  if (!verified) {
    const error = new Error('Invalid credentials')
    error.statusCode = 401
    throw error
  }
  return { user, token: generateToken(user) }
}

module.exports = { registerUser, loginUser }
