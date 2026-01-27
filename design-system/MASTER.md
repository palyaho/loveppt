# LovePPT Design System
## Glassmorphism + Soft UI Hybrid

> **Style Philosophy:** Frosted glass elegance meets accessibility-focused soft design.
> Combines the premium, layered feel of glassmorphism with the improved contrast and softer shadows of Soft UI Evolution.

---

## Quick Reference

| Attribute | Value |
|-----------|-------|
| **Style** | Glassmorphism + Soft UI Hybrid |
| **Mood** | Premium, Modern, Friendly, Professional |
| **Performance** | Good (GPU-accelerated blur) |
| **Accessibility** | WCAG AA (improved from pure glassmorphism) |

---

## 1. Color System

### 1.1 Primary Palette (Creative Theme - Default)

| Role | Hex | RGB | Tailwind | Usage |
|------|-----|-----|----------|-------|
| **Primary** | `#EC4899` | `236, 72, 153` | `pink-500` | Buttons, links, accents |
| **Primary Dark** | `#DB2777` | `219, 39, 119` | `pink-600` | Hover states |
| **Primary Light** | `#FDF2F8` | `253, 242, 248` | `pink-50` | Backgrounds |
| **Secondary** | `#8B5CF6` | `139, 92, 246` | `violet-500` | Secondary actions |
| **Accent** | `#06B6D4` | `6, 182, 212` | `cyan-500` | Highlights, badges |

### 1.2 Alternative Palette (Professional Theme)

| Role | Hex | RGB | Tailwind | Usage |
|------|-----|-----|----------|-------|
| **Primary** | `#3B82F6` | `59, 130, 246` | `blue-500` | Buttons, links |
| **Primary Dark** | `#2563EB` | `37, 99, 235` | `blue-600` | Hover states |
| **Primary Light** | `#EFF6FF` | `239, 246, 255` | `blue-50` | Backgrounds |
| **Secondary** | `#1D4ED8` | `29, 78, 216` | `blue-700` | Secondary actions |
| **Accent** | `#F97316` | `249, 115, 22` | `orange-500` | CTA highlights |

### 1.3 Neutral Palette (Both Themes)

| Role | Hex | Tailwind | Usage |
|------|-----|----------|-------|
| **Background** | `#F8FAFC` | `slate-50` | Page background |
| **Surface** | `#FFFFFF` | `white` | Cards, modals |
| **Border** | `#E2E8F0` | `slate-200` | Dividers, borders |
| **Border Light** | `#F1F5F9` | `slate-100` | Subtle dividers |
| **Text Primary** | `#0F172A` | `slate-900` | Headings |
| **Text Secondary** | `#475569` | `slate-600` | Body text |
| **Text Muted** | `#94A3B8` | `slate-400` | Placeholders, hints |

### 1.4 Semantic Colors

| Role | Hex | Tailwind | Usage |
|------|-----|----------|-------|
| **Success** | `#10B981` | `emerald-500` | Success states |
| **Warning** | `#F59E0B` | `amber-500` | Warning states |
| **Error** | `#EF4444` | `red-500` | Error states |
| **Info** | `#3B82F6` | `blue-500` | Info states |

### 1.5 Gradient Definitions

```css
/* Primary Gradient (Creative) */
--gradient-primary: linear-gradient(135deg, #EC4899 0%, #8B5CF6 100%);

/* Primary Gradient (Professional) */
--gradient-primary-pro: linear-gradient(135deg, #3B82F6 0%, #1D4ED8 100%);

/* Accent Gradient */
--gradient-accent: linear-gradient(135deg, #8B5CF6 0%, #06B6D4 100%);

/* Hero Background Gradient */
--gradient-hero: linear-gradient(135deg, #FDF2F8 0%, #EDE9FE 50%, #ECFEFF 100%);

/* Text Gradient */
--gradient-text: linear-gradient(135deg, #EC4899 0%, #8B5CF6 50%, #06B6D4 100%);
```

---

## 2. Typography

### 2.1 Font Stack

| Role | Font | Fallback |
|------|------|----------|
| **Primary** | DM Sans | system-ui, sans-serif |
| **Alternative** | Plus Jakarta Sans | system-ui, sans-serif |
| **Monospace** | JetBrains Mono | ui-monospace, monospace |

**Google Fonts Import:**
```css
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600;9..40,700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
```

### 2.2 Type Scale

| Element | Size | Weight | Line Height | Letter Spacing |
|---------|------|--------|-------------|----------------|
| **H1** | `3rem` (48px) | 700 | 1.2 | -0.02em |
| **H2** | `2.25rem` (36px) | 700 | 1.3 | -0.01em |
| **H3** | `1.5rem` (24px) | 600 | 1.4 | 0 |
| **H4** | `1.25rem` (20px) | 600 | 1.4 | 0 |
| **Body** | `1rem` (16px) | 400 | 1.6 | 0 |
| **Body SM** | `0.875rem` (14px) | 400 | 1.5 | 0 |
| **Caption** | `0.75rem` (12px) | 500 | 1.4 | 0.01em |

### 2.3 Tailwind Classes

```html
<!-- Headings -->
<h1 class="text-4xl sm:text-5xl font-bold tracking-tight">
<h2 class="text-2xl sm:text-3xl font-bold">
<h3 class="text-xl sm:text-2xl font-semibold">

<!-- Body -->
<p class="text-base text-slate-600 leading-relaxed">
<p class="text-sm text-slate-500">
<span class="text-xs font-medium text-slate-400">
```

---

## 3. Glassmorphism + Soft UI Components

### 3.1 Glass Card (Core Component)

```css
.glass {
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 1.5rem; /* 24px */
}

/* Soft shadow enhancement (Soft UI influence) */
.glass-soft {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.4);
  box-shadow:
    0 4px 6px -1px rgba(0, 0, 0, 0.05),
    0 2px 4px -2px rgba(0, 0, 0, 0.05),
    inset 0 1px 0 rgba(255, 255, 255, 0.6);
  border-radius: 1.5rem;
}
```

**Tailwind Implementation:**
```html
<!-- Standard Glass -->
<div class="bg-white/80 backdrop-blur-xl border border-white/30 rounded-3xl">

<!-- Soft Glass (Enhanced) -->
<div class="bg-white/85 backdrop-blur-2xl border border-white/40 rounded-3xl shadow-lg shadow-slate-200/50">
```

### 3.2 Buttons

```css
/* Primary Button - Gradient */
.btn-primary {
  background: var(--gradient-primary);
  color: white;
  padding: 0.75rem 1.5rem;
  border-radius: 0.75rem;
  font-weight: 600;
  font-size: 0.875rem;
  transition: all 300ms cubic-bezier(0.4, 0, 0.2, 1);
  cursor: pointer;
  position: relative;
  overflow: hidden;
}

.btn-primary:hover {
  box-shadow: 0 10px 25px -5px rgba(236, 72, 153, 0.4);
  transform: translateY(-1px);
}

/* Secondary Button - Outline */
.btn-secondary {
  background: white;
  color: #475569;
  padding: 0.75rem 1.5rem;
  border: 2px solid #E2E8F0;
  border-radius: 0.75rem;
  font-weight: 500;
  transition: all 200ms ease;
  cursor: pointer;
}

.btn-secondary:hover {
  border-color: #CBD5E1;
  background: #F8FAFC;
}

/* Ghost Button */
.btn-ghost {
  background: transparent;
  color: #64748B;
  padding: 0.5rem 1rem;
  border-radius: 0.75rem;
  font-weight: 500;
  transition: all 200ms ease;
  cursor: pointer;
}

.btn-ghost:hover {
  background: #F1F5F9;
  color: #334155;
}
```

**Tailwind Implementation:**
```html
<!-- Primary -->
<button class="px-6 py-3 text-white font-semibold rounded-xl gradient-primary hover:shadow-xl hover:shadow-primary-500/30 transition-all duration-300 cursor-pointer">

<!-- Secondary -->
<button class="px-6 py-3 text-slate-700 font-medium bg-white border-2 border-slate-200 hover:border-slate-300 hover:bg-slate-50 rounded-xl transition-all cursor-pointer">

<!-- Ghost -->
<button class="px-4 py-2 text-slate-500 hover:text-slate-700 hover:bg-slate-100 rounded-xl transition-colors cursor-pointer">
```

### 3.3 Input Fields

```css
.input {
  width: 100%;
  padding: 0.75rem 1rem;
  background: white;
  border: 2px solid #E2E8F0;
  border-radius: 0.75rem;
  font-size: 1rem;
  color: #0F172A;
  transition: all 200ms ease;
}

.input::placeholder {
  color: #94A3B8;
}

.input:focus {
  outline: none;
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(236, 72, 153, 0.1);
}

/* Soft UI Input Variant */
.input-soft {
  background: #F8FAFC;
  border: 1px solid transparent;
  box-shadow:
    inset 2px 2px 4px rgba(0, 0, 0, 0.05),
    inset -2px -2px 4px rgba(255, 255, 255, 0.8);
}

.input-soft:focus {
  background: white;
  border-color: var(--color-primary);
}
```

**Tailwind Implementation:**
```html
<!-- Standard Input -->
<input class="w-full px-4 py-3 bg-white border-2 border-slate-200 rounded-xl text-slate-900 placeholder-slate-400 focus:border-primary-500 focus:ring-0 transition-all" />

<!-- Textarea -->
<textarea class="w-full px-4 py-3 bg-white border-2 border-slate-200 rounded-xl text-slate-900 placeholder-slate-400 focus:border-primary-500 resize-none transition-all"></textarea>
```

### 3.4 Cards

```html
<!-- Feature Card -->
<div class="bg-white border border-slate-200 rounded-2xl p-6 hover:border-primary-300 hover:shadow-lg hover:shadow-primary-500/10 transition-all duration-300 cursor-pointer">
  <div class="w-12 h-12 rounded-xl gradient-primary flex items-center justify-center mb-4">
    <!-- SVG Icon -->
  </div>
  <h3 class="font-semibold text-slate-900 mb-2">Card Title</h3>
  <p class="text-sm text-slate-600">Card description text.</p>
</div>

<!-- Glass Card -->
<div class="glass rounded-3xl shadow-xl shadow-slate-200/50 overflow-hidden">
  <div class="gradient-primary px-6 py-5">
    <h2 class="text-xl font-bold text-white">Header</h2>
  </div>
  <div class="p-6">
    <!-- Content -->
  </div>
</div>

<!-- Selection Card (Radio/Checkbox) -->
<label class="cursor-pointer group">
  <input type="radio" class="sr-only peer">
  <div class="p-4 rounded-2xl border-2 peer-checked:border-primary-500 peer-checked:bg-primary-50 border-slate-200 hover:border-slate-300 transition-all duration-200">
    <!-- Content -->
  </div>
</label>
```

### 3.5 Modal / Dialog

```html
<!-- Modal Backdrop -->
<div class="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-sm">

  <!-- Modal Container -->
  <div class="flex items-center justify-center min-h-screen p-4">

    <!-- Modal Content -->
    <div class="relative bg-white/90 backdrop-blur-xl rounded-2xl shadow-2xl w-full max-w-md p-6">

      <!-- Close Button -->
      <button class="absolute top-4 right-4 p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-xl transition-colors cursor-pointer">
        <!-- X Icon -->
      </button>

      <!-- Modal Body -->
      <div class="text-center">
        <!-- Content -->
      </div>
    </div>
  </div>
</div>
```

---

## 4. Shadows & Depth

### 4.1 Shadow Scale (Soft UI Influence)

| Level | CSS | Tailwind | Usage |
|-------|-----|----------|-------|
| **xs** | `0 1px 2px rgba(0,0,0,0.04)` | `shadow-sm` | Subtle lift |
| **sm** | `0 2px 4px rgba(0,0,0,0.06)` | `shadow` | Default cards |
| **md** | `0 4px 6px -1px rgba(0,0,0,0.08)` | `shadow-md` | Elevated cards |
| **lg** | `0 10px 15px -3px rgba(0,0,0,0.08)` | `shadow-lg` | Modals, dropdowns |
| **xl** | `0 20px 25px -5px rgba(0,0,0,0.1)` | `shadow-xl` | Hero elements |
| **glow** | `0 10px 25px -5px var(--glow-color)` | `shadow-primary-500/30` | CTA buttons |

### 4.2 Colored Shadows (Brand)

```css
/* Pink Glow */
box-shadow: 0 10px 25px -5px rgba(236, 72, 153, 0.3);

/* Violet Glow */
box-shadow: 0 10px 25px -5px rgba(139, 92, 246, 0.3);

/* Blue Glow */
box-shadow: 0 10px 25px -5px rgba(59, 130, 246, 0.3);
```

**Tailwind:**
```html
<button class="shadow-lg shadow-pink-500/30">
<button class="shadow-lg shadow-violet-500/30">
<button class="shadow-lg shadow-blue-500/30">
```

---

## 5. Spacing & Layout

### 5.1 Spacing Scale

| Token | Value | Tailwind | Usage |
|-------|-------|----------|-------|
| `4px` | 0.25rem | `1` | Icon gaps |
| `8px` | 0.5rem | `2` | Tight spacing |
| `12px` | 0.75rem | `3` | Input padding |
| `16px` | 1rem | `4` | Standard gap |
| `20px` | 1.25rem | `5` | Card padding |
| `24px` | 1.5rem | `6` | Section gap |
| `32px` | 2rem | `8` | Large gap |
| `48px` | 3rem | `12` | Section margin |
| `64px` | 4rem | `16` | Hero padding |

### 5.2 Border Radius Scale

| Token | Value | Tailwind | Usage |
|-------|-------|----------|-------|
| `4px` | 0.25rem | `rounded` | Small elements |
| `8px` | 0.5rem | `rounded-lg` | Buttons |
| `12px` | 0.75rem | `rounded-xl` | Inputs, small cards |
| `16px` | 1rem | `rounded-2xl` | Cards |
| `24px` | 1.5rem | `rounded-3xl` | Large cards, modals |
| `9999px` | full | `rounded-full` | Pills, avatars |

### 5.3 Container Max Widths

```html
<div class="max-w-sm">   <!-- 384px - Small forms -->
<div class="max-w-md">   <!-- 448px - Modals -->
<div class="max-w-lg">   <!-- 512px - Medium content -->
<div class="max-w-xl">   <!-- 576px - Forms -->
<div class="max-w-2xl">  <!-- 672px - Content -->
<div class="max-w-3xl">  <!-- 768px - Article width -->
<div class="max-w-4xl">  <!-- 896px - Wide content -->
<div class="max-w-6xl">  <!-- 1152px - Page sections -->
<div class="max-w-7xl">  <!-- 1280px - Full width -->
```

---

## 6. Animation & Motion

### 6.1 Timing Functions

| Name | Value | Usage |
|------|-------|-------|
| **ease** | `cubic-bezier(0.4, 0, 0.2, 1)` | Default transitions |
| **ease-in** | `cubic-bezier(0.4, 0, 1, 1)` | Exit animations |
| **ease-out** | `cubic-bezier(0, 0, 0.2, 1)` | Enter animations |
| **bounce** | `cubic-bezier(0.68, -0.55, 0.265, 1.55)` | Playful interactions |

### 6.2 Duration Scale

| Duration | Usage |
|----------|-------|
| `150ms` | Micro-interactions (hover states) |
| `200ms` | Standard transitions |
| `300ms` | Modal/dropdown animations |
| `500ms` | Page transitions |

### 6.3 Keyframe Animations

```css
/* Float */
@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}

/* Glow Pulse */
@keyframes glow {
  0% { box-shadow: 0 0 20px var(--glow-color); }
  100% { box-shadow: 0 0 30px var(--glow-color); }
}

/* Shimmer (Loading) */
@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

/* Subtle Bounce */
@keyframes bounceSubtle {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); }
}
```

### 6.4 Reduced Motion

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## 7. Icons

### 7.1 Allowed Icon Sources

| Priority | Library | CDN/Package |
|----------|---------|-------------|
| 1 | Heroicons | `@heroicons/react` or inline SVG |
| 2 | Lucide | `lucide-react` |
| 3 | Simple Icons | Brand logos only |

### 7.2 Icon Sizing

| Size | Tailwind | Usage |
|------|----------|-------|
| `16px` | `w-4 h-4` | Inline icons |
| `20px` | `w-5 h-5` | Button icons |
| `24px` | `w-6 h-6` | Standard icons |
| `32px` | `w-8 h-8` | Feature icons |
| `48px` | `w-12 h-12` | Hero icons |

### 7.3 Icon Button Pattern

```html
<button class="p-2 text-slate-400 hover:text-slate-600 hover:bg-slate-100 rounded-xl transition-colors cursor-pointer" aria-label="Close">
  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="..."/>
  </svg>
</button>
```

---

## 8. Z-Index Scale

| Level | Value | Usage |
|-------|-------|-------|
| **base** | `0` | Default |
| **dropdown** | `10` | Dropdowns, tooltips |
| **sticky** | `20` | Sticky headers |
| **fixed** | `30` | Fixed elements |
| **modal-backdrop** | `40` | Modal overlays |
| **modal** | `50` | Modal content |
| **toast** | `60` | Notifications |
| **tooltip** | `70` | Tooltips on modals |

---

## 9. Anti-Patterns (DO NOT USE)

| Pattern | Issue | Instead |
|---------|-------|---------|
| Emojis as icons | Inconsistent, unprofessional | SVG icons (Heroicons) |
| `scale` on hover for cards | Layout shift | `translateY(-4px)` + shadow |
| Low opacity glass in light mode | Poor contrast | `bg-white/80` minimum |
| Instant state changes | Feels broken | 150-300ms transitions |
| Missing `cursor-pointer` | No affordance | Always add to clickables |
| Dark mode by default | Uncommon expectation | Light mode default |
| Excessive blur (>20px) | Performance hit | 12-16px blur |

---

## 10. Pre-Delivery Checklist

### Visual Quality
- [ ] No emojis used as icons (use SVG)
- [ ] All icons from Heroicons/Lucide
- [ ] Hover states don't cause layout shift
- [ ] Glass elements have sufficient opacity (80%+)

### Interaction
- [ ] All clickable elements have `cursor-pointer`
- [ ] Hover states provide visual feedback
- [ ] Transitions are 150-300ms
- [ ] Focus states visible for keyboard nav

### Accessibility
- [ ] Text contrast 4.5:1 minimum
- [ ] Form inputs have labels
- [ ] Images have alt text
- [ ] `prefers-reduced-motion` respected

### Responsive
- [ ] Works at 375px (mobile)
- [ ] Works at 768px (tablet)
- [ ] Works at 1024px (laptop)
- [ ] Works at 1440px (desktop)
- [ ] No horizontal scroll

### Performance
- [ ] Backdrop blur limited to necessary elements
- [ ] Images optimized (WebP, lazy loading)
- [ ] Animations respect reduced motion

---

## 11. CSS Variables Reference

```css
:root {
  /* Colors - Creative Theme */
  --color-primary: #EC4899;
  --color-primary-dark: #DB2777;
  --color-primary-light: #FDF2F8;
  --color-secondary: #8B5CF6;
  --color-accent: #06B6D4;

  /* Gradients */
  --gradient-primary: linear-gradient(135deg, #EC4899 0%, #8B5CF6 100%);
  --gradient-accent: linear-gradient(135deg, #8B5CF6 0%, #06B6D4 100%);
  --gradient-hero: linear-gradient(135deg, #FDF2F8 0%, #EDE9FE 50%, #ECFEFF 100%);
  --gradient-text: linear-gradient(135deg, #EC4899 0%, #8B5CF6 50%, #06B6D4 100%);

  /* Effects */
  --glow-color: rgba(236, 72, 153, 0.4);
  --shadow-color: rgba(236, 72, 153, 0.25);

  /* Glass */
  --glass-bg: rgba(255, 255, 255, 0.8);
  --glass-border: rgba(255, 255, 255, 0.3);
  --glass-blur: 12px;

  /* Neutrals */
  --color-background: #F8FAFC;
  --color-surface: #FFFFFF;
  --color-border: #E2E8F0;
  --color-text: #0F172A;
  --color-text-secondary: #475569;
  --color-text-muted: #94A3B8;
}
```

---

*Generated for LovePPT - Glassmorphism + Soft UI Hybrid*
*Last updated: 2026-01-21*
