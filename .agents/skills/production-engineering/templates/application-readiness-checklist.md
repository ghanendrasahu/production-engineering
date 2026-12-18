---
name: application-readiness-checklist
title: AI Application Readiness Checklist
---

# Application Readiness Checklist — <application> — <date>

Use with [the AI Application Readiness Checklist](../../../../docs/application-readiness-checklist.md).
Complete universal checks, the AI profile(s), and every applicable runtime overlay.
Attach evidence to each checked item.

## Review record

- **Application:** <name>
- **Version / commit:** <version>
- **Owner:** <owner>
- **Reviewer:** <reviewer>
- **Users and environments:** <who / where>
- **Data classes:** public / internal / confidential / regulated
- **Model/provider/region:** <model, provider, region>
- **AI profile(s):** chat / RAG / agent / AI API / batch
- **Runtime overlay(s):** API / frontend / mobile / worker / event / serverless / platform
- **Target SLO or user promise:** <target>

## Evidence register

| Check ID | Result | Evidence link or command | Owner | Notes / accepted risk |
|---|---|---|---|---|
| <baseline-or-profile-id> | PASS / FAIL / N/A | <link> | <owner> | <notes> |

## Open risks

| Severity | Risk | Compensating control | Owner | Due date | Accepted by |
|---|---|---|---|---|---|
| CRITICAL/HIGH/MEDIUM | <risk> | <control> | <owner> | <date> | <name> |

## Verdict

- [ ] SHIP
- [ ] SHIP WITH FIXES — follow-up date: <date>
- [ ] DO NOT SHIP

**Rule:** any open CRITICAL item blocks shipment. A HIGH item requires a documented compensating control and explicit acceptance. Missing evidence is not a pass.

## Rollout and rollback

- **Rollout:** <flag / canary / staged deployment>
- **Success signals:** <metrics and threshold>
- **Automatic rollback condition:** <condition>
- **Manual rollback:** <exact command or action>
- **Kill switch:** <how to disable model, tools, or feature>

## Sign-off

- **Reviewer:** ____________________  **Date:** ____________________
- **Requester accepting risks:** ____________________  **Date:** ____________________
- **On-call owner:** ____________________
