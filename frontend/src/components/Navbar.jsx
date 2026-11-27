import { Activity, Bot, Dumbbell, History, SlidersHorizontal, User } from 'lucide-react'

const NAV_ITEMS = [
  { id: 'profile', label: 'Profile & Goal', icon: User },
  { id: 'context', label: 'Daily Context', icon: SlidersHorizontal },
  { id: 'workout', label: 'Workout Plan', icon: Dumbbell },
  { id: 'chat', label: 'AI Coach', icon: Bot },
  { id: 'history', label: 'History', icon: History },
]

export default function Navbar({ activeTab, onChangeTab, activeProfile, health }) {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-800 bg-slate-950/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-400 to-cyan-500 text-slate-950 shadow-lg shadow-emerald-500/20">
            <Activity className="h-5 w-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-lg font-bold tracking-tight text-white">FitMate AI</h1>
              <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2 py-0.5 text-[11px] font-medium text-emerald-300">
                {health?.ai_mode === 'hybrid_ai' ? 'Hybrid AI Active' : 'Smart Rules + Coach'}
              </span>
            </div>
            <p className="text-xs text-slate-400">
              {activeProfile
                ? `Active: ${activeProfile.display_name} • ${activeProfile.fitness_goal.replace('_', ' ')}`
                : 'Adaptive Student Fitness Companion'}
            </p>
          </div>
        </div>

        <nav className="flex flex-wrap items-center gap-1.5">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
            const active = activeTab === id
            return (
              <button
                key={id}
                type="button"
                onClick={() => onChangeTab(id)}
                className={`flex items-center gap-1.5 rounded-lg px-3 py-2 text-xs font-medium transition sm:text-sm ${
                  active
                    ? 'bg-emerald-500 text-slate-950 shadow-sm shadow-emerald-500/30'
                    : 'text-slate-300 hover:bg-slate-800/80 hover:text-white'
                }`}
              >
                <Icon className="h-4 w-4" />
                <span>{label}</span>
              </button>
            )
          })}
        </nav>
      </div>
    </header>
  )
}
