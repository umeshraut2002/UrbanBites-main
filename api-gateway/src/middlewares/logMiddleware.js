const logger = (req, res, next) => {
  console.log(`[API-GATEWAY] ${req.method} ${req.originalUrl}`)
  next()
}

module.exports = logger
