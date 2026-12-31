---
name: blackengine-config233
description: Author independent typed BlackEngine Config233 game-data tooling, respecting client/server projection and coordinated snapshot safety.
---
Read AGENTS.md and docs/PLAN.md before edits. For worksheets use five metadata rows (CLIENT row3, TYPE row4, SERVER row5), explicit shared id, exact cell type. Select only the requested audience. Validate names and duplicate IDs before output, avoid logging cell contents, never ship authoring/private data. Compile a candidate complete batch, validate cross-references before the safe-point swap, and retain old snapshot on failure. No compatibility or performance claims without exact actual evidence; document unsupported types. Keep tests tiny, use current pinned official Wang (CWANG=0) on authorized free hosted runners, no huge allocation or local routine build. Do not write production configs.

Optional XLSX source checkpoint lives in authoring/xlsx; read its package README and
skill for strict bounded first-sheet profile, exact Git dependency pins and latest-only
qualification. No Archive/XML imports in runtime package. Source not yet compiled or
independently decoded on official Wang; use tiny generated synthetic fixtures only.


V0.2 owner-local migration: do not use legacy borrowed Prepare/Commit. CreateDatabase explicit budgets, BeginPrepare exact current/new generation and expected table count; StageSheet or StageTsv for fresh compilation, StageExisting exact active revision, SealPrepared required scalar and array references, CommitPrepared exact serial and expected generation, or AbortPrepared. No direct sharing or manual copying of table graphs. Keep pure Compile/Read/Export separate. See docs/MIGRATION-V0.2.md and actual receipts before claiming support.
