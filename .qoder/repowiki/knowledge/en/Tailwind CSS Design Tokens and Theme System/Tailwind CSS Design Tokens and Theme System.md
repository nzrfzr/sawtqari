---
kind: frontend_style
name: Tailwind CSS Design Tokens and Theme System
category: frontend_style
scope:
    - '**'
source_files:
    - frontend/tailwind.config.ts
    - frontend/app/globals.css
    - frontend/components/ThemeToggle.tsx
    - frontend/app/layout.tsx
    - frontend/package.json
---

The frontend uses Tailwind CSS v3.4 with a design-token-driven theming approach built on CSS custom properties, integrated into a Next.js 14 application.

**System and tools**: Tailwind CSS is the styling engine, configured via `tailwind.config.ts` with PostCSS and Autoprefixer. The project uses Next.js App Router (`app/` directory) with TypeScript. Styling is scoped to `./app/**/*.{ts,tsx}` and `./components/**/*.{ts,tsx}`.

**Design tokens**: All colors, fonts, spacing, and visual constants are defined as CSS variables in `app/globals.css` under `:root` (light mode) and `.dark` (dark mode). Token names follow a semantic prefix pattern: `--bg-*` for backgrounds, `--green-*` for brand accents, `--text-*` for typography, and `--border` for borders. These variables are consumed by Tailwind through the `colors` extension mapping (e.g., `primary.DEFAULT` → `var(--green-primary)`), so components use utility classes like `bg-base`, `text-text-primary`, `hover:bg-muted` rather than raw color values.

**Typography**: Two font families are registered — `sans` (Plus Jakarta Sans, Inter, sans-serif) for general UI text and `arabic` (Noto Naskh Arabic, Amiri, serif) for Arabic content, applied via `font-sans` and `font-arabic` utilities.

**Dark/light theme**: Dark mode is enabled via `darkMode: "class"` in Tailwind config. The root layout injects an inline script that reads `localStorage("theme")` and respects `prefers-color-scheme` before hydration to prevent flash-of-wrong-theme. The `ThemeToggle` component toggles the `.dark` class on `<html>` and persists the choice in localStorage. A mounted guard prevents layout shift during client-side hydration.

**Layout conventions**: Global body styles apply `bg-base text-text-primary antialiased`. Content is constrained with a custom `maxWidth.content` token set to `1200px`, used consistently via `mx-auto max-w-content px-6` in the root layout's header and main sections.

**Component styling**: Components are styled exclusively with Tailwind utility classes; no additional CSS files exist per component. Icons are inline SVGs using `stroke="currentColor"` so they inherit text color tokens automatically.