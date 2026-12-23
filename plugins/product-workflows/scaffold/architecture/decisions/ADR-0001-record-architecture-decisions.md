---
id: ADR-0001
title: "Keep the organisation's architecture in this repository"
type: decision
status: accepted
date: {{DATE}}
tags: [governance]
deciders: "{{APPROVER}}"
---
# ADR-0001: Keep the organisation's architecture in this repository

## Context

Rules that bind more than one piece of work need one home. Kept in each ARD or design, they are restated every time, and the copies drift apart.

## Decision

This repository holds the organisation-level architecture of {{PROJECT}}: the radar, standards, principles, patterns and ADRs, each listed in `index.yaml`. A decision that binds one piece of work stays in its ARD. Every change here is a reviewed pull request.

## Consequences

- ARDs, specifications and designs are checked against one set of rules, and cite a standard instead of restating it.
- A rule that binds several pieces of work has one place to change.
- The chapters go stale unless accepted decisions are carried into them.

## Alternatives considered

- **Keep the rules in each ARD.** Every ARD would restate them, and nothing would show which copy is current.

## Glossary terms

None.
