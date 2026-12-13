# FINARQ V2 — Obsidian Design System

## 1. Philosophy & Visual Identity
Obsidian is FINARQ's monochromatic financial intelligence design system. It uses layered charcoal tones in dark mode (default) and clean neutral surfaces in light mode, reserving color strictly for semantic status (`success`, `warning`, `error`) and financial sign polarity.

## 2. Color Tokens
### Dark Theme (Default)
| Token | CSS Variable | Hex |
|---|---|---|
| Main Background | `--obsidian-bg-main` | `#101112` |
| Sidebar Background | `--obsidian-bg-sidebar` | `#151618` |
| Header Background | `--obsidian-bg-header` | `#18191B` |
| Primary Surface | `--obsidian-surface-primary` | `#1C1D1F` |
| Secondary Surface | `--obsidian-surface-secondary` | `#242527` |
| Elevated Surface | `--obsidian-surface-elevated` | `#2B2D30` |
| Hover Surface | `--obsidian-surface-hover` | `#303236` |
| Primary Border | `--obsidian-border-primary` | `#353638` |
| Subtle Border | `--obsidian-border-subtle` | `#292B2E` |
| Primary Text | `--obsidian-text-primary` | `#F5F5F5` |
| Secondary Text | `--obsidian-text-secondary` | `#B5B7BA` |
| Muted Text | `--obsidian-text-muted` | `#85888D` |
| Primary Action | `--obsidian-action-primary` | `#E8E8E8` |
| Primary Action Text | `--obsidian-action-primary-text` | `#111111` |
| Verified Success | `--obsidian-success` | `#34D399` |
| Warning | `--obsidian-warning` | `#FBBF24` |
| Error | `--obsidian-error` | `#F87171` |
| Information | `--obsidian-info` | `#A1A1AA` |

### Light Theme
| Token | CSS Variable | Hex |
|---|---|---|
| Main Background | `--obsidian-bg-main` | `#F7F7F8` |
| Sidebar Background | `--obsidian-bg-sidebar` | `#EFEFF1` |
| Header Background | `--obsidian-bg-header` | `#FFFFFF` |
| Primary Surface | `--obsidian-surface-primary` | `#FFFFFF` |
| Secondary Surface | `--obsidian-surface-secondary` | `#F3F3F5` |
| Elevated Surface | `--obsidian-surface-elevated` | `#E8E8EB` |
| Primary Border | `--obsidian-border-primary` | `#DADCE0` |
| Primary Text | `--obsidian-text-primary` | `#171717` |
| Secondary Text | `--obsidian-text-secondary` | `#52525B` |
| Muted Text | `--obsidian-text-muted` | `#71717A` |
| Primary Action | `--obsidian-action-primary` | `#18181B` |
| Primary Action Text | `--obsidian-action-primary-text` | `#FFFFFF` |
| Verified Success | `--obsidian-success` | `#047857` |
| Warning | `--obsidian-warning` | `#B45309` |
| Error | `--obsidian-error` | `#B91C1C` |

## 3. Typography
- **UI & Prose**: `Inter` (`--font-sans`)
- **Financial Numbers, Citations, IDs, Code**: `JetBrains Mono` (`--font-mono`) with `font-variant-numeric: tabular-nums lining-nums` (`.font-mono-num`, `.accounting-cell`).
