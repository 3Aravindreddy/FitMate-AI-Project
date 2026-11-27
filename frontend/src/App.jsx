import { useEffect, useState } from 'react'
import { AppProvider, useApp } from './context/AppContext'
import { api } from './api/client'

import AuthPage from './pages/AuthPage'
import Sidebar from './components/Sidebar'
import Dashboard from './components/Dashboard'
import ContextForm from './components/ContextForm'
import RecommendationView from './components/RecommendationView'
import ChatBotView from './components/ChatBotView'
import HistoryView from './components/HistoryView'

function AppInner() {
  const { user, login, logout } = useApp()
  const [activeTab, setActiveTab] = useState('dashboard')
  const [health, setHealth] = useState(null)
  const [recommendation, setRecommendation] = useState(null)
  const [summary, setSummary] = useState(null)
  const [chatMessages, setChatMessages] = useState([])
  const [generating, setGenerating] = useState(false)
  const [modifying, setModifying] = useState(false)
  const [sendingChat, setSendingChat] = useState(false)

  useEffect(() => {
    api.getHealth().then(setHealth).catch(() => null)
  }, [])

  useEffect(() => {
    if (!user?.user_id) return
    const userId = user.user_id
    let active = true

    api.getProfile(userId)
      .then((profile) => {
        if (active) login({ ...profile, email: user.email })
      })
      .catch((error) => {
        if (active && error.status === 404) {
          logout('Your saved session no longer matches the FitMate database. Please log in or create your account again.')
        }
      })

    Promise.all([
      api.getActivitySummary(userId).catch(() => null),
      api.getChatHistory(userId).catch(() => []),
      api.getLatestRecommendation(userId).catch(() => null),
    ]).then(([s, c, r]) => {
      setSummary(s)
      setChatMessages(c)
      setRecommendation(r)
    })
    return () => { active = false }
  }, [user?.user_id])

  if (!user) return <AuthPage />

  const handleGenerate = async (payload) => {
    setGenerating(true)
    try {
      const rec = await api.generateRecommendation(payload)
      setRecommendation(rec)
      setActiveTab('workout')
    } finally {
      setGenerating(false)
    }
  }

  const handleModify = async (recId, payload) => {
    setModifying(true)
    try {
      setRecommendation(await api.modifyRecommendation(recId, payload))
    } finally {
      setModifying(false)
    }
  }

  const handleComplete = async (payload) => {
    await api.recordCompletion(payload)
    const [s, r] = await Promise.all([
      api.getActivitySummary(payload.user_id).catch(() => null),
      api.getLatestRecommendation(payload.user_id).catch(() => null),
    ])
    setSummary(s)
    setRecommendation(r)
  }

  const handleSendChat = async (payload) => {
    setSendingChat(true)
    const opt = { message_id: Date.now(), user_id: payload.user_id, role: 'user', content: payload.message, source: 'user', created_at: new Date().toISOString() }
    setChatMessages((p) => [...p, opt])
    try {
      await api.sendChatMessage(payload)
      setChatMessages(await api.getChatHistory(payload.user_id))
    } finally {
      setSendingChat(false)
    }
  }

  const renderPage = () => {
    switch (activeTab) {
      case 'dashboard':
        return <Dashboard activeProfile={user} summary={summary} onNavigate={setActiveTab} aiMode={health?.ai_mode} />
      case 'context':
        return (
          <ContextForm
            activeProfile={user}
            onGenerate={handleGenerate}
            loading={generating}
          />
        )
      case 'workout':
        return (
          <RecommendationView
            recommendation={recommendation}
            onModify={handleModify}
            onComplete={handleComplete}
            onOpenChat={() => setActiveTab('chat')}
            onGoToContext={() => setActiveTab('context')}
            modifying={modifying}
          />
        )
      case 'chat':
        return (
          <ChatBotView
            activeProfile={user}
            activeRecommendation={recommendation}
            messages={chatMessages}
            onSendMessage={handleSendChat}
            sending={sendingChat}
          />
        )
      case 'history':
      case 'progress':
        return <HistoryView summary={summary} />
      default:
        return (
          <div className="rounded-2xl border p-10 text-center" style={{ background: 'var(--card-bg)', borderColor: 'var(--border)' }}>
            <p style={{ color: 'var(--text-secondary)' }}>Coming soon — stay fit! 💪</p>
          </div>
        )
    }
  }

  return (
    <div className="flex min-h-screen" style={{ background: 'var(--bg-primary)' }}>
      <Sidebar activeTab={activeTab} onChangeTab={setActiveTab} />
      <main className="ml-64 flex-1 overflow-auto">
        {/* Top bar */}
        <div className="sticky top-0 z-30 flex items-center justify-between border-b px-6 py-3"
          style={{ background: 'var(--bg-secondary)', borderColor: 'var(--border)' }}>
          <div>
            <span className="text-sm font-bold capitalize" style={{ color: 'var(--text-primary)' }}>
              {activeTab === 'dashboard' ? '🏠 Dashboard' :
               activeTab === 'context' ? '📋 Daily Check-In' :
               activeTab === 'workout' ? '💪 Workout Plan' :
               activeTab === 'chat' ? '🤖 AI Coach Chat' :
               activeTab === 'history' ? '📊 Activity History' :
               activeTab === 'progress' ? '🏆 My Progress' : activeTab}
            </span>
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              {health?.ai_mode === 'hybrid_ai' ? '✦ Gemini 2.5 Flash Active' : '✦ Smart Rules Engine'}
            </p>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-xs rounded-full border border-green-500/30 bg-green-500/10 px-3 py-1 font-semibold text-green-600 dark:text-green-300">
              {user?.display_name}
            </span>
          </div>
        </div>

        {/* Page content */}
        <div className="p-6">{renderPage()}</div>
      </main>
    </div>
  )
}

export default function App() {
  return (
    <AppProvider>
      <AppInner />
    </AppProvider>
  )
}
