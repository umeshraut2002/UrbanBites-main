const jwt = require('jsonwebtoken')
const dotenv = require('dotenv')

dotenv.config()

const openRoutes = [
  '/api/auth',
  '/api/restaurants',
  '/api/menu',
  '/api/reviews',
]

const verifyToken = (req, res, next) => {
  const isOpen = openRoutes.some((path) => req.originalUrl.startsWith(path)) && req.method === 'GET'
  if (isOpen) return next()
  if (req.originalUrl.startsWith('/api/auth')) return next()

  const header = req.headers.authorization
  if (!header || !header.startsWith('Bearer ')) {
    return res.status(401).json({ success: false, message: 'Authentication required' })
  }
  const token = header.split(' ')[1]
  try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET)
    req.user = decoded
    next()
  } catch (err) {
    return res.status(401).json({ success: false, message: 'Invalid token' })
  }
}

module.exports = { verifyToken }
