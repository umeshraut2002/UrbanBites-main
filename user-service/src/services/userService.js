const UserProfile = require('../models/UserProfile')

const createOrUpdateProfile = async (data) => {
  const profile = await UserProfile.findOneAndUpdate(
    { userId: data.userId },
    data,
    { new: true, upsert: true, setDefaultsOnInsert: true }
  )
  return profile
}

const getProfile = async (userId) => {
  return await UserProfile.findOne({ userId })
}

const deleteProfile = async (userId) => {
  return await UserProfile.findOneAndDelete({ userId })
}

module.exports = {
  createOrUpdateProfile,
  getProfile,
  deleteProfile,
}
