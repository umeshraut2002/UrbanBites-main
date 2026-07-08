const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const rateLimit = require('express-rate-limit')
const { createProxyMiddleware } = require('http-proxy-middleware')
const logger = require('./middlewares/logMiddleware')
const { verifyToken } = require('./middlewares/authMiddleware')

dotenv.config()
const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))
app.use(logger)
app.use(verifyToken)
app.use(
  rateLimit({
    windowMs: 60 * 1000,
    max: 120,
    standardHeaders: true,
    legacyHeaders: false,
  })
)

const proxyTable = {
  '/api/auth': 'http://localhost:5001',
  '/api/users': 'http://localhost:5002',
  '/api/restaurants': 'http://localhost:5003',
  '/api/menu': 'http://localhost:5004',
  '/api/cart': 'http://localhost:5005',
  '/api/orders': 'http://localhost:5006',
  '/api/payments': 'http://localhost:5007',
  '/api/delivery': 'http://localhost:5008',
  '/api/notifications': 'http://localhost:5009',
  '/api/reviews': 'http://localhost:5010',
}

Object.entries(proxyTable).forEach(([path, target]) => {
  app.use(
    path,
    createProxyMiddleware({
      target,
      changeOrigin: true,
      pathRewrite: (pathReq) => pathReq,
    })
  )
})

app.get('/', (req, res) => res.json({ success: true, message: 'API Gateway is running' }))

const PORT = process.env.PORT || 4000
app.listen(PORT, () => console.log(`API Gateway running on port ${PORT}`))
