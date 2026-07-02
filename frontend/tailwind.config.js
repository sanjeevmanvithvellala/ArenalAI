/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        darkBg: '#090d16',
        darkCard: 'rgba(21, 28, 47, 0.7)',
        accentCyan: '#06b6d4',
        accentGold: '#f59e0b',
        accentGreen: '#10b981',
        accentRose: '#f43f5e'
      },
      backgroundImage: {
        'glass-gradient': 'linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(255, 255, 255, 0.01) 100%)'
      }
    },
  },
  plugins: [],
}
