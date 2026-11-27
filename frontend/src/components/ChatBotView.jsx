import { useState } from 'react'
import { Bot, Loader2, Send, Sparkles, User } from 'lucide-react'

const QUICK_PROMPTS = [
  'Suggest a budget hostel post-workout snack',
  'How do I keep this workout quiet for my roommate?',
  'Can you give me an easier variation for today?',
  'Explain how today’s workout matches my goal',
]

export default function ChatBotView({
  activeProfile,
  activeRecommendation,
  messages,
  onSendMessage,
  sending,
}) {
  const [input, setInput] = useState('')
  const [error, setError] = useState('')

  const handleSend = async (textToSend) => {
    const trimmed = (textToSend ?? input).trim()
    if (!trimmed || !activeProfile) return
    setError('')
    if (!textToSend) setInput('')
    try {
      await onSendMessage({
        user_id: activeProfile.user_id,
        recommendation_id: activeRecommendation?.recommendation_id || null,
        message: trimmed,
      })
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="mx-auto flex h-[72vh] max-w-4xl flex-col rounded-2xl border border-slate-800 bg-slate-900/70 overflow-hidden">
      {/* Coach Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 bg-slate-950/70 px-5 py-4">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-cyan-500/15 text-cyan-400">
            <Bot className="h-5 w-5" />
          </div>
          <div>
            <h2 className="text-base font-semibold text-white">FitMate AI Coach</h2>
            <p className="text-xs text-slate-400">
              Aware of your profile, daily constraints
              {activeRecommendation ? ` & "${activeRecommendation.title}"` : ''}
            </p>
          </div>
        </div>
        <span className="inline-flex items-center gap-1 rounded-full border border-slate-700 bg-slate-900 px-3 py-1 text-[11px] text-slate-300">
          <Sparkles className="h-3 w-3 text-emerald-400" />
          Non-Medical Wellness Assistant
        </span>
      </div>

      {/* Messages */}
      <div className="flex-1 space-y-4 overflow-y-auto p-5">
        {messages.length === 0 && (
          <div className="rounded-xl border border-slate-800 bg-slate-950/70 p-4 text-sm text-slate-300">
            Welcome to FitMate AI, {activeProfile?.display_name || 'there'}! What would you like to know about
            your workout, exercise, nutrition, or progress today?
          </div>
        )}

        {messages.map((msg) => {
          const isUser = msg.role === 'user'
          return (
            <div
              key={msg.message_id}
              className={`flex items-start gap-3 ${isUser ? 'flex-row-reverse' : ''}`}
            >
              <div
                className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-lg ${
                  isUser ? 'bg-emerald-500 text-slate-950' : 'bg-slate-800 text-cyan-400'
                }`}
              >
                {isUser ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
              </div>
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  isUser
                    ? 'bg-emerald-500/15 text-emerald-100 border border-emerald-500/30'
                    : 'bg-slate-950 text-slate-200 border border-slate-800'
                }`}
              >
                <p className="whitespace-pre-wrap">{msg.content}</p>
                {!isUser && (
                  <span className="mt-1.5 block text-[10px] uppercase tracking-wider text-slate-500">
                    {msg.source === 'gemini_ai' || msg.source === 'ai_model'
                      ? 'Gemini AI Coach'
                      : msg.source === 'scope_guard'
                        ? 'FitMate Scope Guide'
                        : msg.source === 'ai_unavailable'
                          ? 'AI Connection Status'
                          : 'Safety Response'}
                  </span>
                )}
              </div>
            </div>
          )
        })}

        {sending && (
          <div className="flex items-center gap-2 text-xs text-slate-400">
            <Loader2 className="h-4 w-4 animate-spin text-cyan-400" />
            <span>FitMate Coach is thinking...</span>
          </div>
        )}
      </div>

      {/* Quick Prompts */}
      <div className="flex flex-wrap gap-2 border-t border-slate-800/80 bg-slate-950/50 px-4 py-2.5">
        {QUICK_PROMPTS.map((prompt) => (
          <button
            key={prompt}
            type="button"
            disabled={sending}
            onClick={() => handleSend(prompt)}
            className="rounded-full border border-slate-700 bg-slate-900 px-3 py-1 text-xs text-slate-300 transition hover:border-cyan-500/60 hover:text-cyan-300 disabled:opacity-50"
          >
            {prompt}
          </button>
        ))}
      </div>

      {error && (
        <div className="bg-rose-500/10 px-4 py-2 text-xs text-rose-300">{error}</div>
      )}

      {/* Input Bar */}
      <form
        onSubmit={(e) => {
          e.preventDefault()
          handleSend()
        }}
        className="flex items-center gap-2 border-t border-slate-800 bg-slate-950 p-3"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about form, exercise swaps, or budget hostel meals..."
          className="flex-1 rounded-xl border border-slate-800 bg-slate-900 px-4 py-2.5 text-sm text-white placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
        />
        <button
          type="submit"
          disabled={sending || !input.trim()}
          className="inline-flex items-center gap-1.5 rounded-xl bg-cyan-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-cyan-400 disabled:opacity-50"
        >
          <Send className="h-4 w-4" />
          <span>Send</span>
        </button>
      </form>
    </div>
  )
}
