import { useState } from 'react'
import { ArrowRight, CheckCircle2, PlusCircle, Sparkles, UserCheck } from 'lucide-react'

const GOALS = [
  { value: 'general_fitness', label: 'General Fitness', desc: 'Balanced energy, strength & daily movement' },
  { value: 'fat_loss', label: 'Fat Loss & Conditioning', desc: 'Calorie-burning circuits & brisk intervals' },
  { value: 'strength', label: 'Strength Building', desc: 'Progressive resistance & muscle control' },
  { value: 'stamina', label: 'Stamina & Endurance', desc: 'Sustained cardio & work capacity' },
  { value: 'mobility', label: 'Mobility & Posture Reset', desc: 'Relieve study stiffness & improve range' },
]

const DIETS = [
  { value: 'no_preference', label: 'No Preference' },
  { value: 'vegetarian', label: 'Vegetarian' },
  { value: 'eggetarian', label: 'Eggetarian' },
  { value: 'non_vegetarian', label: 'Non-Vegetarian' },
  { value: 'vegan', label: 'Vegan' },
]

export default function ProfileView({
  profiles,
  activeProfile,
  onSelectProfile,
  onCreateProfile,
  onUpdateGoal,
  onNextStep,
}) {
  const [displayName, setDisplayName] = useState('')
  const [fitnessGoal, setFitnessGoal] = useState('general_fitness')
  const [experienceLevel, setExperienceLevel] = useState('beginner')
  const [dietaryPreference, setDietaryPreference] = useState('vegetarian')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (displayName.trim().length < 2) {
      setError('Please enter an alias or first name (at least 2 characters).')
      return
    }
    setSaving(true)
    try {
      await onCreateProfile({
        display_name: displayName.trim(),
        fitness_goal: fitnessGoal,
        experience_level: experienceLevel,
        dietary_preference: dietaryPreference,
      })
      setDisplayName('')
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-5">
      <div className="space-y-6 lg:col-span-3">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-white">1. Select Student Profile</h2>
              <p className="text-sm text-slate-400">
                Minimal demo profile — no sensitive health data or personal contact info stored.
              </p>
            </div>
            <UserCheck className="h-6 w-6 text-emerald-400" />
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            {profiles.map((profile) => {
              const isSelected = activeProfile?.user_id === profile.user_id
              return (
                <button
                  key={profile.user_id}
                  type="button"
                  onClick={() => onSelectProfile(profile)}
                  className={`flex flex-col items-start rounded-xl border p-4 text-left transition ${
                    isSelected
                      ? 'border-emerald-500 bg-emerald-500/10 shadow-md shadow-emerald-500/10'
                      : 'border-slate-800 bg-slate-950/60 hover:border-slate-700'
                  }`}
                >
                  <div className="flex w-full items-center justify-between">
                    <span className="font-semibold text-white">{profile.display_name}</span>
                    {isSelected && <CheckCircle2 className="h-4 w-4 text-emerald-400" />}
                  </div>
                  <span className="mt-1 text-xs capitalize text-emerald-300">
                    Goal: {profile.fitness_goal.replace('_', ' ')}
                  </span>
                  <span className="mt-0.5 text-xs capitalize text-slate-400">
                    {profile.experience_level} • {profile.dietary_preference.replace('_', ' ')}
                  </span>
                </button>
              )
            })}
          </div>

          {activeProfile && (
            <div className="mt-6 rounded-xl border border-slate-800 bg-slate-950/70 p-4">
              <div className="mb-3 flex items-center justify-between">
                <span className="text-sm font-medium text-slate-200">
                  Update Goal for {activeProfile.display_name}
                </span>
                <Sparkles className="h-4 w-4 text-cyan-400" />
              </div>
              <div className="flex flex-wrap gap-2">
                {GOALS.map((g) => (
                  <button
                    key={g.value}
                    type="button"
                    onClick={() => onUpdateGoal(activeProfile.user_id, g.value)}
                    className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                      activeProfile.fitness_goal === g.value
                        ? 'bg-cyan-500 text-slate-950'
                        : 'border border-slate-700 bg-slate-900 text-slate-300 hover:border-slate-600'
                    }`}
                  >
                    {g.label}
                  </button>
                ))}
              </div>
              <button
                type="button"
                onClick={onNextStep}
                className="mt-5 inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400"
              >
                <span>Continue to Daily Context</span>
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          )}
        </div>
      </div>

      <div className="lg:col-span-2">
        <form
          onSubmit={handleSubmit}
          className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6 space-y-4"
        >
          <div className="flex items-center gap-2">
            <PlusCircle className="h-5 w-5 text-emerald-400" />
            <h3 className="text-lg font-semibold text-white">Create New Profile</h3>
          </div>

          {error && (
            <div className="rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">
              {error}
            </div>
          )}

          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">
              Student Name / Alias
            </label>
            <input
              type="text"
              value={displayName}
              onChange={(e) => setDisplayName(e.target.value)}
              placeholder="e.g., Priya (Hostel B)"
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:border-emerald-500 focus:outline-none"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-medium text-slate-300">Primary Goal</label>
            <select
              value={fitnessGoal}
              onChange={(e) => setFitnessGoal(e.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-white focus:border-emerald-500 focus:outline-none"
            >
              {GOALS.map((g) => (
                <option key={g.value} value={g.value}>
                  {g.label}
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">Level</label>
              <select
                value={experienceLevel}
                onChange={(e) => setExperienceLevel(e.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-white focus:border-emerald-500 focus:outline-none"
              >
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
              </select>
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-slate-300">Diet Style</label>
              <select
                value={dietaryPreference}
                onChange={(e) => setDietaryPreference(e.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-white focus:border-emerald-500 focus:outline-none"
              >
                {DIETS.map((d) => (
                  <option key={d.value} value={d.value}>
                    {d.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <button
            type="submit"
            disabled={saving}
            className="w-full rounded-xl bg-slate-100 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-white disabled:opacity-60"
          >
            {saving ? 'Creating...' : 'Create & Activate Profile'}
          </button>
        </form>
      </div>
    </div>
  )
}
