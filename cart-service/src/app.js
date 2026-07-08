const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const cartRoutes = require('./routes/cartRoutes')

const app = express()

app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

connectDB()

app.use('/api/cart', cartRoutes)
app.use(errorHandler)

const PORT = process.env.PORT || 5005
app.listen(PORT, () => {
  console.log(`Cart service running on port ${PORT}`)
})
