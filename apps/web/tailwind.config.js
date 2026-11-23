/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Natively 5-Color Approved Palette
        burgundy: {
          DEFAULT: '#780000',
          dark: '#580000',
          light: '#960000',
        },
        primaryRed: {
          DEFAULT: '#C1121F',
          dark: '#A00F1A',
          light: '#D32F2F',
        },
        cream: {
          DEFAULT: '#FDF0D5',
          dark: '#F5DEB3',
          light: '#FFF9EE',
        },
        navy: {
          DEFAULT: '#003049',
          dark: '#001E2E',
          light: '#0A4A6E',
        },
        mutedBlue: {
          DEFAULT: '#669BBC',
          dark: '#4B7F9E',
          light: '#88B2CC',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
        devanagari: ['Noto Sans Devanagari', 'sans-serif'],
      },
      lineHeight: {
        devanagari: '1.55',
      },
    },
  },
  plugins: [],
}
