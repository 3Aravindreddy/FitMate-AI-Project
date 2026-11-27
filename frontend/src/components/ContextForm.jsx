import { useState } from 'react'
import { Battery, Clock, Dumbbell, Home, Loader2, Sparkles } from 'lucide-react'

const TIME_PRESETS = [10, 15, 20, 30, 45, 60]

const ENERGY_OPTIONS = [
  { value: 'low', label: 'Low Energy', desc: 'Gentle pacing, mobility & low impact' },
  { value: 'medium', label: 'Medium Energy', desc: 'Balanced reps & steady rhythm' },
  { value: 'high', label: 'High Energy', desc: 'Higher volume & brisk intervals' },
]

const ENVIRONMENTS = [
  { value: 'hostel', label: 'Hostel Room', desc: 'Compact, quiet & roommate-friendly' },
  { value: 'home', label: 'Home', desc: 'Living space / bedroom workout' },
  { value: 'campus', label: 'Campus Ground', desc: 'Open outdoor space' },
  { value: 'gym', label: 'Gym', desc: 'Full training floor' },
]

const EQUIPMENT_OPTIONS = [
  { value: 'none', label: 'No Equipment (Bodyweight)' },
  { value: 'mat', label: 'Yoga / Exercise Mat' },
  { value: 'dumbbells', label: 'Dumbbells' },
  { value: 'resistance_band', label: 'Resistance Band' },
  { value: 'pullup_bar', label: 'Pull-Up Bar' },
]

export default function ContextForm({ activeProfile, onGenerate, loading }) {
  const [minutes, setMinutes] = useState(20)
  const [energy, setEnergy] = useState('medium')
  const [environment, setEnvironment] = useState('hostel')
  const [equipment, setEquipment] = useState(['none'])
  const [validationError, setValidationError] = useState('')

  const toggleEquipment = (item) => {
    if (item === 'none') {
      setEquipment(['none'])
      return
    }
    const withoutNone = equipment.filter((e) => e !== 'none')
    if (withoutNone.includes(item)) {
      const next = withoutNone.filter((e) => e !== item)
      setEquipment(next.length ? next : ['none'])
    } else {
      setEquipment([...withoutNone, item])
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setValidationError('')
    const parsedMinutes = Number(minutes)
    if (!Number.isInteger(parsedMinutes) || parsedMinutes < 5 || parsedMinutes > 120) {
      setValidationError('Available minutes must be a whole number between 5 and 120.')
      return
    }
    if (!activeProfile) {
      setValidationError('Please select or create a student profile first.')
      return
    }
    try {
      await onGenerate({
        user_id: activeProfile.user_id,
        available_minutes: parsedMinutes,
        energy_level: energy,
        environment,
        equipment,
      })
    } catch (err) {
      setValidationError(err.message)
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="mx-auto max-w-3xl space-y-6 rounded-2xl border border-slate-800 bg-slate-900/70 p-6"
    >
      <div>
        <h2 className="text-xl font-semibold text-white">2. Today&apos;s Workout Context</h2>
        <p className="text-sm text-slate-400">
          Tell FitMate what today looks like so your plan fits your real schedule and space.
        </p>
      </div>

      {validationError && (
        <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-3.5 text-sm text-rose-300">
          {validationError}
        </div>
      )}

      {/* Time */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <label className="flex items-center gap-2 text-sm font-medium text-slate-200">
            <Clock className="h-4 w-4 text-emerald-400" />
            <span>Available Time</span>
          </label>
          <span className="rounded-lg bg-emerald-500/15 px-2.5 py-1 text-sm font-semibold text-emerald-300">
            {minutes} min
          </span>
        </div>

        <input
          type="range"
          min="5"
          max="90"
          step="5"
          value={minutes}
          onChange={(e) => setMinutes(Number(e.target.value))}
          className="w-full accent-emerald-500"
        />

        <div className="flex flex-wrap gap-2">
          {TIME_PRESETS.map((preset) => (
            <button
              key={preset}
              type="button"
              onClick={() => setMinutes(preset)}
              className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                minutes === preset
                  ? 'bg-emerald-500 text-slate-950'
                  : 'border border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-600'
              }`}
            >
              {preset} min
            </button>
          ))}
        </div>
      </div>

      {/* Energy */}
      <div className="space-y-2.5">
        <label className="flex items-center gap-2 text-sm font-medium text-slate-200">
          <Battery className="h-4 w-4 text-cyan-400" />
          <span>Current Energy Level</span>
        </label>
        <div className="grid gap-3 sm:grid-cols-3">
          {ENERGY_OPTIONS.map((opt) => (
            <button
              key={opt.value}
              type="button"
              onClick={() => setEnergy(opt.value)}
              className={`rounded-xl border p-3.5 text-left transition ${
                energy === opt.value
                  ? 'border-cyan-400 bg-cyan-500/10'
                  : 'border-slate-800 bg-slate-950/70 hover:border-slate-700'
              }`}
            >
              <div className="text-sm font-semibold text-white">{opt.label}</div>
              <div className="mt-1 text-xs text-slate-400">{opt.desc}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Environment */}
      <div className="space-y-2.5">
        <label className="flex items-center gap-2 text-sm font-medium text-slate-200">
          <Home className="h-4 w-4 text-emerald-400" />
          <span>Workout Environment</span>
        </label>
        <div className="grid gap-3 sm:grid-cols-2">
          {ENVIRONMENTS.map((env) => (
            <button
              key={env.value}
              type="button"
              onClick={() => setEnvironment(env.value)}
              className={`rounded-xl border p-3.5 text-left transition ${
                environment === env.value
                  ? 'border-emerald-500 bg-emerald-500/10'
                  : 'border-slate-800 bg-slate-950/70 hover:border-slate-700'
              }`}
            >
              <div className="text-sm font-semibold text-white">{env.label}</div>
              <div className="mt-0.5 text-xs text-slate-400">{env.desc}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Equipment */}
      <div className="space-y-2.5">
        <label className="flex items-center gap-2 text-sm font-medium text-slate-200">
          <Dumbbell className="h-4 w-4 text-cyan-400" />
          <span>Available Equipment</span>
        </label>
        <div className="flex flex-wrap gap-2">
          {EQUIPMENT_OPTIONS.map((eq) => {
            const active = equipment.includes(eq.value)
            return (
              <button
                key={eq.value}
                type="button"
                onClick={() => toggleEquipment(eq.value)}
                className={`rounded-xl border px-3.5 py-2 text-xs font-medium transition ${
                  active
                    ? 'border-emerald-500 bg-emerald-500/15 text-emerald-300'
                    : 'border-slate-700 bg-slate-950 text-slate-300 hover:border-slate-600'
                }`}
              >
                {eq.label}
              </button>
            )
          })}
        </div>
      </div>

      <button
        type="submit"
        disabled={loading}
        className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-emerald-500 to-cyan-500 px-6 py-3.5 text-sm font-bold text-slate-950 shadow-lg shadow-emerald-500/20 transition hover:brightness-110 disabled:opacity-60"
      >
        {loading ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin" />
            <span>Generating Tailored Workout...</span>
          </>
        ) : (
          <>
            <Sparkles className="h-4 w-4" />
            <span>Generate Today&apos;s Workout Plan</span>
          </>
        )}
      </button>
    </form>
  )
}
