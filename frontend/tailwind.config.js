/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Primary - Cyan
        'primary': '#c3f5ff',
        'primary-container': '#00e5ff',
        'primary-fixed': '#9cf0ff',
        'primary-fixed-dim': '#00daf3',
        'on-primary': '#00363d',
        'on-primary-container': '#00626e',
        'on-primary-fixed': '#001f24',
        'on-primary-fixed-variant': '#004f58',

        // Secondary - Blue
        'secondary': '#b0c6ff',
        'secondary-container': '#0068ed',
        'secondary-fixed': '#d9e2ff',
        'secondary-fixed-dim': '#b0c6ff',
        'on-secondary': '#002d6e',
        'on-secondary-container': '#f2f3ff',
        'on-secondary-fixed': '#001945',
        'on-secondary-fixed-variant': '#00429b',

        // Tertiary - Green
        'tertiary': '#b1ffb5',
        'tertiary-container': '#49ed72',
        'tertiary-fixed': '#69ff87',
        'tertiary-fixed-dim': '#3ce36a',
        'on-tertiary': '#003912',
        'on-tertiary-container': '#006727',
        'on-tertiary-fixed': '#002108',
        'on-tertiary-fixed-variant': '#00531e',

        // Error
        'error': '#ffb4ab',
        'error-container': '#93000a',
        'on-error': '#690005',
        'on-error-container': '#ffdad6',

        // Surface & Background
        'background': '#131315',
        'surface': '#131315',
        'surface-dim': '#131315',
        'surface-bright': '#39393b',
        'surface-container-lowest': '#0e0e10',
        'surface-container-low': '#1c1b1d',
        'surface-container': '#201f21',
        'surface-container-high': '#2a2a2c',
        'surface-container-highest': '#353437',
        'surface-variant': '#353437',
        'surface-tint': '#00daf3',

        // On Surface
        'on-surface': '#e5e1e4',
        'on-surface-variant': '#bac9cc',
        'on-background': '#e5e1e4',

        // Outline
        'outline': '#849396',
        'outline-variant': '#3b494c',

        // Inverse
        'inverse-surface': '#e5e1e4',
        'inverse-on-surface': '#313032',
        'inverse-primary': '#006875',
      },
      fontFamily: {
        'headline': ['Inter', 'sans-serif'],
        'body': ['Inter', 'sans-serif'],
        'label': ['Inter', 'sans-serif'],
        'data': ['JetBrains Mono', 'monospace'],
      },
      fontSize: {
        'display-lg': ['48px', { lineHeight: '56px', letterSpacing: '-0.02em', fontWeight: '700' }],
        'headline-md': ['24px', { lineHeight: '32px', letterSpacing: '-0.01em', fontWeight: '600' }],
        'body-md': ['16px', { lineHeight: '24px', fontWeight: '400' }],
        'label-caps': ['11px', { lineHeight: '16px', letterSpacing: '0.08em', fontWeight: '700' }],
        'data-lg': ['20px', { lineHeight: '28px', fontWeight: '500' }],
        'data-sm': ['13px', { lineHeight: '18px', letterSpacing: '0.02em', fontWeight: '400' }],
      },
      spacing: {
        'gutter': '16px',
        'margin-mobile': '16px',
        'margin-desktop': '24px',
        'panel-sidebar': '320px',
        'panel-inspector': '400px',
      },
      borderRadius: {
        DEFAULT: '0.125rem',
        'lg': '0.25rem',
        'xl': '0.5rem',
        'full': '0.75rem',
      },
      backdropBlur: {
        'glass': '20px',
      },
    },
  },
  plugins: [],
}
