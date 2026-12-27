---
name: requirement-analysis
description: Analyze PRDs, FRDs, user stories, and acceptance criteria to detect ambiguities, gaps, and testable requirements. Use when planning a new feature or clarifying incomplete requirements.
---

# Requirement Analysis

## Context to Read
- Relevant files in `specs/PRD/`, `specs/FRD/`, `specs/user-stories/`, `specs/acceptance-criteria/`.
- Related `knowledge/business/` and `knowledge/project/` docs.

## Steps
1. List explicit functional and non-functional requirements.
2. Flag ambiguities, missing edge cases, and contradictions.
3. Produce minimal user stories and binary pass/fail acceptance criteria.
4. Separate assumptions from confirmed facts; ask user only if a decision cannot be inferred.

## Check
- Every requirement maps to at least one testable acceptance criterion.
- No unapproved scope creep added.
