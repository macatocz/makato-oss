# Copy Writing and Validation Reference

## UX Copy Principles

Words appear in a design for one reason: to make it easier to understand, and therefore easier to
use. They are design material, not decoration — bring the same intentionality to copy you bring to
spacing and color. Generic copy makes a design feel as templated as generic layout does.

- **Write from the end user's side of the screen.** Name things by what people control and
  recognize, never by how the system is built. A person manages notifications, not webhook config.
  Be specific rather than clever.
- **Use active voice.** A control says exactly what happens when used: "Save changes," not "Submit."
  An action keeps the same name through the whole flow — the button that says "Publish" produces a
  toast that says "Published."
- **Treat failure and emptiness as direction, not mood.** Errors explain what went wrong and how to
  fix it, in the interface's voice; they don't apologize and are never vague. An empty screen is an
  invitation to act.
- **Keep the register conversational and tuned** — plain verbs, sentence case, no filler, tone
  matched to brand and audience. Each element does one job: a label labels, an example demonstrates.

## Validation Checklist

Before declaring a UI change complete, check the running app using `webapp-testing` or the
repository's required browser checks:

1. Exercise affected flows/states with keyboard navigation, visible focus, and correct focus
   management.
2. Measure affected text/control contrast against the required WCAG level (AA minimum).
3. Check affected supported responsive layouts and changed breakpoint boundaries. For a new
   responsive surface, include mobile, tablet, and desktop; keep the full supported matrix when
   required by the task or repository.
4. Confirm reduced-motion behavior when motion is affected.
5. Confirm no new external CDN dependencies — code must run self-contained.

Reuse evidence only when operation, relevant inputs/versions, state, scope, and freshness match;
refresh changed or uncovered cases after repairs. Report unavailable runtime checks as unverified,
not passed.

Then critique the scoped work against the approved design. For a new creative direction, keep its
signature intentional and remove decoration that does not serve the brief; for a repair, preserve
the established identity rather than adding a new aesthetic requirement.
