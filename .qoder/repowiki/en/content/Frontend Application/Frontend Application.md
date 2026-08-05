# Frontend Application

<cite>
**Referenced Files in This Document**
- [package.json](file://frontend/package.json)
- [layout.tsx](file://frontend/app/layout.tsx)
- [page.tsx](file://frontend/app/page.tsx)
- [ThemeToggle.tsx](file://frontend/components/ThemeToggle.tsx)
- [api.ts](file://frontend/lib/api.ts)
- [index.ts](file://frontend/types/index.ts)
- [globals.css](file://frontend/app/globals.css)
- [tailwind.config.ts](file://frontend/tailwind.config.ts)
- [next.config.mjs](file://frontend/next.config.mjs)
- [tsconfig.json](file://frontend/tsconfig.json)
- [README.md](file://README.md)
- [design.md](file://design.md)
- [api.md](file://api.md)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This document describes the SawtQari frontend application built with Next.js 14.2.35, React 18.3.1, TypeScript, and Tailwind CSS. It explains the page structure, routing via Next.js App Router, layout organization, reusable UI components (notably ThemeToggle for dark/light mode), API integration patterns using client-side fetch calls, state management approach, error handling, real-time status updates, responsive design, accessibility compliance, styling conventions, customization options, performance optimizations, and browser compatibility considerations.

The project is currently in an early phase focused on setup and foundation, demonstrating connectivity between the frontend, backend, and database through a health check endpoint.

**Section sources**
- [README.md:1-25](file://README.md#L1-L25)

## Project Structure
The frontend follows the Next.js App Router convention with a clear separation of concerns:
- app/: Root layout, global styles, and page-level components
- components/: Reusable UI components
- lib/: Client-side utilities such as API clients
- types/: Shared TypeScript interfaces
- Configuration files for Tailwind, PostCSS, ESLint, Prettier, and TypeScript

```mermaid
graph TB
A["app/layout.tsx"] --> B["components/ThemeToggle.tsx"]
A --> C["app/globals.css"]
D["app/page.tsx"] --> E["lib/api.ts"]
E --> F["types/index.ts"]
G["tailwind.config.ts"] --> C
H["next.config.mjs"] --> A
I["tsconfig.json"] --> A
J["package.json"] --> A
```

**Diagram sources**
- [layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [index.ts:1-7](file://frontend/types/index.ts#L1-L7)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [package.json:1-29](file://frontend/package.json#L1-L29)

**Section sources**
- [package.json:1-29](file://frontend/package.json#L1-L29)
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)

## Core Components
- Root Layout (app/layout.tsx): Defines metadata, injects a theme initialization script to prevent flash of wrong theme, renders header with branding and ThemeToggle, and wraps page content in a responsive main container.
- Home Page (app/page.tsx): Displays a welcome section and two status cards showing API and Database connectivity by calling the health endpoint. Includes local error handling and user-friendly messages.
- Theme Toggle (components/ThemeToggle.tsx): A client component that toggles dark/light mode, persists preference in localStorage, and provides accessible labels and icons.
- API Client (lib/api.ts): Provides a typed function to call the backend health endpoint with no-store caching and error throwing on non-ok responses.
- Types (types/index.ts): Centralized interface definitions for API responses to ensure type safety across the app.

Key implementation highlights:
- Hydration-safe theme initialization via inline script before hydration.
- Strict TypeScript usage with explicit interfaces.
- Minimal, accessible UI with semantic HTML and ARIA attributes.
- Responsive grid and spacing following design tokens.

**Section sources**
- [layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [index.ts:1-7](file://frontend/types/index.ts#L1-L7)

## Architecture Overview
The frontend architecture leverages Next.js App Router for file-based routing and server-side rendering where applicable. The root layout sets up global styles and theme behavior, while pages encapsulate route-specific logic. The API layer abstracts network calls and returns typed data.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant NextJS as "Next.js App Router"
participant Layout as "Root Layout"
participant Page as "Home Page"
participant API as "API Client"
participant Backend as "Backend /health"
Browser->>NextJS : Request "/"
NextJS->>Layout : Render Root Layout
Layout-->>Browser : HTML + Script (theme init)
NextJS->>Page : Render Home Page (SSR)
Page->>API : getHealth()
API->>Backend : GET /health
Backend-->>API : { status, database }
API-->>Page : HealthResponse
Page-->>Browser : Status Cards (OK/Offline)
```

**Diagram sources**
- [layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-13](file://frontend/lib/api.ts#L1-L13)

## Detailed Component Analysis

### Root Layout (app/layout.tsx)
Responsibilities:
- Define metadata (title, description).
- Inject a small script to apply the correct theme class before hydration to avoid visual flicker.
- Render a consistent header with branding and ThemeToggle.
- Provide a responsive main container for page content.

Design notes:
- Uses Tailwind utility classes for spacing, typography, and borders.
- Ensures language and direction attributes for Arabic text support.
- Applies suppressHydrationWarning to avoid hydration mismatches due to dynamic theme class.

Accessibility:
- Semantic HTML elements (html, head, body, header, main).
- Proper lang attributes for internationalization.

**Section sources**
- [layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)

### Home Page (app/page.tsx)
Responsibilities:
- Fetch health status from the backend during SSR.
- Display user-friendly status cards for API and Database connectivity.
- Handle errors gracefully when the backend is unreachable.

State and error handling:
- Local variables track health response and error messages.
- Try/catch around the API call ensures robustness.

Responsive design:
- Uses Tailwind grid to switch between single-column and multi-column layouts based on screen size.

**Section sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)

### Theme Toggle (components/ThemeToggle.tsx)
Responsibilities:
- Toggle between light and dark themes.
- Persist user preference in localStorage.
- Provide accessible button with appropriate aria-label and title.
- Avoid hydration mismatch by deferring UI until mounted.

Implementation details:
- Uses useState and useEffect to manage theme state and mount detection.
- Toggles the .dark class on documentElement to activate Tailwind’s dark mode strategy.
- Gracefully handles private browsing scenarios where localStorage may be unavailable.

Accessibility:
- Button includes aria-label and title for screen readers and tooltips.
- Icons are marked aria-hidden since they are decorative.

**Section sources**
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)

### API Client (lib/api.ts)
Responsibilities:
- Provide a typed function to call the backend health endpoint.
- Use environment variable for base URL to support Docker networking.
- Throw descriptive errors on non-ok responses.

Configuration:
- INTERNAL_API_URL or fallback to localhost for development.
- Cache control set to no-store to always fetch fresh status.

Type safety:
- Returns HealthResponse interface defined in types/index.ts.

**Section sources**
- [api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [index.ts:1-7](file://frontend/types/index.ts#L1-L7)

### Global Styles and Design Tokens (app/globals.css)
Responsibilities:
- Initialize Tailwind directives.
- Define CSS custom properties for light and dark modes.
- Apply base styles including font families and antialiasing.

Design system alignment:
- Colors follow the design tokens specified in design.md.
- Dark mode is activated via the .dark class strategy.

**Section sources**
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [design.md:1-156](file://design.md#L1-L156)

### Tailwind Configuration (tailwind.config.ts)
Responsibilities:
- Configure Tailwind to use CSS variables for colors and fonts.
- Enable dark mode via class strategy.
- Extend theme with custom colors, fonts, max-width, and shadows aligned with design tokens.

Customizations:
- Content paths include app and components directories.
- Font families include Latin and Arabic fonts as per design guidelines.

**Section sources**
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [design.md:120-156](file://design.md#L120-L156)

### TypeScript Configuration (tsconfig.json)
Responsibilities:
- Enable strict mode and modern ECMAScript features.
- Configure path aliases (@/*) for cleaner imports.
- Include Next.js plugin and incremental compilation.

Best practices:
- Isolates modules and uses bundler module resolution.
- Excludes node_modules and includes generated types.

**Section sources**
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)

### Next.js Configuration (next.config.mjs)
Responsibilities:
- Set output to standalone for optimized deployment.

Deployment implications:
- Produces a minimal build suitable for containerized environments.

**Section sources**
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)

### Package Dependencies (package.json)
Responsibilities:
- Define runtime dependencies (Next.js, React, ReactDOM).
- Include development dependencies for linting, formatting, and styling.
- Provide scripts for development, building, and starting the app.

Version alignment:
- Next.js 14.2.35, React 18.3.1, TypeScript 5.6.2, Tailwind CSS 3.4.13.

**Section sources**
- [package.json:1-29](file://frontend/package.json#L1-L29)

## Dependency Analysis
The frontend has a clear dependency hierarchy:
- Pages depend on the API client for data fetching.
- The API client depends on shared types for response shapes.
- The layout integrates the ThemeToggle component and global styles.
- Tailwind configuration extends the theme using CSS variables defined in globals.css.

```mermaid
graph LR
Page["app/page.tsx"] --> API["lib/api.ts"]
API --> Types["types/index.ts"]
Layout["app/layout.tsx"] --> ThemeToggle["components/ThemeToggle.tsx"]
Layout --> Globals["app/globals.css"]
Tailwind["tailwind.config.ts"] --> Globals
NextConfig["next.config.mjs"] --> Layout
TSConfig["tsconfig.json"] --> Layout
Package["package.json"] --> Layout
```

**Diagram sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [index.ts:1-7](file://frontend/types/index.ts#L1-L7)
- [layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [package.json:1-29](file://frontend/package.json#L1-L29)

**Section sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [index.ts:1-7](file://frontend/types/index.ts#L1-L7)
- [layout.tsx:1-44](file://frontend/app/layout.tsx#L1-L44)
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [package.json:1-29](file://frontend/package.json#L1-L29)

## Performance Considerations
- Server-side rendering: The home page fetches health status during SSR, reducing initial load time and improving SEO.
- No-store caching: Health checks bypass cache to ensure accurate status display.
- Standalone output: Next.js builds a minimal production bundle for efficient deployment.
- Hydration optimization: Inline theme script prevents flash of incorrect theme; deferred UI in ThemeToggle avoids layout shifts.
- Type safety: TypeScript reduces runtime errors and improves maintainability.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Backend unreachable: The home page displays an offline message when the health endpoint fails. Verify backend availability and network configuration.
- CORS or proxy issues: Ensure NEXT_PUBLIC_API_URL or INTERNAL_API_URL points to the correct backend address in your environment.
- Theme not persisting: In private browsing modes, localStorage may be blocked; the component handles this gracefully without errors.
- Hydration mismatch: Suppress hydration warnings are used intentionally; ensure theme script runs before hydration.

Error handling patterns:
- Try/catch blocks around API calls capture network errors.
- Non-ok HTTP responses throw descriptive errors for easier debugging.

Real-time status updates:
- Current implementation uses SSR to fetch status once. For real-time updates, consider polling or WebSocket integration in future phases.

**Section sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)

## Conclusion
The SawtQari frontend establishes a solid foundation with Next.js App Router, TypeScript, and Tailwind CSS. It demonstrates core patterns for layout organization, reusable components, API integration, and accessibility. Future enhancements can expand the API layer, add real-time updates, and implement additional features outlined in the project roadmap.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Integration Patterns
- Health check endpoint usage is demonstrated in the home page.
- Extend the API client with additional endpoints as per api.md specifications.
- Use typed interfaces for all responses to maintain consistency.

**Section sources**
- [api.md:1-159](file://api.md#L1-L159)
- [api.ts:1-13](file://frontend/lib/api.ts#L1-L13)
- [index.ts:1-7](file://frontend/types/index.ts#L1-L7)

### Styling Conventions and Customization
- Use Tailwind utility classes consistently across components.
- Customize colors and fonts via CSS variables and Tailwind config.
- Follow design tokens for accessibility and visual consistency.

**Section sources**
- [design.md:1-156](file://design.md#L1-L156)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)

### Browser Compatibility
- Modern browsers supported by Next.js and React 18.
- Polyfills not required for core features; rely on standard APIs like fetch and localStorage.
- Test in target environments to ensure consistent behavior.

[No sources needed since this section provides general guidance]