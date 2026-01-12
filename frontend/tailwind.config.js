/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'chronicle-navy': '#0f1729',
        'chronicle-deep': '#1a2332',
        'chronicle-parchment': '#f4e9d7',
        'chronicle-gold': '#d4af37',
        'chronicle-warm': '#8b7355',
        'chronicle-red': '#8B2635',
      },
      fontFamily: {
        'serif': ['Crimson Text', 'Georgia', 'serif'],
        'sans': ['Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        'paper': '0 10px 40px rgba(0, 0, 0, 0.3)',
        'glow-gold': '0 0 30px rgba(212, 175, 55, 0.4)',
        'glow-red': '0 0 30px rgba(139, 38, 53, 0.4)',
      },
      animation: {
        'float': 'float 6s ease-in-out infinite',
        'drift': 'drift 20s linear infinite',
        'page-flip': 'pageFlip 1s ease-in-out',
        'ink-spread': 'inkSpread 0.8s ease-out',
        'timeline-crack': 'timelineCrack 1s ease-out',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0px) rotate(0deg)' },
          '50%': { transform: 'translateY(-20px) rotate(3deg)' },
        },
        drift: {
          '0%': { transform: 'translateX(-100%) translateY(0)' },
          '100%': { transform: 'translateX(100vw) translateY(-50px)' },
        },
        pageFlip: {
          '0%': { transform: 'rotateY(0deg)', opacity: 1 },
          '50%': { transform: 'rotateY(90deg)', opacity: 0.5 },
          '100%': { transform: 'rotateY(0deg)', opacity: 1 },
        },
        inkSpread: {
          '0%': { transform: 'scale(0)', opacity: 0.8 },
          '100%': { transform: 'scale(2)', opacity: 0 },
        },
        timelineCrack: {
          '0%': { clipPath: 'inset(0 100% 0 0)' },
          '100%': { clipPath: 'inset(0 0 0 0)' },
        },
      },
    },
  },
  plugins: [],
}
