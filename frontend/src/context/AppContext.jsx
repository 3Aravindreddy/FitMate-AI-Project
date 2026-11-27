// Shared auth/theme context
import { createContext, useContext, useEffect, useState } from 'react'

const AppContext = createContext(null)

export function AppProvider({ children }) {
  const [user, setUser] = useState(() => {
    try { return JSON.parse(localStorage.getItem('fitmate_user')) } catch { return null }
  })
  const [darkMode, setDarkMode] = useState(() => {
    return localStorage.getItem('fitmate_theme') === 'dark'
  })
  const [sessionNotice, setSessionNotice] = useState('')

  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode)
    localStorage.setItem('fitmate_theme', darkMode ? 'dark' : 'light')
  }, [darkMode])

  const login = (userData) => {
    setUser(userData)
    setSessionNotice('')
    localStorage.setItem('fitmate_user', JSON.stringify(userData))
  }
  const logout = (notice = '') => {
    setUser(null)
    setSessionNotice(notice)
    localStorage.removeItem('fitmate_user')
  }

  return (
    <AppContext.Provider value={{ user, login, logout, darkMode, setDarkMode, sessionNotice }}>
      {children}
    </AppContext.Provider>
  )
}

export const useApp = () => useContext(AppContext)
