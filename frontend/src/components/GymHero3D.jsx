// 3D Gym Hero Component — pure CSS + SVG animation, no external dependencies
export default function GymHero3D({ size = 420 }) {
  return (
    <div className="relative select-none" style={{ width: size, height: size }}>
      {/* Glow background blobs */}
      <div className="absolute inset-0 rounded-full"
        style={{ background: 'radial-gradient(ellipse 60% 50% at 50% 50%, rgba(74,222,128,0.18) 0%, transparent 70%)' }} />

      {/* Outer orbit ring */}
      <div className="absolute animate-spin-slow"
        style={{ top: '8%', left: '8%', width: '84%', height: '84%', border: '2px dashed rgba(74,222,128,0.25)', borderRadius: '50%' }} />

      {/* Main dumbbell – floating */}
      <svg className="absolute animate-float drop-shadow-2xl"
        style={{ top: '15%', left: '10%', width: '80%', height: '50%' }}
        viewBox="0 0 320 120" fill="none">
        {/* Left weight plates */}
        <rect x="8" y="20" width="28" height="80" rx="6" fill="#052e16" stroke="#16a34a" strokeWidth="2"/>
        <rect x="20" y="12" width="18" height="96" rx="5" fill="#064e3b" stroke="#22c55e" strokeWidth="1.5"/>
        {/* Bar */}
        <rect x="38" y="52" width="244" height="16" rx="8" fill="url(#barGrad)"/>
        <defs>
          <linearGradient id="barGrad" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#166534"/>
            <stop offset="50%" stopColor="#4ade80"/>
            <stop offset="100%" stopColor="#166534"/>
          </linearGradient>
        </defs>
        {/* Right weight plates */}
        <rect x="274" y="12" width="18" height="96" rx="5" fill="#064e3b" stroke="#22c55e" strokeWidth="1.5"/>
        <rect x="284" y="20" width="28" height="80" rx="6" fill="#052e16" stroke="#16a34a" strokeWidth="2"/>
        {/* Shine */}
        <rect x="38" y="52" width="244" height="4" rx="2" fill="rgba(255,255,255,0.15)"/>
      </svg>

      {/* Smartwatch / fitness ring */}
      <div className="absolute animate-pulse-ring"
        style={{ bottom: '28%', right: '8%', width: 90, height: 90 }}>
        <svg viewBox="0 0 90 90" fill="none">
          <circle cx="45" cy="45" r="40" stroke="#16a34a" strokeWidth="3" fill="#052e16" fillOpacity="0.8"/>
          <circle cx="45" cy="45" r="32" stroke="#4ade80" strokeWidth="2" strokeDasharray="140 60" strokeLinecap="round"
            style={{ transform: 'rotate(-90deg)', transformOrigin: '45px 45px' }}/>
          <text x="45" y="49" textAnchor="middle" fill="#4ade80" fontSize="11" fontWeight="bold">78%</text>
          {/* Watch band */}
          <rect x="37" y="2" width="16" height="12" rx="4" fill="#064e3b" stroke="#22c55e" strokeWidth="1"/>
          <rect x="37" y="76" width="16" height="12" rx="4" fill="#064e3b" stroke="#22c55e" strokeWidth="1"/>
        </svg>
      </div>

      {/* Floating kettlebell */}
      <div className="absolute animate-float"
        style={{ bottom: '10%', left: '5%', width: 70, height: 70, animationDelay: '-2s' }}>
        <svg viewBox="0 0 70 70" fill="none">
          <ellipse cx="35" cy="50" rx="22" ry="18" fill="#052e16" stroke="#16a34a" strokeWidth="2"/>
          <ellipse cx="35" cy="50" rx="22" ry="18" fill="url(#kbGrad)" fillOpacity="0.6"/>
          <defs>
            <radialGradient id="kbGrad" cx="40%" cy="35%">
              <stop offset="0%" stopColor="#4ade80" stopOpacity="0.5"/>
              <stop offset="100%" stopColor="#052e16" stopOpacity="0"/>
            </radialGradient>
          </defs>
          <path d="M26 32 Q28 10 35 8 Q42 10 44 32" stroke="#22c55e" strokeWidth="3" fill="none" strokeLinecap="round"/>
          <ellipse cx="35" cy="10" rx="8" ry="5" fill="#064e3b" stroke="#22c55e" strokeWidth="1.5"/>
          <ellipse cx="35" cy="50" rx="10" ry="7" fill="rgba(74,222,128,0.1)"/>
        </svg>
      </div>

      {/* Water bottle */}
      <div className="absolute animate-float"
        style={{ top: '10%', right: '5%', width: 44, height: 90, animationDelay: '-1s' }}>
        <svg viewBox="0 0 44 90" fill="none">
          <rect x="10" y="4" width="24" height="6" rx="3" fill="#064e3b" stroke="#22c55e" strokeWidth="1"/>
          <rect x="6" y="10" width="32" height="70" rx="8" fill="#052e16" stroke="#16a34a" strokeWidth="1.5"/>
          <rect x="10" y="40" width="24" height="30" rx="4" fill="rgba(74,222,128,0.15)"/>
          <rect x="6" y="10" width="32" height="12" rx="4" fill="#064e3b"/>
          <text x="22" y="58" textAnchor="middle" fill="#4ade80" fontSize="7" fontWeight="bold">FIT</text>
        </svg>
      </div>

      {/* Stats card floating */}
      <div className="absolute animate-float rounded-2xl border border-green-500/30 bg-white/10 px-3 py-2 backdrop-blur-sm"
        style={{ top: '58%', left: '20%', animationDelay: '-3s', boxShadow: '0 8px 32px rgba(22,163,74,0.2)' }}>
        <div className="text-[10px] text-green-300 font-semibold">Today's Goal</div>
        <div className="text-sm font-bold text-green-100 mt-0.5">🔥 350 kcal</div>
      </div>

      {/* Particle dots */}
      {[...Array(6)].map((_, i) => (
        <div key={i} className="absolute rounded-full animate-pulse-ring bg-green-400"
          style={{
            width: 5 + (i % 3), height: 5 + (i % 3),
            top: `${[20, 70, 45, 80, 30, 60][i]}%`,
            left: `${[85, 15, 90, 80, 2, 50][i]}%`,
            animationDelay: `${i * 0.4}s`,
            opacity: 0.5
          }} />
      ))}
    </div>
  )
}
