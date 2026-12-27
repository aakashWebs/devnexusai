---
name: frontend-development
description: Build or update UI components, state management, accessibility, and frontend-backend integration. Use when working on web views, HTML/CSS/JS, or client-side flows.
---

# Frontend Development

## Context to Read
- Existing frontend files, package manifests, and design specs.
- `knowledge/integrations/tooling-status.md` (note Playwright CLI availability).

## Steps
1. Reuse existing components, tokens, and layout patterns.
2. Preserve semantic HTML, keyboard navigation, and accessible labels.
3. Handle loading, empty, and error states explicitly.
4. Verify rendered behavior with the Antigravity `browser` subagent or available E2E tool.

## Check
- Build/lint checks pass (if configured).
- Visual and interactive states verified without console errors.
