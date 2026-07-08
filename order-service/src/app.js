const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const orderRoutes = require('./routes/orderRoutes')

const app = express()

app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

connectDB()

app.use('/api/orders', orderRoutes)
app.use(errorHandler)

const PORT = process.env.PORT || 5006
app.listen(PORT, () => {
  console.log(`Order service running on port ${PORT}`)
})
