/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eef9f8',
          100: '#d7f0ed',
          200: '#b0e1dc',
          300: '#82ccc7',
          400: '#4fb0ac',
          500: '#278f8d',
          600: '#1f7272',
          700: '#1d5b5d',
          800: '#1d494b',
          900: '#1b3d3f',
        },
      },
      fontFamily: {
        sans: ['Manrope', 'Segoe UI', 'sans-serif'],
      },
      boxShadow: {
        soft: '0 10px 35px -15px rgba(20, 53, 71, 0.35)',
      },
    },
  },
  plugins: [],
}
