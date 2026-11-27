import { useEffect, useState } from 'react'
import { Activity, ArrowRight, Bot, Dumbbell, Flame, Sparkles, Trophy, Zap } from 'lucide-react'
import { useApp } from '../context/AppContext'
import GymHero3D from './GymHero3D'

const TIPS = [
  'Consistency beats intensity — even 15 minutes daily compounds over weeks.',
  'Hostel-friendly: 20 squats + 10 push-ups every hour adds up to a full workout.',
  'Hydrate before workouts — even mild dehydration cuts performance by 10%.',
  'Low energy days are perfect for mobility work — your joints will thank you.',
  'Post-workout: dal-rice + curd gives complete protein without breaking the budget.',
]

export default function Dashboard({ activeProfile, summary, onNavigate, aiMode }) {
  const { user } = useApp()
  const [tip, setTip] = useState(TIPS[0])

  useEffect(() => {
    const idx = Math.floor(Math.random() * TIPS.length)
    setTip(TIPS[idx])
  }, [])

  const name = user?.display_name?.split(' ')[0] || 'Athlete'
  const hour = new Date().getHours()
  const greeting = hour < 12 ? 'Good Morning' : hour < 17 ? 'Good Afternoon' : 'Good Evening'

  const stats = [
    { label: 'Workouts Done', value: summary?.completed_count ?? 0, icon: Trophy, color: 'text-emerald-500', bg: 'bg-emerald-500/10 border-emerald-500/20' },
    { label: 'Active Minutes', value: `${summary?.total_minutes ?? 0}`, icon: Flame, color: 'text-orange-500', bg: 'bg-orange-500/10 border-orange-500/20' },
    { label: 'Sessions Logged', value: summary?.total_workouts ?? 0, icon: Activity, color: 'text-blue-500', bg: 'bg-blue-500/10 border-blue-500/20' },
  ]

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Hero Section */}
      <div className="relative overflow-hidden rounded-3xl border shadow-xl"
        style={{ background: 'linear-gradient(135deg, #052e16 0%, #064e3b 50%, #065f46 100%)', borderColor: '#16a34a33' }}>
        <div className="absolute inset-0 opacity-10"
          style={{ backgroundImage: 'radial-gradient(circle at 10% 90%, #4ade80 0%, transparent 50%)' }} />

        <div className="relative flex flex-col lg:flex-row items-center gap-8 p-8">
          {/* Left text */}
          <div className="flex-1 space-y-4">
            <div className="inline-flex items-center gap-2 rounded-full border border-green-500/30 bg-white/10 px-3 py-1.5">
              <span className="h-2 w-2 rounded-full bg-green-400 animate-pulse" />
              <span className="text-xs font-semibold text-green-300">
                {aiMode === 'hybrid_ai' ? 'Gemini AI Active' : 'Smart Rules Engine'} — Ready
              </span>
            </div>

            <div>
              <h1 className="text-3xl font-black text-white leading-tight">
                {greeting}, {name}! 👋
              </h1>
              <p className="mt-2 text-green-200 text-sm leading-relaxed max-w-sm">
                Your adaptive fitness companion is ready. Tell it today's constraints and get a personalized workout in seconds.
              </p>
            </div>

            <div className="flex flex-wrap gap-3">
              <button onClick={() => onNavigate('context')}
                className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-green-500 to-emerald-500 px-5 py-2.5 text-sm font-bold text-white shadow-lg shadow-green-500/30 hover:brightness-110 transition">
                <Zap className="h-4 w-4" />
                Start Today's Workout
              </button>
              <button onClick={() => onNavigate('chat')}
                className="flex items-center gap-2 rounded-xl border border-green-500/40 bg-white/10 px-5 py-2.5 text-sm font-semibold text-green-200 hover:bg-white/20 transition">
                <Bot className="h-4 w-4" />
                Ask AI Coach
              </button>
            </div>

            {/* Goal pill */}
            {user?.fitness_goal && (
              <div className="flex items-center gap-2 text-sm text-green-300">
                <Dumbbell className="h-4 w-4" />
                <span>Current Goal: <strong className="text-green-200 capitalize">{user.fitness_goal.replace('_', ' ')}</strong></span>
              </div>
            )}
          </div>

          {/* 3D Hero right side */}
          <div className="hidden lg:block shrink-0">
            <GymHero3D size={340} />
          </div>
        </div>
      </div>

      {/* Stats Row */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {stats.map(({ label, value, icon: Icon, color, bg }) => (
          <div key={label} className={`rounded-2xl border p-5 ${bg} transition hover:scale-[1.02]`}
            style={{ background: 'var(--card-bg)' }}>
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>{label}</span>
              <Icon className={`h-5 w-5 ${color}`} />
            </div>
            <div className="mt-3 text-3xl font-black" style={{ color: 'var(--text-primary)' }}>{value}</div>
          </div>
        ))}
      </div>

      {/* Quick Actions + Daily Tip */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {/* Quick Actions */}
        <div className="rounded-2xl border p-5" style={{ background: 'var(--card-bg)', borderColor: 'var(--border)' }}>
          <h3 className="mb-4 font-bold" style={{ color: 'var(--text-primary)' }}>Quick Actions</h3>
          <div className="space-y-2.5">
            {[
              { label: "Today's Workout Context", icon: Activity, tab: 'context', desc: 'Enter time, energy & equipment' },
              { label: 'View My Workout', icon: Dumbbell, tab: 'workout', desc: 'See today\'s generated plan' },
              { label: 'Chat with AI Coach', icon: Bot, tab: 'chat', desc: 'Ask anything about fitness' },
              { label: 'Activity History', icon: Trophy, tab: 'history', desc: 'Review your logged sessions' },
            ].map(({ label, icon: Icon, tab, desc }) => (
              <button key={tab} onClick={() => onNavigate(tab)}
                className="group w-full flex items-center gap-4 rounded-xl border p-3.5 text-left transition hover:border-green-500/50 hover:bg-green-500/5"
                style={{ borderColor: 'var(--border)' }}>
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-green-500/10">
                  <Icon className="h-5 w-5 text-green-500" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>{label}</div>
                  <div className="text-xs mt-0.5" style={{ color: 'var(--text-secondary)' }}>{desc}</div>
                </div>
                <ArrowRight className="h-4 w-4 text-green-500 opacity-0 group-hover:opacity-100 transition" />
              </button>
            ))}
          </div>
        </div>

        {/* Daily Wellness Tip + Recent */}
        <div className="space-y-4">
          <div className="rounded-2xl border p-5" style={{ background: 'var(--card-bg)', borderColor: 'var(--border)' }}>
            <div className="flex items-center gap-2 mb-3">
              <Sparkles className="h-4 w-4 text-green-500" />
              <span className="text-sm font-bold" style={{ color: 'var(--text-primary)' }}>Daily AI Tip</span>
            </div>
            <div className="rounded-xl bg-green-500/10 border border-green-500/20 p-4">
              <p className="text-sm leading-relaxed text-green-700 dark:text-green-300 italic">"{tip}"</p>
            </div>
          </div>

          {/* Recent workout */}
          {summary?.recent_completions?.[0] && (
            <div className="rounded-2xl border p-5" style={{ background: 'var(--card-bg)', borderColor: 'var(--border)' }}>
              <div className="flex items-center justify-between mb-3">
                <span className="text-sm font-bold" style={{ color: 'var(--text-primary)' }}>Last Workout</span>
                <span className="rounded-full bg-emerald-500/15 px-2 py-0.5 text-xs font-semibold text-emerald-600 dark:text-emerald-400">
                  ✓ {summary.recent_completions[0].status}
                </span>
              </div>
              <div className="text-sm font-semibold" style={{ color: 'var(--text-primary)' }}>
                {summary.recent_completions[0].workout_title}
              </div>
              <div className="mt-1 text-xs" style={{ color: 'var(--text-secondary)' }}>
                {summary.recent_completions[0].duration_minutes} min •{' '}
                {new Date(summary.recent_completions[0].completed_at).toLocaleDateString()}
              </div>
            </div>
          )}

          {/* App info card */}
          <div className="rounded-2xl border p-5" style={{ background: 'linear-gradient(135deg, #052e16, #064e3b)', borderColor: '#16a34a33' }}>
            <div className="text-xs text-green-300 font-semibold mb-2">About FitMate AI</div>
            <p className="text-xs text-green-200 leading-relaxed">
              An adaptive AI fitness companion built for <strong>students & employees</strong>. Generates context-aware workouts based on your time, energy, location, and equipment — powered by Google Gemini AI with a smart offline fallback engine.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
