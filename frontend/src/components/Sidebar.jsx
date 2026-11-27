import { Activity, Bot, CalendarCheck2, Dumbbell, Home, LogOut, Settings, SlidersHorizontal, Trophy } from 'lucide-react'
import { useApp } from '../context/AppContext'
import ThemeToggle from './ThemeToggle'

const NAV = [
  { id: 'dashboard', label: 'Dashboard', icon: Home },
  { id: 'context', label: 'Daily Check-In', icon: SlidersHorizontal },
  { id: 'workout', label: 'Workout Plan', icon: Dumbbell },
  { id: 'chat', label: 'AI Coach Chat', icon: Bot },
  { id: 'history', label: 'Activity History', icon: CalendarCheck2 },
  { id: 'progress', label: 'My Progress', icon: Trophy },
]

export default function Sidebar({ activeTab, onChangeTab }) {
  const { user, logout } = useApp()

  return (
    <aside className="fixed left-0 top-0 z-40 flex h-full w-64 flex-col sidebar-gradient shadow-2xl shadow-black/40">
      {/* Logo */}
      <div className="flex items-center gap-3 border-b border-green-500/20 px-5 py-5">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-green-400 to-emerald-600 shadow-lg shadow-green-500/40">
          <Activity className="h-5 w-5 text-white" />
        </div>
        <div>
          <div className="font-black text-white text-lg leading-none">FitMate AI</div>
          <div className="text-[11px] text-green-400 font-medium tracking-wider">Adaptive Fitness</div>
        </div>
      </div>

      {/* User card */}
      {user && (
        <div className="mx-3 mt-4 rounded-2xl border border-green-500/20 bg-white/5 p-3.5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-green-400 to-emerald-600 text-sm font-black text-white">
              {user.display_name?.[0]?.toUpperCase() || '?'}
            </div>
            <div className="min-w-0">
              <div className="truncate text-sm font-bold text-white">{user.display_name}</div>
              <div className="truncate text-xs text-green-400">{user.email}</div>
              <div className="mt-0.5 inline-block rounded-full bg-green-500/20 px-2 py-0.5 text-[10px] font-semibold capitalize text-green-300">
                {user.fitness_goal?.replace('_', ' ')}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {NAV.map(({ id, label, icon: Icon }) => {
          const isActive = activeTab === id
          return (
            <button key={id} type="button" onClick={() => onChangeTab(id)}
              className={`group w-full flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium transition-all duration-200 ${
                isActive
                  ? 'bg-gradient-to-r from-green-500/30 to-emerald-500/10 border border-green-500/40 text-green-300 shadow-lg shadow-green-500/10'
                  : 'text-green-200/70 hover:bg-white/5 hover:text-green-100'
              }`}>
              <Icon className={`h-5 w-5 shrink-0 transition ${isActive ? 'text-green-400' : 'text-green-500/50 group-hover:text-green-400'}`} />
              <span>{label}</span>
              {isActive && <div className="ml-auto h-1.5 w-1.5 rounded-full bg-green-400" />}
            </button>
          )
        })}
      </nav>

      {/* Bottom controls */}
      <div className="border-t border-green-500/20 px-3 py-4 space-y-1">
        <div className="flex items-center justify-between px-4 py-2">
          <span className="text-xs text-green-400 font-medium">Dark / Light Mode</span>
          <ThemeToggle />
        </div>
        <button type="button" onClick={() => onChangeTab('settings')}
          className="w-full flex items-center gap-3 rounded-xl px-4 py-2.5 text-sm text-green-200/70 hover:bg-white/5 hover:text-green-100 transition">
          <Settings className="h-4 w-4 text-green-500/50" />
          <span>Settings</span>
        </button>
        <button type="button" onClick={logout}
          className="w-full flex items-center gap-3 rounded-xl px-4 py-2.5 text-sm text-red-400/70 hover:bg-red-500/10 hover:text-red-300 transition">
          <LogOut className="h-4 w-4" />
          <span>Log Out</span>
        </button>
      </div>
    </aside>
  )
}
