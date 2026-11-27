import { Moon, Sun } from 'lucide-react'
import { useApp } from '../context/AppContext'

export default function ThemeToggle() {
  const { darkMode, setDarkMode } = useApp()
  return (
    <button
      type="button"
      onClick={() => setDarkMode(!darkMode)}
      title={darkMode ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
      className="relative flex h-9 w-9 items-center justify-center rounded-full border border-green-500/30 bg-white/10 backdrop-blur-sm transition hover:bg-green-500/20"
    >
      {darkMode
        ? <Sun className="h-4 w-4 text-yellow-300" />
        : <Moon className="h-4 w-4 text-green-800 dark:text-green-200" />
      }
    </button>
  )
}
