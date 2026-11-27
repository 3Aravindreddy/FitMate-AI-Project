import { ShieldAlert } from 'lucide-react'

export default function SafetyBanner({ message }) {
  return (
    <div className="border-b border-amber-500/20 bg-amber-500/10 px-4 py-2 text-xs text-amber-200">
      <div className="mx-auto flex max-w-6xl items-center gap-2">
        <ShieldAlert className="h-4 w-4 shrink-0 text-amber-400" />
        <p>
          {message ||
            'General wellness guidance only — not medical advice. Stop immediately if you experience pain, dizziness, or unusual discomfort.'}
        </p>
      </div>
    </div>
  )
}
