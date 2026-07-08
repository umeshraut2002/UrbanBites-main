const Notification = require('../models/Notification')

const createNotification = async (data) => {
  const notification = new Notification(data)
  return await notification.save()
}

const getNotifications = async (userId) => {
  return await Notification.find({ userId }).sort({ createdAt: -1 })
}

const markAsRead = async (notificationId) => {
  return await Notification.findByIdAndUpdate(notificationId, { read: true }, { new: true })
}

module.exports = {
  createNotification,
  getNotifications,
  markAsRead,
}
