# Sagibeast Context for Diagrams

Use this to recognise, name and group what a diagram shows. It is never a source for detail-panel
text; panels come only from the user's documentation.

## Product

- **CMAI** (Contract Management AI), codename **SAGIBEAST**: a multi-tenant, multi-module platform
  for contract management in the construction industry. Use both names exactly as written.
- Users: **platform operators** (admin console: tenants, skills, traces, security, erasure,
  compliance) and **client users** (contractors, project managers, claim specialists working with
  contract documents, claims, schedules and approvals).

## Brain and Body

The central architecture boundary. Recognise it in any diagram:

| Side | Holds | Typical diagram nodes |
| ---- | ----- | --------------------- |
| **Brain** | Orchestration, prompts, methodology and other CMAI IP | orchestrator, agents, model routing, methodology, skills |
| **Body** | Customer documents and project data | document store, project database, customer workspace, uploads |

- Brain and Body talk only through the **Brain–Body API**. They share no filesystem and no database.
- Customer payloads stay in the Body. The Brain keeps no customer payload beyond a request and
  receives customer free text only after PII pseudonymisation.
- Tenant isolation and cryptographic erasure per tenant are architectural requirements.

When both sides appear, give each its own layer: Brain uses the indigo layer tint and Body the violet
layer tint (see the visual tokens). A diagram edge that links Brain directly to a Body database or
filesystem contradicts the boundary. Keep it as drawn and report it as an observation.

## Modules

Independently shippable modules on the shared platform:

- **Document Classification**: ingest and classify claim documents.
- **Time Assessment**: effort estimation.
- **Financial Assessment**: OTSKP pricing, RFQ, final assessment.
- **Claim Assessment**: claim evaluation. The claims module is displayed as **Posouzení nároků**.
- **ZBV**: change orders (_změnový list_).

## Surfaces

Admin console, customer claims app, document manager, sign-in pages. All share one design language.

## Deployment Models

| Model | Where the Body runs | Note |
| ----- | ------------------- | ---- |
| Cloud SaaS | Sagibeast cloud | — |
| Private Cloud | Customer AWS or Azure account | — |
| On-premises, phone-home | Customer datacentre | — |
| On-premises, air-gapped | Customer infrastructure | Encrypted Brain binary, no outbound traffic |

On-premises deployments route AI calls privately, inside the customer perimeter. In deployment
diagrams, group nodes by the perimeter they run in.

## Terms to Keep Verbatim

_Skutečnosti_, _Harmonogramy_, _ZBV_, _změnový list_, _Posouzení nároků_, _ZH_, _OTSKP_, _RFQ_.
Never translate or anglicise them in node labels or panels. When the documentation is Czech, write
all page copy in Czech.
