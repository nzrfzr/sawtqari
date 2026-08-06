# UI Components Library

<cite>
**Referenced Files in This Document**
- [ThemeToggle.tsx](file://frontend/components/ThemeToggle.tsx)
- [globals.css](file://frontend/app/globals.css)
- [tailwind.config.ts](file://frontend/tailwind.config.ts)
- [layout.tsx](file://frontend/app/layout.tsx)
- [page.tsx](file://frontend/app/page.tsx)
- [api.ts](file://frontend/lib/api.ts)
- [types/index.ts](file://frontend/types/index.ts)
- [package.json](file://frontend/package.json)
- [postcss.config.mjs](file://frontend/postcss.config.mjs)
- [next.config.mjs](file://frontend/next.config.mjs)
- [design.md](file://design.md)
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
This document provides comprehensive documentation for the UI components library in SawtQari’s frontend, with a focused deep dive on the ThemeToggle component. It explains how dark/light mode switching is implemented using React state management, how Tailwind CSS and custom CSS variables power the theme system, and how to build reusable, accessible, and responsive components aligned with the design system.

The project uses Next.js 14 with React 18, Tailwind CSS 3, PostCSS, and TypeScript. The ThemeToggle component toggles a “dark” class on the root element, persists user preference via localStorage, and renders appropriate icons for light/dark states while maintaining accessibility standards.

## Project Structure
The frontend follows a clean separation between application shell, global styles, configuration, and reusable components:
- Application shell and layout are defined under app/.
- Global styles and design tokens live in globals.css.
- Tailwind configuration defines color tokens, fonts, and extensions.
- Reusable UI components are placed under components/.
- API client and type definitions are organized under lib/ and types/.

```mermaid
graph TB
A["Next Root Layout<br/>app/layout.tsx"] --> B["Global Styles<br/>app/globals.css"]
A --> C["Theme Toggle Component<br/>components/ThemeToggle.tsx"]
D["Tailwind Config<br/>tailwind.config.ts"] --> B
E["PostCSS Config<br/>postcss.config.mjs"] --> D
F["API Client<br/>lib/api.ts"] --> G["Type Definitions<br/>types/index.ts"]
H["Home Page<br/>app/page.tsx"] --> F
```

**Diagram sources**
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [postcss.config.mjs:1-10](file://frontend/postcss.config.mjs#L1-L10)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)
- [types/index.ts:1-64](file://frontend/types/index.ts#L1-L64)
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)

**Section sources**
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)
- [postcss.config.mjs:1-10](file://frontend/postcss.config.mjs#L1-L10)
- [api.ts:1-125](file://frontend/lib/api.ts#L1-L125)
- [types/index.ts:1-64](file://frontend/types/index.ts#L1-L64)
- [page.tsx:1-63](file://frontend/app/page.tsx#L1-L63)

## Core Components
- ThemeToggle: A client-side component that manages theme state, toggles the “dark” class on the document root, and persists the selection to localStorage. It includes accessible labels and tooltips, and renders Sun/Moon SVG icons based on current theme.
- Layout integration: The root layout injects an inline script to apply the correct theme before hydration, preventing flash of incorrect colors.
- Design tokens: Tailwind config maps semantic color tokens to CSS variables defined in globals.css, enabling consistent theming across light and dark modes.

Key behaviors:
- State-driven rendering with useState for theme and mounted flags.
- Side effects via useEffect to initialize theme from DOM and localStorage.
- Accessibility attributes (aria-label, title) and keyboard-friendly button semantics.
- Graceful handling of private browsing where localStorage may be unavailable.

**Section sources**
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)
- [layout.tsx:11-27](file://frontend/app/layout.tsx#L11-L27)
- [globals.css:5-33](file://frontend/app/globals.css#L5-L33)
- [tailwind.config.ts:4-37](file://frontend/tailwind.config.ts#L4-L37)

## Architecture Overview
The theme architecture combines three layers:
- Runtime layer: React state and DOM manipulation toggle the “dark” class on <html>.
- Style layer: CSS variables define light/dark palettes; Tailwind utilities consume these variables through semantic tokens.
- Configuration layer: Tailwind config extends colors and fonts, mapping to CSS variables and setting darkMode to “class”.

```mermaid
sequenceDiagram
participant User as "User"
participant Button as "ThemeToggle Button"
participant State as "React State"
participant DOM as "Document Root"
participant Storage as "localStorage"
participant Styles as "CSS Variables + Tailwind"
User->>Button : Click
Button->>State : Update theme state
State->>DOM : Toggle 'dark' class
State->>Storage : Persist theme value
DOM-->>Styles : Apply .dark or : root variables
Styles-->>Button : Re-render with updated colors/icons
```

**Diagram sources**
- [ThemeToggle.tsx:17-26](file://frontend/components/ThemeToggle.tsx#L17-L26)
- [globals.css:6-28](file://frontend/app/globals.css#L6-L28)
- [tailwind.config.ts:4-23](file://frontend/tailwind.config.ts#L4-L23)

## Detailed Component Analysis

### ThemeToggle Component
ThemeToggle implements a robust theme switcher with clear state transitions and accessibility considerations.

```mermaid
flowchart TD
Start(["Component Mount"]) --> Init["Initialize mounted flag"]
Init --> Detect["Detect initial theme from DOM class"]
Detect --> RenderCheck{"Mounted?"}
RenderCheck --> |No| Placeholder["Render placeholder box"]
RenderCheck --> |Yes| RenderButton["Render button with icon"]
RenderButton --> Click{"Click handler"}
Click --> Toggle["Compute next theme"]
Toggle --> UpdateState["Update React state"]
UpdateState --> ToggleClass["Toggle 'dark' class on <html>"]
ToggleClass --> SavePref["Save theme to localStorage"]
SavePref --> ReRender["Re-render with new icon and styles"]
```

**Diagram sources**
- [ThemeToggle.tsx:12-31](file://frontend/components/ThemeToggle.tsx#L12-L31)
- [ThemeToggle.tsx:17-26](file://frontend/components/ThemeToggle.tsx#L17-L26)

Props and behavior:
- No external props; internal state drives behavior.
- Events: onClick toggles theme; aria-label and title provide accessible names.
- Customization options:
  - Iconography: Replace SunIcon/MoonIcon implementations.
  - Styling: Adjust className for size, spacing, hover states.
  - Persistence: Modify localStorage key or fallback strategy.

Accessibility:
- Semantic button element ensures keyboard navigation and screen reader support.
- aria-label updates dynamically based on current theme.
- Title attribute provides tooltip context.

Integration:
- Uses Tailwind utility classes for layout and color transitions.
- Relies on CSS variables for theme-aware colors and borders.

**Section sources**
- [ThemeToggle.tsx:1-82](file://frontend/components/ThemeToggle.tsx#L1-L82)

### CSS Architecture and Tailwind Configuration
The styling architecture centers around CSS variables and Tailwind token mapping:
- CSS variables define semantic tokens for backgrounds, text, borders, and primary colors.
- Tailwind config extends colors and fonts to reference these variables.
- Dark mode is enabled via class strategy, allowing runtime toggling.

```mermaid
classDiagram
class CSSVariables {
"+--bg-base"
"+--bg-surface"
"+--bg-muted"
"+--green-primary"
"+--green-primary-hover"
"+--green-soft"
"+--text-primary"
"+--text-secondary"
"+--border"
}
class TailwindConfig {
"+colors.base"
"+colors.surface"
"+colors.muted"
"+colors.primary.DEFAULT"
"+colors.primary.hover"
"+colors.primary.soft"
"+colors.text.primary"
"+colors.text.secondary"
"+colors.border"
"+fontFamily.sans"
"+fontFamily.arabic"
"+maxWidth.content"
"+boxShadow.card"
}
CSSVariables <.. TailwindConfig : "referenced by"
```

**Diagram sources**
- [globals.css:6-28](file://frontend/app/globals.css#L6-L28)
- [tailwind.config.ts:7-34](file://frontend/tailwind.config.ts#L7-L34)

Key points:
- darkMode set to “class” enables runtime toggling.
- Content paths include app and components directories for Tailwind scanning.
- Fonts and max-width are extended for consistent typography and layout.

**Section sources**
- [globals.css:1-33](file://frontend/app/globals.css#L1-L33)
- [tailwind.config.ts:1-40](file://frontend/tailwind.config.ts#L1-L40)

### Layout Integration and Hydration Strategy
The root layout ensures the correct theme is applied before hydration to avoid visual flicker:
- An inline script checks localStorage and prefers-color-scheme to set the “dark” class early.
- suppressHydrationWarning prevents hydration mismatches due to server/client differences.
- ThemeToggle is integrated into the header alongside navigation links.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Script as "Inline Theme Script"
participant DOM as "Document Root"
participant Layout as "Root Layout"
participant Toggle as "ThemeToggle"
Browser->>Script : Execute on head load
Script->>DOM : Add 'dark' if needed
Layout-->>DOM : Render with base classes
Toggle-->>DOM : Toggle 'dark' on click
```

**Diagram sources**
- [layout.tsx:11-27](file://frontend/app/layout.tsx#L11-L27)
- [layout.tsx:22-54](file://frontend/app/layout.tsx#L22-L54)
- [ThemeToggle.tsx:17-26](file://frontend/components/ThemeToggle.tsx#L17-L26)

**Section sources**
- [layout.tsx:1-55](file://frontend/app/layout.tsx#L1-L55)

### Example Usage Patterns
- Reusable components: Create small, single-purpose components like StatusCard for displaying status indicators with consistent styling.
- Responsive design: Use Tailwind’s responsive prefixes (e.g., sm:, md:) to adapt layouts across breakpoints.
- Accessibility: Always pair color-coded information with descriptive text and ensure proper ARIA attributes.

**Section sources**
- [page.tsx:45-62](file://frontend/app/page.tsx#L45-L62)

## Dependency Analysis
The frontend dependencies are minimal and well-scoped:
- React and ReactDOM for UI rendering.
- Next.js for framework features and SSR.
- Tailwind CSS and PostCSS for styling pipeline.
- TypeScript for type safety.

```mermaid
graph TB
Pkg["package.json"] --> Next["Next.js 14.2.35"]
Pkg --> React["React 18.3.1"]
Pkg --> Tailwind["Tailwind CSS 3.4.13"]
Pkg --> PostCSS["PostCSS 8.4.47"]
Pkg --> TS["TypeScript 5.6.2"]
```

**Diagram sources**
- [package.json:11-27](file://frontend/package.json#L11-L27)

**Section sources**
- [package.json:1-29](file://frontend/package.json#L1-L29)

## Performance Considerations
- Lazy loading: Defer non-critical scripts and components to reduce initial bundle size.
- Memoization: Use React.memo for pure components and useMemo/useCallback for expensive computations or event handlers.
- Hydration optimization: Inline theme script prevents flash of incorrect colors and reduces re-renders.
- Minimal re-renders: Keep state local and avoid unnecessary prop drilling.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Theme not persisting: Check browser privacy settings; localStorage may be blocked in private mode. The component catches errors and continues without persistence.
- Flash of incorrect theme: Ensure the inline script runs before hydration and that suppressHydrationWarning is set appropriately.
- Tailwind classes not applying: Verify content paths in tailwind.config.ts include all relevant directories.
- Accessibility warnings: Ensure aria-label and title attributes are present and descriptive.

**Section sources**
- [ThemeToggle.tsx:21-25](file://frontend/components/ThemeToggle.tsx#L21-L25)
- [layout.tsx:24](file://frontend/app/layout.tsx#L24)

## Conclusion
The ThemeToggle component exemplifies a clean, accessible, and performant approach to theme switching in a modern React application. By leveraging CSS variables, Tailwind CSS, and careful hydration strategies, it delivers a seamless user experience across light and dark modes. The design system ensures consistency and maintainability, while the modular architecture supports future enhancements and scalability.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Creating Reusable Components
- Define clear interfaces for props and events.
- Use semantic HTML elements for accessibility.
- Compose complex components from smaller, focused ones.

**Section sources**
- [page.tsx:45-62](file://frontend/app/page.tsx#L45-L62)

### Implementing Responsive Design Patterns
- Use Tailwind’s responsive prefixes to adapt layouts.
- Maintain consistent spacing and typography scales.
- Test across devices and screen sizes.

**Section sources**
- [tailwind.config.ts:24-33](file://frontend/tailwind.config.ts#L24-L33)

### Maintaining Accessibility Standards
- Provide descriptive aria-labels and titles.
- Ensure sufficient color contrast in both themes.
- Support keyboard navigation and screen readers.

**Section sources**
- [ThemeToggle.tsx:34-43](file://frontend/components/ThemeToggle.tsx#L34-L43)
- [design.md:124-128](file://design.md#L124-L128)