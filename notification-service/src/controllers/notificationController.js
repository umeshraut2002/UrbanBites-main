const {
  createNotification,
  getNotifications,
  markAsRead,
} = require('../services/notificationService')

const sendNotification = async (req, res, next) => {
  try {
    const notification = await createNotification(req.body)
    res.status(201).json(notification)
  } catch (error) {
    next(error)
  }
}

const fetchNotifications = async (req, res, next) => {
  try {
    const notifications = await getNotifications(req.params.userId)
    res.json(notifications)
  } catch (error) {
    next(error)
  }
}

const readNotification = async (req, res, next) => {
  try {
    const notification = await markAsRead(req.params.notificationId)
    res.json(notification)
  } catch (error) {
    next(error)
  }
}

module.exports = {
  sendNotification,
  fetchNotifications,
  readNotification,
}
