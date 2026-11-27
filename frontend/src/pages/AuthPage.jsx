import { useState } from 'react'
import { Eye, EyeOff, Loader2, Mail, User, Lock, Dumbbell } from 'lucide-react'
import { api } from '../api/client'
import { useApp } from '../context/AppContext'
import ThemeToggle from '../components/ThemeToggle'
import GymHero3D from '../components/GymHero3D'

const GOALS = [
  { value: 'general_fitness', label: '🏃 General Fitness' },
  { value: 'fat_loss', label: '🔥 Fat Loss' },
  { value: 'strength', label: '💪 Strength' },
  { value: 'stamina', label: '⚡ Stamina' },
  { value: 'mobility', label: '🧘 Mobility' },
]

export default function AuthPage() {
  const { login, sessionNotice } = useApp()
  const [mode, setMode] = useState('login') // 'login' | 'signup'
  const [form, setForm] = useState({
    email: '', password: '', display_name: '', fitness_goal: 'general_fitness',
    experience_level: 'beginner', dietary_preference: 'vegetarian', user_type: 'student',
  })
  const [showPass, setShowPass] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      let result
      if (mode === 'login') {
        result = await api.login({ email: form.email, password: form.password })
      } else {
        if (!form.display_name.trim()) throw new Error('Name is required.')
        if (form.password.length < 6) throw new Error('Password must be at least 6 characters.')
        result = await api.signup(form)
      }
      login({ ...result.profile, email: result.email })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen overflow-hidden"
      style={{ background: 'var(--bg-primary)' }}>

      {/* Left Panel – branding + 3D animation */}
      <div className="hidden lg:flex lg:w-1/2 flex-col items-center justify-center relative overflow-hidden sidebar-gradient p-12">
        {/* Pattern overlay */}
        <div className="absolute inset-0 opacity-10"
          style={{ backgroundImage: 'radial-gradient(circle at 20% 80%, #4ade80 0%, transparent 50%), radial-gradient(circle at 80% 20%, #22c55e 0%, transparent 50%)' }} />

        <div className="relative z-10 text-center">
          <div className="mb-6 flex items-center justify-center gap-3">
            <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-green-400 to-emerald-600 shadow-xl shadow-green-500/40">
              <Dumbbell className="h-7 w-7 text-white" />
            </div>
            <div className="text-left">
              <h1 className="text-3xl font-black text-white">FitMate AI</h1>
              <p className="text-xs text-green-300 font-medium tracking-wider uppercase">Adaptive Fitness Companion</p>
            </div>
          </div>

          <GymHero3D size={380} />

          <div className="mt-6 space-y-2">
            <p className="text-xl font-bold text-white">Your Personal AI Fitness Coach</p>
            <p className="text-sm text-green-200 max-w-xs mx-auto leading-relaxed">
              Context-aware workouts for students & employees — adapts to your time, energy, and environment every day.
            </p>
          </div>

          {/* Stats strip */}
          <div className="mt-8 flex gap-6">
            {[['40+', 'Exercises'], ['100%', 'Personalized'], ['0 Cost', 'AI-Powered']].map(([v, l]) => (
              <div key={l} className="text-center">
                <div className="text-2xl font-black text-green-400">{v}</div>
                <div className="text-xs text-green-300">{l}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Right Panel – Auth form */}
      <div className="flex flex-1 flex-col" style={{ background: 'var(--bg-secondary)' }}>
        {/* Top bar */}
        <div className="flex items-center justify-between px-6 py-4 border-b" style={{ borderColor: 'var(--border)' }}>
          <div className="flex items-center gap-2 lg:hidden">
            <Dumbbell className="h-6 w-6 text-green-600" />
            <span className="font-black text-green-800 dark:text-green-200 text-lg">FitMate AI</span>
          </div>
          <div className="ml-auto flex items-center gap-3">
            <ThemeToggle />
            <button type="button" onClick={() => { setMode('login'); setError('') }}
              className={`rounded-lg px-4 py-2 text-sm font-semibold transition ${mode === 'login' ? 'bg-green-600 text-white shadow-lg shadow-green-600/30' : 'border border-green-200 dark:border-green-800 text-green-700 dark:text-green-300 hover:bg-green-50 dark:hover:bg-green-900/20'}`}>
              Log In
            </button>
            <button type="button" onClick={() => { setMode('signup'); setError('') }}
              className={`rounded-lg px-4 py-2 text-sm font-semibold transition ${mode === 'signup' ? 'bg-green-600 text-white shadow-lg shadow-green-600/30' : 'border border-green-200 dark:border-green-800 text-green-700 dark:text-green-300 hover:bg-green-50 dark:hover:bg-green-900/20'}`}>
              Sign Up
            </button>
          </div>
        </div>

        {/* Form */}
        <div className="flex flex-1 items-center justify-center p-8">
          <div className="w-full max-w-md animate-slide-up">
            <div className="mb-8 text-center">
              <h2 className="text-3xl font-black" style={{ color: 'var(--text-primary)' }}>
                {mode === 'login' ? 'Welcome Back! 👋' : 'Join FitMate AI 🚀'}
              </h2>
              <p className="mt-1 text-sm" style={{ color: 'var(--text-secondary)' }}>
                {mode === 'login'
                  ? 'Log in to access your personalized fitness dashboard'
                  : 'Create your free account and get your first workout in 60 seconds'}
              </p>
            </div>

            {(error || sessionNotice) && (
              <div className="mb-4 rounded-xl border border-red-300 bg-red-50 dark:bg-red-900/20 dark:border-red-700 p-3.5 text-sm text-red-700 dark:text-red-300 flex items-center gap-2">
                <span>⚠️</span> {error || sessionNotice}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              {mode === 'signup' && (
                <>
                  {/* User type toggle */}
                  <div>
                    <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>I am a</label>
                    <div className="grid grid-cols-2 gap-2">
                      {['student', 'employee'].map((t) => (
                        <button key={t} type="button" onClick={() => set('user_type', t)}
                          className={`rounded-xl border py-2.5 text-sm font-semibold capitalize transition ${form.user_type === t ? 'border-green-500 bg-green-500/10 text-green-700 dark:text-green-400' : 'border-gray-200 dark:border-gray-700 text-gray-500 hover:border-green-300'}`}>
                          {t === 'student' ? '🎓 Student' : '💼 Employee'}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div>
                    <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>Full Name / Alias</label>
                    <div className="relative">
                      <User className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-green-500" />
                      <input type="text" value={form.display_name} onChange={(e) => set('display_name', e.target.value)} placeholder="e.g., Priya Sharma" required
                        className="w-full rounded-xl border pl-10 pr-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-green-400 transition"
                        style={{ background: 'var(--bg-primary)', borderColor: 'var(--border)', color: 'var(--text-primary)' }} />
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>Primary Goal</label>
                      <select value={form.fitness_goal} onChange={(e) => set('fitness_goal', e.target.value)}
                        className="w-full rounded-xl border px-3 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-green-400"
                        style={{ background: 'var(--bg-primary)', borderColor: 'var(--border)', color: 'var(--text-primary)' }}>
                        {GOALS.map((g) => <option key={g.value} value={g.value}>{g.label}</option>)}
                      </select>
                    </div>
                    <div>
                      <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>Level</label>
                      <select value={form.experience_level} onChange={(e) => set('experience_level', e.target.value)}
                        className="w-full rounded-xl border px-3 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-green-400"
                        style={{ background: 'var(--bg-primary)', borderColor: 'var(--border)', color: 'var(--text-primary)' }}>
                        <option value="beginner">🌱 Beginner</option>
                        <option value="intermediate">⭐ Intermediate</option>
                      </select>
                    </div>
                  </div>
                </>
              )}

              <div>
                <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>Email Address</label>
                <div className="relative">
                  <Mail className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-green-500" />
                  <input type="email" value={form.email} onChange={(e) => set('email', e.target.value)} placeholder="you@example.com" required
                    className="w-full rounded-xl border pl-10 pr-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-green-400 transition"
                    style={{ background: 'var(--bg-primary)', borderColor: 'var(--border)', color: 'var(--text-primary)' }} />
                </div>
              </div>

              <div>
                <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>Password</label>
                <div className="relative">
                  <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-green-500" />
                  <input type={showPass ? 'text' : 'password'} value={form.password} onChange={(e) => set('password', e.target.value)} placeholder="••••••••" required
                    className="w-full rounded-xl border pl-10 pr-11 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-green-400 transition"
                    style={{ background: 'var(--bg-primary)', borderColor: 'var(--border)', color: 'var(--text-primary)' }} />
                  <button type="button" onClick={() => setShowPass(!showPass)} className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-green-500">
                    {showPass ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
              </div>

              <button type="submit" disabled={loading}
                className="w-full rounded-xl bg-gradient-to-r from-green-600 to-emerald-500 py-3.5 text-sm font-bold text-white shadow-lg shadow-green-500/30 transition hover:brightness-110 disabled:opacity-60 flex items-center justify-center gap-2 mt-2">
                {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : mode === 'login' ? '🚀 Log In to FitMate' : '🎯 Create My Account'}
              </button>
            </form>

            <p className="mt-5 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
              {mode === 'login' ? "Don't have an account?" : 'Already have an account?'}{' '}
              <button type="button" onClick={() => { setMode(mode === 'login' ? 'signup' : 'login'); setError('') }}
                className="font-bold text-green-600 hover:underline">
                {mode === 'login' ? 'Sign Up Free' : 'Log In'}
              </button>
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
