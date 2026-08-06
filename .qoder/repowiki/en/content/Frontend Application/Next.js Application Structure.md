# Next.js Application Structure

<cite>
**Referenced Files in This Document**
- [page.tsx](file://frontend/app/page.tsx)
- [layout.tsx](file://frontend/app/layout.tsx)
- [next.config.mjs](file://frontend\next.config.mjs)
- [tsconfig.json](file://frontend\tsconfig.json)
- [package.json](file://frontend\package.json)
- [globals.css](file://frontend\app\globals.css)
- [ThemeToggle.tsx](file://frontend\components\ThemeToggle.tsx)
- [api.ts](file://frontend\lib\api.ts)
- [index.ts](file://frontend\types\index.ts)
- [tailwind.config.ts](file://frontend\tailwind.config.ts)
- [postcss.config.mjs](file://frontend\postcss.config.mjs)
- [.eslintrc.json](file://frontend\.eslintrc.json)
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
This document explains the Next.js 14.2.35 application structure for the SawtQari frontend. It focuses on the App Router implementation with page.tsx as the main dashboard component and layout.tsx for global layout configuration. It also covers file-based routing, metadata management, server-side rendering setup, TypeScript configuration (strict mode, path aliases, type checking), Next.js configuration (build output, environment variables, security headers), and performance considerations such as code splitting, image optimization, and font loading strategies. Practical examples are included for creating new pages, implementing layouts, and configuring the application.

## Project Structure
The frontend is a Next.js App Router project organized under the app directory. The root layout defines global HTML structure, metadata, and theme initialization. The home page performs a health check against the backend to demonstrate end-to-end connectivity. Tailwind CSS is used for styling, with design tokens defined via CSS variables and extended through Tailwind configuration.

```mermaid
graph TB
subgraph "Frontend"
A["app/layout.tsx"] --> B["app/globals.css"]
A --> C["components/ThemeToggle.tsx"]
D["app/page.tsx"] --> E["lib/api.ts"]
E --> F["types/index.ts"]
G["tailwind.config.ts"] --> B
H["postcss.config.mjs"] --> G
I[".eslintrc.json"] --> A
J["next.config.mjs"] --> K["package.json"]
end
```

**Diagram sources**
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)
- [index.ts:1-64](file://frontend/types/index.ts#L1-L64)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [postcss.config.mjs:1-10](file://frontend/postcss.config.mjs#L1-L10)
- [.eslintrc.json:1-4](file://frontend/.eslintrc.json#L1-L4)
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [package.json:1-29](file://frontend/package.json#L1-L29)

**Section sources**
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)
- [index.ts:1-64](file://frontend/types/index.ts#L1-L64)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [postcss.config.mjs:1-10](file://frontend/postcss.config.mjs#L1-L10)
- [.eslintrc.json:1-4](file://frontend/.eslintrc.json#L1-L4)
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [package.json:1-29](file://frontend/package.json#L1-L29)

## Core Components
- Root Layout (layout.tsx): Defines global metadata, injects a small script to apply dark/light theme before hydration, renders header navigation, and wraps children inside a semantic body.
- Home Page (page.tsx): Server component that fetches backend health status and renders status cards indicating API and database connectivity.
- Theme Toggle (ThemeToggle.tsx): Client component that toggles dark/light mode, persists preference to localStorage, and avoids hydration mismatch by deferring UI until mounted.
- API Client (api.ts): Centralized HTTP client with typed responses, error handling, and functions for health checks and future CRUD endpoints.
- Types (index.ts): Shared TypeScript interfaces aligned with backend schemas.

Key behaviors:
- File-based routing: Each route corresponds to a file under app; the root route is app/page.tsx.
- Metadata: Exported from layout.tsx using Next.js Metadata API.
- SSR: page.tsx is an async server component that calls the backend during render.

**Section sources**
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)
- [index.ts:1-64](file://frontend/types/index.ts#L1-L64)

## Architecture Overview
The frontend uses Next.js App Router with server components for data fetching and client components for interactivity. The home page performs a server-side health check to the backend API and displays results. Global styles and theming are applied at the root layout level.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant NextJS as "Next.js Server"
participant Page as "page.tsx"
participant API as "lib/api.ts"
participant Backend as "Backend /health"
Browser->>NextJS : GET "/"
NextJS->>Page : Render server component
Page->>API : getHealth()
API->>Backend : fetch("/health")
Backend-->>API : {status, database}
API-->>Page : HealthResponse
Page-->>NextJS : JSX with status cards
NextJS-->>Browser : HTML + minimal JS
```

**Diagram sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)

## Detailed Component Analysis

### Root Layout (layout.tsx)
Responsibilities:
- Declares global metadata (title, description).
- Injects a small inline script to set the theme class on <html> before hydration to avoid flash.
- Renders shared header with navigation links and the ThemeToggle component.
- Wraps page content in a main element with consistent spacing and max-width.

TypeScript and React patterns:
- Uses React.ReactNode for children typing.
- Leverages Next.js Metadata type for strongly-typed metadata.

```mermaid
flowchart TD
Start(["RootLayout render"]) --> Meta["Export metadata object"]
Meta --> Script["Inject inline theme script"]
Script --> Header["Render header with nav and ThemeToggle"]
Header --> Main["Render <main> with children"]
Main --> End(["Return HTML"])
```

**Diagram sources**
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)

**Section sources**
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)

### Home Page (page.tsx)
Responsibilities:
- Fetches health status from the backend during server-side rendering.
- Displays two status cards: API Backend and Database (PostgreSQL).
- Handles errors gracefully when the backend is unreachable.

Data flow:
- Calls getHealth() from lib/api.ts.
- Derives boolean flags for apiOk and dbOk based on response.
- Renders StatusCard components with appropriate labels and colors.

```mermaid
flowchart TD
Entry(["Home server component"]) --> CallAPI["Call getHealth()"]
CallAPI --> Success{"Fetch success?"}
Success --> |Yes| Compute["Compute apiOk and dbOk"]
Success --> |No| ErrorState["Set errorMessage"]
Compute --> Render["Render status cards"]
ErrorState --> Render
Render --> Exit(["Return JSX"])
```

**Diagram sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)

**Section sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)

### Theme Toggle (ThemeToggle.tsx)
Responsibilities:
- Client-only component to toggle between light and dark themes.
- Persists user preference in localStorage.
- Avoids hydration mismatch by returning a placeholder until mounted.

Behavior:
- Reads current theme from document.documentElement.classList.
- Toggles class and updates state accordingly.
- Provides accessible aria-label and title attributes.

```mermaid
classDiagram
class ThemeToggle {
+state theme : "light" | "dark"
+state mounted : boolean
+toggle() void
}
class SunIcon {
+render() SVG
}
class MoonIcon {
+render() SVG
}
ThemeToggle --> SunIcon : "renders when light"
ThemeToggle --> MoonIcon : "renders when dark"
```

**Diagram sources**
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)

**Section sources**
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)

### API Client (api.ts)
Responsibilities:
- Centralizes fetch requests with typed responses and error handling.
- Determines base URL based on runtime environment (server vs browser).
- Exposes functions for health checks and future endpoints.

Key features:
- ApiClientError carries status, code, and message.
- request helper handles non-JSON bodies and 204 responses.
- Environment-aware base URL selection ensures correct routing in Docker or local dev.

```mermaid
flowchart TD
Start(["request(path, init)"]) --> Base["Resolve apiBase()"]
Base --> Fetch["fetch(base + path, { cache: 'no-store', ...init })"]
Fetch --> Ok{"res.ok ?"}
Ok --> |No| ParseErr["Try parse JSON error"]
ParseErr --> Throw["Throw ApiClientError"]
Ok --> |Yes| Empty{"status === 204 ?"}
Empty --> |Yes| ReturnUndefined["return undefined"]
Empty --> |No| Json["await res.json()"]
Json --> Return["return typed result"]
```

**Diagram sources**
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)

**Section sources**
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)

### Types (index.ts)
Responsibilities:
- Defines shared TypeScript interfaces for API payloads and domain entities.
- Aligns frontend types with backend schema expectations.

Highlights:
- HealthResponse, Qari, Dataset, Paginated, UploadLog, ApiErrorBody.
- Enumerations via const arrays for categories and statuses.

**Section sources**
- [index.ts:1-64](file://frontend/types/index.ts#L1-L64)

## Dependency Analysis
The frontend has clear separation of concerns:
- UI components depend on Tailwind classes and CSS variables.
- Pages depend on the API client for data fetching.
- The API client depends on environment variables and shared types.

```mermaid
graph LR
Page["app/page.tsx"] --> API["lib/api.ts"]
API --> Types["types/index.ts"]
Layout["app/layout.tsx"] --> Theme["components/ThemeToggle.tsx"]
Layout --> Styles["app/globals.css"]
Styles --> Tailwind["tailwind.config.ts"]
Tailwind --> PostCSS["postcss.config.mjs"]
Lint[".eslintrc.json"] --> Layout
Config["next.config.mjs"] --> Package["package.json"]
```

**Diagram sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)
- [index.ts:1-64](file://frontend/types/index.ts#L1-L64)
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [postcss.config.mjs:1-10](file://frontend/postcss.config.mjs#L1-L10)
- [.eslintrc.json:1-4](file://frontend/.eslintrc.json#L1-L4)
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [package.json:1-29](file://frontend/package.json#L1-L29)

**Section sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)
- [index.ts:1-64](file://frontend/types/index.ts#L1-L64)
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [postcss.config.mjs:1-10](file://frontend/postcss.config.mjs#L1-L10)
- [.eslintrc.json:1-4](file://frontend/.eslintrc.json#L1-L4)
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [package.json:1-29](file://frontend/package.json#L1-L29)

## Performance Considerations
- Code Splitting: Next.js automatically splits code per route and component. Keep client components isolated where needed (e.g., ThemeToggle) to reduce server bundle size.
- Image Optimization: Use Next.js Image component for automatic optimization, lazy loading, and format selection. Configure preferred formats and sizes in next.config.mjs if needed.
- Font Loading Strategies: Define fonts in tailwind.config.ts and load via Google Fonts or self-hosted files. Use font-display: swap to prevent FOIT/FOUT.
- Build Output: next.config.mjs sets output to standalone for efficient containerization. Ensure dependencies are correctly included in the standalone build.
- Caching: The API client disables caching for fetch requests to ensure fresh data. Adjust cache policies per endpoint as needed.
- CSS and Tailwind: Tailwind purges unused styles in production. Keep content paths accurate to minimize CSS size.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Hydration Mismatch: Ensure client components like ThemeToggle defer rendering until mounted and avoid accessing window/document during initial render.
- Theme Flash: The inline script in layout.tsx applies the theme class before hydration to prevent color flashes.
- API Connectivity: Verify INTERNAL_API_URL (server) and NEXT_PUBLIC_API_URL (browser) are configured correctly. The API client falls back to localhost:8000 if not set.
- Type Errors: Confirm types/index.ts matches backend schema changes. Run TypeScript checks with strict mode enabled.
- Build Issues: Ensure next.config.mjs and postcss.config.mjs are valid. Validate Tailwind content paths include all relevant directories.

**Section sources**
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)
- [index.ts:1-64](file://frontend/types/index.ts#L1-L64)
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [postcss.config.mjs:1-10](file://frontend/postcss.config.mjs#L1-L10)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)

## Conclusion
The SawtQari frontend leverages Next.js 14.2.35 App Router for modern, scalable web development. The root layout centralizes metadata and theming, while the home page demonstrates server-side data fetching and error handling. TypeScript strict mode and path aliases improve developer experience and maintainability. Tailwind CSS with design tokens ensures consistent styling across light and dark modes. The API client abstracts network logic and aligns with backend schemas. Performance best practices such as code splitting, image optimization, and font loading strategies are recommended for production readiness.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Creating New Pages
- Create a new folder under app with a page.tsx file to define a new route.
- Use server components for data fetching and client components for interactivity.
- Add metadata exports if needed for SEO.

**Section sources**
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)

### Implementing Layouts
- Extend layout.tsx to wrap multiple pages with shared UI elements.
- Use nested layouts by adding layout.tsx within route folders.
- Maintain consistent metadata and theme behavior across layouts.

**Section sources**
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)

### Configuring the Application
- Update next.config.mjs for build optimizations and security headers.
- Set environment variables for API URLs and feature flags.
- Configure Tailwind and PostCSS for styling pipelines.

**Section sources**
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [postcss.config.mjs:1-10](file://frontend/postcss.config.mjs#L1-L10)

### TypeScript Configuration
- Strict mode is enabled for robust type checking.
- Path aliases (@/*) simplify imports.
- Include/exclude patterns control compilation scope.

**Section sources**
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)

### Next.js Configuration
- Standalone output optimizes deployment containers.
- Environment variables influence runtime behavior.
- Security headers can be added via next.config.mjs.

**Section sources**
- [next.config.mjs:1-7](file://frontend/next.config.mjs#L1-L7)
- [package.json:1-29](file://frontend/package.json#L1-L29)