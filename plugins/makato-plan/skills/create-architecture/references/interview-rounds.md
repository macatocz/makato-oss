# Architecture Interview — Gap Prompts

Load only when an identified gap needs a question prompt. Select the applicable topic;
skip covered answers and irrelevant topics. The groups below are not mandatory rounds.
Ask one decision at a time and stop when applicable concerns are sourced or parked as Q#.

---

## System Context & Boundaries

Reject vague architecture terms before recording any answer: "microservices" needs service boundaries and justification; "cache" needs type, invalidation strategy, and TTL; "message queue" needs topic design and consumer groups.

- **System context** — "How does this feature interact with external systems? What's the boundary between what we own and what we consume/produce? Draw the picture: our system, external actors, data exchanges."
- **Component breakdown** — "Which components need to change or be created? How do they communicate (sync/async, REST/events/shared DB)? What are the responsibilities of each?"
- **Data flow** — "Trace the data from input to output. Where does it enter the system, how is it transformed, where does it persist, and how does it exit?"
- **Technical constraints** — "What's non-negotiable technically? Language, framework, platform, deployment target, protocols, team capabilities, existing tech debt that constrains us?"
- **Integration points** — "What services, APIs, or systems do we integrate with? Owned or external? Sync or async? What happens when they're unavailable?"

---

## Design Decisions & Data

- **Key technical decisions** — "Which material technical choice is still unresolved?
  What options fit the established constraints, what do you recommend, why, and what
  trade-offs would it accept?"
- **Data model** — "What entities exist? Relationships? Storage technology (SQL/NoSQL/object store)? Schema evolution strategy? Expected data volumes? Retention policy?"
- **API design** — "REST/GraphQL/gRPC/events? Key endpoints or operations? Versioning strategy? Authentication and authorization approach? Error handling patterns? Rate limiting?"
- **Security coverage** — check inherited authentication/authorization, data sensitivity,
  and applicable PRD compliance requirements for every feature. Ask only about missing
  or contradictory controls; do not invent a new model where the approved one suffices.

---

## Operations & Quality

Probe only uncovered NFR approaches or affected operational concerns. Respect the project's
Development/Production scope; record why a topic is not applicable rather than inventing it.

- **Performance approach** — "How do we meet the NFRs from the PRD? Specific techniques: CDN, caching (what type, invalidation strategy, TTL), pagination, lazy loading, connection pooling, async processing. Where are the likely bottlenecks?"
- **Deployment strategy** — "Blue-green, canary, rolling, feature flags? Rollback plan if it goes wrong? Environment topology (dev/staging/prod)? Infrastructure as code? CI/CD pipeline changes needed?"
- **Observability** — "What do we monitor? Key business and technical metrics, alerting thresholds, logging strategy (structured?), distributed tracing? How do we know the feature is healthy in production?"
- **Test strategy** — "Unit/integration/e2e split? Coverage targets for critical paths? What are the critical test scenarios that must pass? Performance/load testing approach? Contract testing for APIs?"
- **Migration & rollback** — "Data migration needed? Is it backwards-compatible? What are the rollback steps if deployment fails? Feature flag kill switch? Can we deploy incrementally?"
