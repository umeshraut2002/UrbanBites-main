const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const paymentRoutes = require('./routes/paymentRoutes')

const app = express()

app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

connectDB()

app.use('/api/payments', paymentRoutes)
app.use(errorHandler)

const PORT = process.env.PORT || 5007
app.listen(PORT, () => {
  console.log(`Payment service running on port ${PORT}`)
})
