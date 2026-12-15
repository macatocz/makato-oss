---
name: polish
description: Performs a final quality pass fixing alignment, spacing, consistency, and micro-detail issues before shipping. Use when the user mentions polish, finishing touches, pre-launch review, something looks off, or wants to go from good to great.
user-invocable: true
argument-hint: "[target]"
version: "1.1.0"
---

## Audit Emission (MANDATORY)

This skill runs inside the makato-ux plugin, which requires JSONL audit entries at every
major boundary. Emit to the JSONL audit stream (stdout or the active session log file);
these are not written to the project source tree:

- **Session start**: `{"event":"skill_start","skill":"polish","step":0}`
- **After each major step**: `{"event":"step_complete","skill":"polish","step":<n>}`
- **Session end**: `{"event":"skill_end","skill":"polish","outcome":"complete|halted"}`

## MANDATORY PREPARATION

Read [shared preparation](shared/design-preparation.md). Reuse the existing design authority
and establish the requested quality bar (MVP vs flagship) and target area.

---

Refine the requested, functionally complete area without turning a finishing pass into a redesign.

## Pre-Polish Assessment

Understand the current state and goals:

1. **Review completeness**:
   - Is it functionally complete?
   - Are known functional gaps outside this pass? Report them rather than masking them.
   - What's the quality bar? (MVP vs flagship feature?)
   - When does it ship? (How much time for polish?)

2. **Identify polish areas**:
   - Visual inconsistencies
   - Spacing and alignment issues
   - Interaction state gaps
   - Copy inconsistencies
   - Edge cases and error states
   - Loading and transition smoothness

**CRITICAL**: Polish is the last step, not the first. Don't polish work that's not functionally complete.

## Polish Systematically

Use these dimensions to select relevant fixes for the target and its affected shared consumers.
They are not a mandate to sweep unrelated pages, states, platforms, or code.

### Visual Alignment & Spacing

- **Pixel-perfect alignment**: Everything lines up to grid
- **Consistent spacing**: All gaps use spacing scale (no random 13px gaps)
- **Optical alignment**: Adjust for visual weight (icons may need offset for optical centering)
- **Responsive consistency**: Spacing and alignment work at affected supported breakpoints
- **Grid adherence**: Elements snap to baseline grid

**Check**:
- Enable grid overlay and verify alignment
- Check spacing with browser inspector
- Test changed responsive boundaries and affected supported viewport sizes
- Look for elements that "feel" off

### Typography Refinement

- **Hierarchy consistency**: Same elements use same sizes/weights throughout
- **Line length**: 45-75 characters for body text
- **Line height**: Appropriate for font size and context
- **Widows & orphans**: No single words on last line
- **Hyphenation**: Appropriate for language and column width
- **Kerning**: Adjust letter spacing where needed (especially headlines)
- **Font loading**: No FOUT/FOIT flashes

### Color & Contrast

- **Contrast ratios**: Affected text and controls meet the required WCAG level (AA minimum)
- **Consistent token usage**: Follow the target's design tokens
- **Theme consistency**: Check affected supported theme variants
- **Color meaning**: Same colors mean same things throughout
- **Accessible focus**: Focus indicators visible with sufficient contrast
- **Palette authority**: Preserve established brand colors; do not retint the system as incidental polish

### Interaction States

For affected interactive elements, cover the applicable states below. Do not invent async,
error, or success states for controls that cannot enter them:

- **Default**: Resting state
- **Hover**: Subtle feedback (color, scale, shadow)
- **Focus**: Keyboard focus indicator (never remove without replacement)
- **Active**: Click/tap feedback
- **Disabled**: Clearly non-interactive
- **Loading**: Async action feedback
- **Error**: Validation or error state
- **Success**: Successful completion

**Missing states create confusion and broken experiences**.

### Micro-interactions & Transitions

- **Smooth transitions**: All state changes animated appropriately (150-300ms)
- **Consistent easing**: Use ease-out-quart/quint/expo for natural deceleration. Never bounce or elastic—they feel dated.
- **No jank**: 60fps animations, only animate transform and opacity
- **Appropriate motion**: Motion serves purpose, not decoration
- **Reduced motion**: Respects `prefers-reduced-motion`

### Content & Copy

- **Consistent terminology**: Same things called same names throughout
- **Consistent capitalization**: Title Case vs Sentence case applied consistently
- **Grammar & spelling**: No typos
- **Appropriate length**: Not too wordy, not too terse
- **Punctuation consistency**: Periods on sentences, not on labels (unless all labels have them)

### Icons & Images

- **Consistent style**: All icons from same family or matching style
- **Appropriate sizing**: Icons sized consistently for context
- **Proper alignment**: Icons align with adjacent text optically
- **Alt text**: All images have descriptive alt text
- **Loading states**: Images don't cause layout shift, proper aspect ratios
- **Retina support**: 2x assets for high-DPI screens

### Forms & Inputs

- **Label consistency**: All inputs properly labeled
- **Required indicators**: Clear and consistent
- **Error messages**: Helpful and consistent
- **Tab order**: Logical keyboard navigation
- **Auto-focus**: Appropriate (don't overuse)
- **Validation timing**: Consistent (on blur vs on submit)

### Edge Cases & Error States

- **Loading states**: All async actions have loading feedback
- **Empty states**: Helpful empty states, not just blank space
- **Error states**: Clear error messages with recovery paths
- **Success states**: Confirmation of successful actions
- **Long content**: Handles very long names, descriptions, etc.
- **No content**: Handles missing data gracefully
- **Offline**: Appropriate offline handling (if applicable)

### Responsiveness

- **Affected breakpoints**: Test the supported layouts this change can affect
- **Touch targets**: 44x44px minimum on touch devices
- **Readable text**: No text smaller than 14px on mobile
- **No horizontal scroll**: Content fits viewport
- **Appropriate reflow**: Content adapts logically

### Performance

- **Fast initial load**: Optimize critical path
- **No layout shift**: Elements don't jump after load (CLS)
- **Smooth interactions**: No lag or jank
- **Optimized images**: Appropriate formats and sizes
- **Lazy loading**: Off-screen content loads lazily

### Code Quality

- **Remove console logs**: No debug logging in production
- **Remove commented code**: Clean up dead code
- **Remove unused imports**: Clean up unused dependencies
- **Consistent naming**: Variables and functions follow conventions
- **Type safety**: No TypeScript `any` or ignored errors
- **Accessibility**: Proper ARIA labels and semantic HTML

## Verification Checklist

Use this single closing checklist for the scoped changes. Reuse matching evidence from this
pass; refresh it only when inputs/state changed or a required case is still uncovered.

- [ ] Alignment, spacing, typography, copy, and assets match the intended design in affected layouts.
- [ ] Applicable interaction, form, loading, empty, error, and success states work in the running app.
- [ ] Keyboard navigation works; focus is visible and focus management is correct.
- [ ] Affected text/control contrast meets the required WCAG level (AA minimum).
- [ ] Affected supported viewports, themes, touch targets, and reduced-motion behavior are checked.
- [ ] Changed flows have no introduced console/network failures, layout shifts, or interaction jank.
- [ ] Obsolete code introduced by this change is removed; required targeted code checks are complete.
- [ ] Browser/device/state evidence and unavailable checks are reported, without claiming unchecked coverage.

Use `webapp-testing` or the repository's required browser checks for runtime evidence, as
specified in shared preparation. Keep a full supported matrix when coverage itself is the task.

**NEVER**:

- Polish before the target is functionally complete.
- Expand into a redesign or unrelated cleanup without authorization.
- Ignore a shared cause of the requested defect; fix it and verify its affected consumers.
- Declare success from screenshots alone when interaction, focus, or contrast is unverified.
