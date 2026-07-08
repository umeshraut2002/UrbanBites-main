const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const notificationRoutes = require('./routes/notificationRoutes')

const app = express()

app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

connectDB()

app.use('/api/notifications', notificationRoutes)
app.use(errorHandler)

const PORT = process.env.PORT || 5009
app.listen(PORT, () => {
  console.log(`Notification service running on port ${PORT}`)
})
