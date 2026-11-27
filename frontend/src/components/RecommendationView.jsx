import { useEffect, useState } from 'react'
import {
  ArrowLeftRight,
  Bot,
  CheckCircle2,
  Clock,
  Feather,
  Flame,
  Play,
  RefreshCw,
  Square,
} from 'lucide-react'

const PHASE_STYLES = {
  warmup: { label: 'Warm-Up', badge: 'bg-sky-500/15 text-sky-300 border-sky-500/30' },
  main: { label: 'Main Circuit', badge: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30' },
  cooldown: { label: 'Cool-Down', badge: 'bg-purple-500/15 text-purple-300 border-purple-500/30' },
}

export default function RecommendationView({
  recommendation,
  onModify,
  onComplete,
  onOpenChat,
  onGoToContext,
  modifying,
}) {
  const [timerSeconds, setTimerSeconds] = useState(0)
  const [timerRunning, setTimerRunning] = useState(false)
  const [showCompleteForm, setShowCompleteForm] = useState(false)
  const [effort, setEffort] = useState(3)
  const [notes, setNotes] = useState('')
  const [status, setStatus] = useState('completed')
  const [savingCompletion, setSavingCompletion] = useState(false)
  const [feedbackMsg, setFeedbackMsg] = useState('')

  useEffect(() => {
    if (!timerRunning) return undefined
    const interval = setInterval(() => {
      setTimerSeconds((prev) => prev + 1)
    }, 1000)
    return () => clearInterval(interval)
  }, [timerRunning])

  if (!recommendation) {
    return (
      <div className="mx-auto max-w-2xl rounded-2xl border border-slate-800 bg-slate-900/70 p-10 text-center">
        <Flame className="mx-auto h-10 w-10 text-emerald-400" />
        <h2 className="mt-4 text-xl font-semibold text-white">No Workout Generated Yet</h2>
        <p className="mt-2 text-sm text-slate-400">
          Submit today&apos;s available time, energy, environment, and equipment to get an adaptive
          workout plan.
        </p>
        <button
          type="button"
          onClick={onGoToContext}
          className="mt-6 rounded-xl bg-emerald-500 px-5 py-2.5 text-sm font-semibold text-slate-950 hover:bg-emerald-400"
        >
          Set Today&apos;s Context
        </button>
      </div>
    )
  }

  const formatClock = (secs) => {
    const mins = Math.floor(secs / 60)
    const rem = secs % 60
    return `${String(mins).padStart(2, '0')}:${String(rem).padStart(2, '0')}`
  }

  const handleCompleteSubmit = async (e) => {
    e.preventDefault()
    setSavingCompletion(true)
    setFeedbackMsg('')
    try {
      await onComplete({
        user_id: recommendation.user_id,
        recommendation_id: recommendation.recommendation_id,
        status,
        perceived_effort: effort,
        notes,
      })
      setShowCompleteForm(false)
      setFeedbackMsg('Workout recorded! Check your History tab.')
      setTimerRunning(false)
    } catch (err) {
      setFeedbackMsg(err.message)
    } finally {
      setSavingCompletion(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header Summary Card */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full border border-emerald-500/30 bg-emerald-500/15 px-3 py-1 text-xs font-medium text-emerald-300">
                {recommendation.source === 'gemini_ai' || recommendation.source === 'ai_hybrid'
                  ? 'Gemini AI Recommendation'
                  : 'Saved Offline Recommendation'}
              </span>
              <span className="flex items-center gap-1 rounded-full border border-slate-700 bg-slate-950 px-3 py-1 text-xs text-slate-300">
                <Clock className="h-3.5 w-3.5 text-cyan-400" />
                {recommendation.duration_minutes} min
              </span>
              <span className="rounded-full border border-slate-700 bg-slate-950 px-3 py-1 text-xs capitalize text-slate-300">
                {recommendation.context_summary?.environment} •{' '}
                {recommendation.context_summary?.energy_level} energy
              </span>
            </div>
            <h2 className="text-2xl font-bold text-white">{recommendation.title}</h2>
            <p className="max-w-3xl text-sm text-slate-300">{recommendation.explanation}</p>
          </div>

          {/* Live Session Timer */}
          <div className="flex items-center gap-3 rounded-xl border border-slate-800 bg-slate-950/90 px-4 py-3">
            <div>
              <div className="text-[11px] uppercase tracking-wider text-slate-400">Session Timer</div>
              <div className="font-mono text-xl font-bold text-emerald-400">
                {formatClock(timerSeconds)}
              </div>
            </div>
            <button
              type="button"
              onClick={() => setTimerRunning((r) => !r)}
              className="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-500 text-slate-950 hover:bg-emerald-400"
              title={timerRunning ? 'Pause timer' : 'Start timer'}
            >
              {timerRunning ? <Square className="h-4 w-4" /> : <Play className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {/* Review / Modify Action Bar */}
        <div className="mt-5 flex flex-wrap items-center gap-2.5 border-t border-slate-800 pt-4">
          <button
            type="button"
            disabled={modifying || recommendation.is_completed}
            onClick={() => onModify(recommendation.recommendation_id, { action: 'easier' })}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2 text-xs font-medium text-slate-200 transition hover:border-cyan-500/60 hover:text-cyan-300 disabled:opacity-50"
          >
            <Feather className="h-3.5 w-3.5" />
            <span>Make Easier</span>
          </button>

          <button
            type="button"
            disabled={modifying || recommendation.is_completed}
            onClick={() => onModify(recommendation.recommendation_id, { action: 'regenerate' })}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2 text-xs font-medium text-slate-200 transition hover:border-emerald-500/60 hover:text-emerald-300 disabled:opacity-50"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${modifying ? 'animate-spin' : ''}`} />
            <span>Alternative Plan</span>
          </button>

          <button
            type="button"
            onClick={onOpenChat}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-950 px-3.5 py-2 text-xs font-medium text-slate-200 transition hover:border-purple-500/60 hover:text-purple-300"
          >
            <Bot className="h-3.5 w-3.5" />
            <span>Ask AI Coach</span>
          </button>

          <div className="ml-auto">
            {recommendation.is_completed ? (
              <span className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500/15 px-4 py-2 text-xs font-semibold text-emerald-300">
                <CheckCircle2 className="h-4 w-4" />
                Completed &amp; Logged
              </span>
            ) : (
              <button
                type="button"
                onClick={() => setShowCompleteForm((s) => !s)}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-semibold text-slate-950 transition hover:bg-emerald-400"
              >
                <CheckCircle2 className="h-4 w-4" />
                <span>Mark Workout Complete</span>
              </button>
            )}
          </div>
        </div>

        {feedbackMsg && (
          <div className="mt-3 rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-3 py-2 text-xs text-emerald-300">
            {feedbackMsg}
          </div>
        )}

        {showCompleteForm && !recommendation.is_completed && (
          <form
            onSubmit={handleCompleteSubmit}
            className="mt-4 space-y-4 rounded-xl border border-slate-800 bg-slate-950/90 p-4"
          >
            <h3 className="text-sm font-semibold text-white">Log Workout Completion</h3>
            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <label className="mb-1 block text-xs text-slate-400">Completion Status</label>
                <select
                  value={status}
                  onChange={(e) => setStatus(e.target.value)}
                  className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white"
                >
                  <option value="completed">Completed Full Workout</option>
                  <option value="partial">Partially Completed</option>
                  <option value="skipped">Skipped Today</option>
                </select>
              </div>
              <div>
                <label className="mb-1 block text-xs text-slate-400">
                  Effort Rating (1 = Easy, 5 = Hard)
                </label>
                <div className="flex gap-2">
                  {[1, 2, 3, 4, 5].map((n) => (
                    <button
                      key={n}
                      type="button"
                      onClick={() => setEffort(n)}
                      className={`flex-1 rounded-lg border py-2 text-xs font-semibold ${
                        effort === n
                          ? 'border-emerald-500 bg-emerald-500 text-slate-950'
                          : 'border-slate-700 bg-slate-900 text-slate-300'
                      }`}
                    >
                      {n}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div>
              <label className="mb-1 block text-xs text-slate-400">Notes (optional)</label>
              <input
                type="text"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="e.g., Completed in hostel room before class"
                className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-white placeholder-slate-500"
              />
            </div>

            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowCompleteForm(false)}
                className="rounded-lg border border-slate-700 px-4 py-2 text-xs text-slate-300"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={savingCompletion}
                className="rounded-lg bg-emerald-500 px-4 py-2 text-xs font-semibold text-slate-950 hover:bg-emerald-400"
              >
                {savingCompletion ? 'Saving...' : 'Save Activity'}
              </button>
            </div>
          </form>
        )}
      </div>

      {/* Exercise Cards */}
      <div className="grid gap-4 md:grid-cols-2">
        {recommendation.exercises.map((ex, index) => {
          const style = PHASE_STYLES[ex.phase] || PHASE_STYLES.main
          return (
            <div
              key={`${ex.id}-${index}`}
              className="flex flex-col justify-between rounded-2xl border border-slate-800 bg-slate-900/70 p-5"
            >
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span
                      className={`inline-block rounded-full border px-2.5 py-0.5 text-[11px] font-medium ${style.badge}`}
                    >
                      {style.label}
                    </span>
                    <h3 className="mt-2 text-lg font-semibold text-white">
                      {index + 1}. {ex.name}
                    </h3>
                  </div>

                  {!recommendation.is_completed && (
                    <button
                      type="button"
                      disabled={modifying}
                      onClick={() =>
                        onModify(recommendation.recommendation_id, {
                          action: 'swap',
                          exercise_id: ex.id,
                        })
                      }
                      title="Swap this exercise"
                      className="inline-flex items-center gap-1 rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-slate-300 hover:border-emerald-500/50 hover:text-emerald-300 disabled:opacity-50"
                    >
                      <ArrowLeftRight className="h-3.5 w-3.5" />
                      <span>Swap</span>
                    </button>
                  )}
                </div>

                <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-300">
                  <span className="rounded-md bg-slate-950 px-2.5 py-1">
                    {ex.sets} {ex.sets === 1 ? 'set' : 'sets'} • {ex.duration_or_reps}
                  </span>
                  <span className="rounded-md bg-slate-950 px-2.5 py-1">
                    Rest: {ex.rest_seconds}s
                  </span>
                  <span className="rounded-md bg-slate-950 px-2.5 py-1 capitalize">
                    Target: {ex.target_muscle}
                  </span>
                </div>

                <p className="mt-3 text-sm leading-relaxed text-slate-300">{ex.instruction}</p>
              </div>

              <div className="mt-4 rounded-xl border border-slate-800 bg-slate-950/70 px-3 py-2 text-xs text-slate-400">
                <span className="font-semibold text-cyan-300">Easier option: </span>
                {ex.easier_variant}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
