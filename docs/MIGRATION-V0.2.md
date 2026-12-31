# Config233 0.2 owner-local snapshot migration (candidate)

The former unqualified 0.1 Snapshot design returned references borrowed from a caller's table list, then stored the caller's Snapshot. The official Wang 1.1.0 strict checker rejects these at the exact two retention sites. V0.2 removes those unsafe storage paths rather than turning off the checker or cloning multi-GB tables. No old compiler compatibility. Standalone compilation/export and typed table reads retain their existing interfaces.

## Replace old calls

| 0.1 unqualified path | 0.2 candidate |
|---|---|
| `Prepare(tables,...)`, `PrepareIndexed` | `db.BeginPrepare(expected,newGeneration,expectedTables,indexSlots,maxProbes,maxKeyBytes)`, then `StageSheet` or `StageTsv` for independently compiled new tables; `StageExisting` for exact active revision |
| `PrepareChecked`, `PrepareCheckedIndexed` | `db.SealPrepared(serial,scalarReferences,arrayReferences,maxReferences,maxChecks)` |
| `CandidateOk/CandidateError` | Positive Begin serial, empty Stage/Seal error string means success, explicit refusal code otherwise |
| `Commit(db,Snapshot,expected)` | `db.CommitPrepared(serial,expected)` or `db.AbortPrepared(serial)` |
| `ReadActive`, `ReadActivePrepared`, `ReadActiveIntegerOr`, `ReadKv`, `Generation` | Same signatures |
| `NewDatabase(side)` | Retained default profile below; prefer explicit `CreateDatabase` for production limits |

No borrowed Snapshot or externally compiled table can be adopted into a database. Compile standalones for authoring/export only; to publish, stage the original decoded Sheet or TSV input once under the database owner. For an unchanged table use StageExisting with exact current revision, not recompile/copy the table. Existing active table schema cannot change in place under the same table name; make schema migration explicit. Same-revision differing data refuses. Full generation can omit deleted names.

## Example transaction

```wang
const db=Config233.CreateDatabase("CLIENT",16,100000,8388608,131072,100000);
const serial=db.BeginPrepare(0,1,1,3,128,64);
// sheet is a caller-owned decoded input; it is not retained.
if(serial>0){
    const code=db.StageSheet(serial,sheet,"Items",1,1000,65536,2048,128,64,4096);
    const refs:List<Config233.ReferenceSpec> = List.New();
    const arrays:List<Config233.ArrayReferenceSpec> = List.New();
    if(code==""&&db.SealPrepared(serial,refs,arrays,0,0)==""&&db.CommitPrepared(serial,0)){
        // ReadActive on committed data
    }else{db.AbortPrepared(serial);}
}
```

The owner has one active and at most one pending bank; a positive receipt identifies only that database instance's transaction. Callers must not use it on another database. Begin increments a monotonic serial, rejects wrap/stale, and uses explicit expected table count; Stage cannot add beyond it. Seal with incomplete count refuses, failed reference checks after freeze may be retried with corrected references or aborted, no further Stage after freeze. Once approved, only commit or abort; stale commit/abort has no effect. The active bank is selected by one scalar flip inside the owner. Logical retired table slots are reusable and every new table owns its data directly; no external row/graph handle escapes.

CreateDatabase has a hard registry limit 1..65,536 resident tables; other explicit positive int64 budgets for source cell count, source UTF8 bytes and table index slots plus nonnegative array element budget apply cumulatively to active+pending changed data reservations. NewDatabase uses 1024 resident tables, 16,777,216 reserved source cells, 1,073,741,824 source UTF8 bytes, 16,777,216 table index slots and 16,777,216 array elements. A changed table consumes the budget passed to StageSheet/StageTsv, not measured heap; unchanged StageExisting consumes no new reservation. Two bank indexes/marks/scalar lists and compile authoring scratch are separate bounded metadata/temporary work, not included in source reservations or memory telemetry. Explicit caller budgets should fit deployment resources. No arbitrary concurrency or old snapshot handle; serialize operations. Unexpected interrupted internal multi-step mutation poisons the owner, not a successful commit; reconstruct separately if necessary. No panic injection or physical allocator claim.

Required scalar and array refs share one descriptor and one occurrence budget. Array target kind must exactly match (string[], int32[], int64[] corresponding to target id); every occurrence is looked up with exact existing index, duplicates charged separately, empty arrays zero. Refusal causes no active changes. Client/server still separate database owners and selected projections. This source candidate does not implement nullable, implicit, arbitrary cross-side or nested reference resolution.

## Migration scope

Known in-repository legacy consumers are the synthetic SnapshotGenerationAndReferences and IndexBudgetAndCollisionRefusalPreserveActive fixtures; migrate their calls explicitly. The optional authoring XLSX package currently pins earlier Runtime Config233 b39283e4 and uses standalone CompileSheet; no repin. Public engine and reviewed template root manifests have no direct Config233 dependency at the audited snapshots; this is not an exhaustive private or code-search absence claim. Consumers with their own old locks must review and migrate explicitly before repin. Existing source tag/sidecar/dependency lock unchanged. Manifest version 0.2.0 is a development candidate, not an immutable tagged release or all-target qualification. Exact product qualification on official Wang 1.1.0 native Linux x64 cloud (not Kiri), SHA256 `63412b8b59ceaf38681620231b38f37ca93f5346ed38fa10aa49f06042dce6fc`, CWANG=0, empty PATH, one worker: strict entry 210 functions/6 modules/0 diagnostics. New three owner/array-reference tests and exactly migrated SnapshotGenerationAndReferences + IndexBudgetAndCollisionRefusalPreserveActive each Source/WBC/native, 15 actual passes, no failures/skips/unsupported. Exact nine-file closure 72,015 bytes with temporary local path to locked Csv commit ca2fb947; scratch cleaned, all successful-command stderr empty. Prior old baseline syntax/borrow errors retained; first group selection was a wrong name and ran zero tests, corrected without source change or repeat strict. No old unrelated group, independent installed consumer, XLSX/interop, Kiri or other platform qualification. Independent nested registry witness 2×3 is architecture evidence only.
