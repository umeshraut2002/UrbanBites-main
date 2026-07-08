const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const reviewRoutes = require('./routes/reviewRoutes')

const app = express()

app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

connectDB()

app.use('/api/reviews', reviewRoutes)
app.use(errorHandler)

const PORT = process.env.PORT || 5010
app.listen(PORT, () => {
  console.log(`Review service running on port ${PORT}`)
})
