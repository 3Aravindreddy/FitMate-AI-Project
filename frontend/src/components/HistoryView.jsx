import { CalendarCheck2, Clock, Flame, Trophy } from 'lucide-react'

export default function HistoryView({ summary }) {
  if (!summary) {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-8 text-center text-sm text-slate-400">
        Loading activity summary...
      </div>
    )
  }

  const stats = [
    {
      label: 'Completed Workouts',
      value: summary.completed_count,
      icon: Trophy,
      accent: 'text-emerald-400',
    },
    {
      label: 'Active Minutes Logged',
      value: `${summary.total_minutes} min`,
      icon: Clock,
      accent: 'text-cyan-400',
    },
    {
      label: 'Total Sessions Tracked',
      value: summary.total_workouts,
      icon: Flame,
      accent: 'text-amber-400',
    },
  ]

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-3">
        {stats.map(({ label, value, icon: Icon, accent }) => (
          <div
            key={label}
            className="rounded-2xl border border-slate-800 bg-slate-900/70 p-5"
          >
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-400">{label}</span>
              <Icon className={`h-5 w-5 ${accent}`} />
            </div>
            <div className="mt-2 text-2xl font-bold text-white">{value}</div>
          </div>
        ))}
      </div>

      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
        <div className="mb-4 flex items-center gap-2">
          <CalendarCheck2 className="h-5 w-5 text-emerald-400" />
          <h2 className="text-lg font-semibold text-white">Recent Activity Log</h2>
        </div>

        {summary.recent_completions.length === 0 ? (
          <p className="rounded-xl border border-slate-800 bg-slate-950/60 p-6 text-center text-sm text-slate-400">
            No completed workouts logged yet. Generate a plan and click &ldquo;Mark Workout
            Complete&rdquo; after finishing!
          </p>
        ) : (
          <div className="space-y-3">
            {summary.recent_completions.map((item) => (
              <div
                key={item.completion_id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-800 bg-slate-950/70 p-4"
              >
                <div>
                  <h3 className="font-semibold text-white">{item.workout_title}</h3>
                  <p className="mt-0.5 text-xs text-slate-400">
                    {new Date(item.completed_at).toLocaleString()} • {item.duration_minutes} min
                    {item.perceived_effort ? ` • Effort ${item.perceived_effort}/5` : ''}
                  </p>
                  {item.notes && <p className="mt-1 text-xs text-slate-300">&ldquo;{item.notes}&rdquo;</p>}
                </div>
                <span
                  className={`rounded-full px-3 py-1 text-xs font-medium capitalize ${
                    item.status === 'completed'
                      ? 'bg-emerald-500/15 text-emerald-300'
                      : item.status === 'partial'
                      ? 'bg-amber-500/15 text-amber-300'
                      : 'bg-slate-800 text-slate-300'
                  }`}
                >
                  {item.status}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
