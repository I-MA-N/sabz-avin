---
name: conventional-commits
description: Enforce Conventional Commits 1.0 formatting and project scope rules when writing commit messages, staging commits, or preparing pull request titles. Use whenever the user asks to commit changes, generate a commit message, or review git commit formatting.
---

# Conventional Commits

Format all commit messages and squash-merge PR titles according to the Conventional Commits 1.0 specification, enforcing atomic scoping within this Django project.

## Commit Format

```text
<type>[optional (scope)][optional !]: <description>

[optional body]

[optional footer(s)]

```

## Allowed Types

- `feat`: New user-facing feature (`MINOR` bump)
- `fix`: Bug fix (`PATCH` bump)
- `refactor`: Code restructuring with no behavior change
- `perf`: Performance optimization
- `docs`: Documentation changes only
- `style`: Formatting, whitespace, or linting fixes with no logic change
- `test`: Adding or updating tests
- `build`: Build system, bundler, or dependency changes (`package.json`, lockfiles)
- `ci`: CI/CD pipeline configuration or workflow changes
- `chore`: Maintenance tasks that do not modify source or test files
- `revert`: Reverts a previous commit

## Project Scoping Rules

1. **Require a scope for app or area changes:** Always include the affected Django app, template area, or static area in parentheses (e.g., `feat(website):`, `fix(templates):`, `refactor(settings):`, `docs(skills):`).
2. **Use no scope for project-wide changes:** If you made general or wide changes, leave the scope blank (e.g., `chore:`, `build:`).
3. **Keep commits atomic:** Never bundle unrelated changes across multiple apps or areas into one commit. Split them into separate commits with distinct scopes so each change stays easy to review, test, and revert.

## Formatting Rules

- Use imperative, present-tense mood in the description (`add` instead of `added` or `adds`).
- Start the description with a lowercase letter and omit the trailing period.
- Keep the header line under 72 characters.
- For breaking changes (`MAJOR` bump), append `!` before the colon (e.g., `feat(api)!: remove v1 auth endpoint`) and include a `BREAKING CHANGE: <migration details>` footer.

## Workflow

1. Run `git status` and `git diff --cached` (or `git diff` if nothing is staged) to inspect the actual changes.
2. Verify that staged files belong to a single logical change and project scope (one app or area). If multiple unrelated scopes are mixed, split the staging or warn the user before committing.
3. Draft the commit message following the rules above and present it (or execute `git commit` if explicitly instructed).
