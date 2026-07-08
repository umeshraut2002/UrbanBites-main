const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const deliveryRoutes = require('./routes/deliveryRoutes')

const app = express()

app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

connectDB()

app.use('/api/delivery', deliveryRoutes)
app.use(errorHandler)

const PORT = process.env.PORT || 5008
app.listen(PORT, () => {
  console.log(`Delivery service running on port ${PORT}`)
})
