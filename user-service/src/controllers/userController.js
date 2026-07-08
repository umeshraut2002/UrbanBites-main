const {
  createOrUpdateProfile,
  getProfile,
  deleteProfile,
} = require('../services/userService')

const saveProfile = async (req, res, next) => {
  try {
    const profile = await createOrUpdateProfile(req.body)
    res.status(201).json(profile)
  } catch (error) {
    next(error)
  }
}

const fetchProfile = async (req, res, next) => {
  try {
    const profile = await getProfile(req.params.userId)
    if (!profile) {
      return res.status(404).json({ message: 'Profile not found' })
    }
    res.json(profile)
  } catch (error) {
    next(error)
  }
}

const removeProfile = async (req, res, next) => {
  try {
    await deleteProfile(req.params.userId)
    res.status(204).end()
  } catch (error) {
    next(error)
  }
}

module.exports = {
  saveProfile,
  fetchProfile,
  removeProfile,
}
