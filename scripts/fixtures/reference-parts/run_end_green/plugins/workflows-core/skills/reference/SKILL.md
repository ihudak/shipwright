---
name: reference
description: Read a shared workflows-core reference by name, and optionally one part of it.
---

The invocation arguments name one reference file and, optionally, one entry
point within it.

The requests that write a run's end read none either: `cost-emission emit-cost`, `feedback-emission emit-auto`, `feedback-emission emit-block`, `feedback-emission emit-bugs`, `followup-emission`, `run-flags skip-cost` and `session-hygiene resume-pointer`. For each, invoke `Skill(skill: "workflows-core:run-end", args: "")` the same way.

These references load by part: `alpha`. For one of these, a second argument
names a part.
