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
        obsidian: {
          bg: 'var(--obsidian-bg-main)',
          sidebar: 'var(--obsidian-bg-sidebar)',
          header: 'var(--obsidian-bg-header)',
          surface: 'var(--obsidian-surface-primary)',
          'surface-2': 'var(--obsidian-surface-secondary)',
          elevated: 'var(--obsidian-surface-elevated)',
          hover: 'var(--obsidian-surface-hover)',
          border: 'var(--obsidian-border-primary)',
          'border-subtle': 'var(--obsidian-border-subtle)',
          text: 'var(--obsidian-text-primary)',
          'text-secondary': 'var(--obsidian-text-secondary)',
          muted: 'var(--obsidian-text-muted)',
          action: 'var(--obsidian-action-primary)',
          'action-text': 'var(--obsidian-action-primary-text)',
          success: 'var(--obsidian-success)',
          warning: 'var(--obsidian-warning)',
          error: 'var(--obsidian-error)',
          info: 'var(--obsidian-info)',
        },
        carbon: {
          950: 'var(--obsidian-bg-main)',
          900: 'var(--obsidian-surface-primary)',
          850: 'var(--obsidian-bg-sidebar)',
          800: 'var(--obsidian-surface-secondary)',
          750: 'var(--obsidian-surface-elevated)',
          700: 'var(--obsidian-border-subtle)',
          600: 'var(--obsidian-border-primary)',
          500: 'var(--obsidian-border-primary)',
          400: 'var(--obsidian-text-muted)',
          300: 'var(--obsidian-text-secondary)',
          200: 'var(--obsidian-text-secondary)',
          100: 'var(--obsidian-text-primary)',
          50: 'var(--obsidian-text-primary)',
        },
        slate: {
          750: 'var(--obsidian-surface-elevated)',
          850: 'var(--obsidian-surface-secondary)',
          900: 'var(--obsidian-surface-primary)',
          950: 'var(--obsidian-bg-main)',
        },
        lime: {
          300: 'var(--obsidian-text-primary)',
          400: 'var(--obsidian-action-primary)',
          500: 'var(--obsidian-text-secondary)',
          600: 'var(--obsidian-text-muted)',
          950: 'var(--obsidian-surface-elevated)',
        },
        emerald: {
          400: 'var(--obsidian-success)',
          500: 'var(--obsidian-success)',
          600: 'var(--obsidian-success)',
          950: 'var(--obsidian-surface-secondary)',
        },
      },
      fontFamily: {
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'Monaco', 'Consolas', 'monospace'],
      },
      boxShadow: {
        'panel': '0 4px 20px -2px rgba(0, 0, 0, 0.35), 0 0 0 1px var(--obsidian-border-subtle)',
        'obsidian': '0 1px 3px rgba(0, 0, 0, 0.2), 0 0 0 1px var(--obsidian-border-subtle)',
      },
      animation: {
        'fade-in': 'fadeIn 0.18s cubic-bezier(0.16, 1, 0.3, 1) forwards',
        'slide-in': 'slideInRight 0.22s cubic-bezier(0.16, 1, 0.3, 1) forwards',
        'pulse-subtle': 'pulseSubtle 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0', transform: 'translateY(3px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideInRight: {
          '0%': { transform: 'translateX(100%)' },
          '100%': { transform: 'translateX(0)' },
        },
        pulseSubtle: {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.6' },
        },
      },
    },
  },
  plugins: [],
};
