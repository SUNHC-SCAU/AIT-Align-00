# 04 — Customers, market and business hypotheses

> This document is a working hypothesis and interview plan.

## Beachhead

Start with **small-satellite AIT labs and payload integrators** that need a
portable, low-cost check of a non-flight or bench article before/after
integration.

Why this could be a beachhead:

- the user has a concrete alignment task and a decision to make;
- a smallsat AIT lab can tolerate a ground-support tool that is not itself
  flight-qualified;
- the purchase could be justified against a manual check or external metrology
  service if the tool saves time and creates a repeatable record;
- a smallsat/space team is more accessible than a large aerospace prime.

This is a hypothesis. The first question is whether the lab would **pay** for
the tool or would rather use existing in-house metrology.

## Customer segments

| Segment | Pain | Budget / sales cycle | Fit for v0.1 |
|---|---|---|---|
| University CubeSat teams | Limited metrology budget; students need portable alignment checks | Low budget, long academic cycle | Good early-adopter / pilot, not volume revenue |
| Smallsat startup AIT labs | Need repeatable fit checks; external metrology costly/slow | Medium, medium cycle | Primary beachhead hypothesis |
| Payload integrators | Interfaces/alignment relative to structure | Higher, longer | Later, requires credibility/reference data |
| Smallsat manufacturers | Production AIT/fixture checks | Higher, longer | Requires quality system and proven accuracy |
| Ground-test service providers | Need flexible bench metrology | Medium/high, medium | Possible service partner |
| Aerospace suppliers | Fixture and part alignment | High, AS9100/audit | Long-term, not v0.1 |

## Jobs to be done

- “Is this bracket/payload/antenna aligned to the nominal frame?”
- “How much shim/adjustment is needed?”
- “Can we repeat this measurement tomorrow and compare it?”
- “Can we produce a report that another engineer can understand?”
- “Can we do this without booking the cleanroom/laser-tracker lab?”

## Competitive alternatives

| Alternative | Advantages | Disadvantages vs. our hypothesis |
|---|---|---|
| Manual ruler/feeler gauges | Cheap, immediate | Operator-dependent, poor repeatability, weak records |
| Laser tracker / CMM | High accuracy, established traceability | Expensive, complex, often fixed/shared; booking/skill |
| Established photogrammetry systems | Mature software, coded targets | Cost and workflow may be heavy for small teams |
| In-house custom scripts | Flexible | Hard to maintain/calibrate; reproducibility risk |
| External metrology service | Expert operators/reference | Scheduling, travel, cost; less iterative |

Head-to-head validation is still required. Our hypothesis is that a portable,
low-cost, purpose-built bench check fills a different job from a laser tracker.

## Differentiation (to be tested)

- 300 mm stereo baseline + coded targets; portable bench form factor;
- simple workflow: capture → align → report;
- open software stack and explicit uncertainty/warnings;
- target price vs. a full metrology system (to be determined, not quoted yet);
- optional lease/service model for labs that do not want to buy.

## Business model options

1. **Pilot/service first**: bring a bench system to an AIT lab; deliver a
   measurement study; charge a pilot fee. Best way to learn.
2. **Lease or per-project hardware**: lab pays for a period/project; reduces
   capex for the customer and lets the team learn.
3. **System sale**: later, if accuracy and repeatability are validated.
4. **Calibration/training**: bundle with the system; recurring service.
5. **Software license/support** for customers who already have cameras/targets.

## First 10–20 interviews

Interview questions:

- What alignment/measurement do you do today, and where is the pain?
- What does it cost in time, money or schedule?
- What reference/accuracy do you need, and who signs off?
- Which standard/quality process applies (AS9100, internal, customer)?
- What would make you reject a new ground-support metrology tool?
- Could we bring a demo for a non-flight article? Who would pay for the pilot?
- What data can leave the lab, and what must remain internal?

## 90-day plan

- 10–20 interviews across university CubeSat, smallsat AIT and a payload
  integrator;
- one bench build and calibration;
- one comparison to a known reference/known-length artefact;
- one non-flight lab pilot; collect a letter of interest;
- only then decide whether to pursue a paid pilot/product.

## Risks

| Risk | Mitigation |
|---|---|
| No aerospace domain advisor | Recruit an AIT/space-quality mentor; read ECSS/NASA-style processes |
| Accuracy not competitive | Reference comparison, uncertainty budget, per-camera calibration |
| Long enterprise sales | Start with university/smallsat labs; service/lease; pilot studies |
| Certification expectations | Position as a non-flight bench tool |
| Customer data confidentiality | Local-only processing, no cloud upload, controlled reports |
| Team credibility | Working code, CAD, test evidence, mentors, pilots |

## Longer-term option

Only after a validated ground-support product and customer revenue should the
team consider:

- a multi-camera/multi-view AIT measurement service;
- a star-tracker/optical-payload component path;
- becoming a supplier to smallsat/space primes.

The current project is the first step.
