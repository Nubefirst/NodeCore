import axios from 'axios'

const apiUrl = import.meta.env.VITE_API_URL

if (!apiUrl) {
    throw new Error('VITE_API_URL environment variable is not configured')
}

const api = axios.create({
    baseURL: apiUrl,
})

export default api
