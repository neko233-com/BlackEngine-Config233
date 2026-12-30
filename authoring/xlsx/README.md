# Optional Config233 XLSX authoring (development checkpoint)

English | [简体中文](README-CN.md)

Pure Wang optional subproject, version 0.1.0. The runtime parent Config233 keeps
its existing compile/project/read/hot-index API and the existing runtime
dependency graph. ZIP/OOXML decoding belongs only here. This is a narrow
first-worksheet authoring profile, not complete Excel compatibility.

## Data and authority
- ParseFirstSheet(bytes, Limits) returns an authoring-only rectangular raw
  Config233.Sheet or empty failure; CompileFirstSheet(bytes, tableName, side,
  revision, Limits) feeds the exact existing Config233.CompileSheet boundary.
  Export the requested side only. Never place workbook bytes, raw sheet or
  other-side data into a client runtime artifact.
- Archive.ParseLimited exact public wang-archive a4d05fb8a285f1528194691bb8a196fa28f7ecf2
  validates regular ZIP entries, stored/raw DEFLATE, CRC and aggregate limits.
  Explicitly reject encrypted/AES entries, directory entries, unsafe paths,
  duplicate entry/index/relationship/cell, external relation or extra unrelated
  parts. No file extraction, network, macros or formula execution. Directory
  entries are not currently admitted by the exact archive dependency.
- Namespace-aware XML events validate exact expanded names and attributes,
  scoped prefixes, UTF-8/XML codepoints, bounded text/depth/events/attributes.
  No DTD, entities other than predefined/numeric references, CDATA, or arbitrary
  processing instructions. The accepted XML declarations are a narrow UTF-8
  subset; no claim of general XML parser conformance.
- Root OPC relationship determines workbook, workbook document order determines
  first sheet, exact relationship type and package content types determine
  target. No filename guessing, local-name namespace stripping, or sheet1
  convention. Target paths conservative ASCII OPC profile, no "..", URI,
  backslash, percent-encoded paths, query/fragment. Nonselected related XML is structurally safe-parsed and root-type checked,
  never semantically interpreted or evaluated. Formula refusal applies selected
  semantic sheet; other sheets do not participate in compilation. No outside file access.
- Explicit row/cell coordinates and physical/logical budgets. Five metadata
  rows 1–5 must be present. Data gaps/empty rows skip, absent cells padded inside
  schema width, nonempty right-of-schema cells reject. Sparse logical lengths
  do not allocate without output bound checks.
- Plain shared strings and inline strings (text including XML entities and
  whitespace), numeric raw lexeme only inside magnitude <=2^53−1, boolean 0/1.
  Exact larger integers and precise decimal data should be authored as text;
  cannot recover digits already rounded by Excel. Formula/cached formula,
  rich text, error/date types, nonzero numeric styles and non-General inherited
  default style rejected. Text may reference only actual declared General0 or
  built-in Text49 with General base; style catalog/count validated and reserved
  built-in custom numFmt overrides rejected. Do not infer display/date formatting.
  Narrow harmless presentation metadata allowed, unsupported structure fails
  closed. No streaming/huge workbook claim, no real Excel engine interaction.
- Caller limits: compressed bytes <=8MiB, aggregate inflated <=8MiB and entry
  count <=4096 (actual archive scope), per XML bytes/text and <=262144 events, physical rows/columns/cells,
  logical cells <=1,048,576 and cumulative UTF-8 bytes <=8MiB, shared strings
  <=262144; all checked before bounded materialization. This profile materializes bounded data, not permanent
  scalable streaming design. Future Archive streaming and OOXML event iterator
  can extend limits after independent proof.

## Dependency and verification
Exact authored all-Git v3 lock references public runtime Config233
b39283e40ce9fd8f107f9a4221edab62bda60f64 (its exact Csv lock), Archive and
verified declared transitive origins/pins. Separate versioned authoring package
inside this repository avoids current mixed path/Git v3 admission; no floating
runtime dependency or implicit local fallback. Explicitly repin to a reviewed
published runtime commit after coherent runtime changes.
Only latest official Wang 1.0.11 is targeted; no backwards syntax compatibility.
Materialize the exact locked graph without updates, verify lock bytes unchanged.
The current installed-v3 cold acquisition does not recursively acquire arbitrary
transitive dependencies. On an isolated hosted WANG_HOME, create a temporary
seed manifest declaring all eight lock aliases directly with their same origins
and named main selector; supply an explicit --install alias --commit exactSHA
for every alias in one reviewed acquisition (historical approved snapshots use
--reachable). Verify each resolved tuple against this checked-in lock. This
is cache seeding only, not changing the authoring manifest or pinning a
floating branch. Then use ordinary installed-only check/test on the authoring
package and verify its lock bytes unchanged;
and run strict tests on genuinely free standard public hosted runner, CWANG=0.
No routine user-machine tests.

Source tests: XlsxPrimitives.test.wang, OoxmlEvents.test.wang, Xlsx.test.wang
(ordered workbook custom worksheet path, shared/inline text, sparse exact grid,
client/server projection and malformed/budget cases). Independent fixture oracle
scripts/xlsx-oracle.py generates a tiny deflated ZIP/XML workbook using Python
standard library; independent ElementTree resolves workbook relationship and
checks the raw grid. On a copied authoring package with the verified Git lock, set only copied entry to tests/XlsxFixture.wang. Generate fixture.xlsx
in that copy, run verified Wang once with owned fixture path and capture stdout,
then oracle verify compares actual decoded client/server JSON (Decimal and
int64 exact). Python is test-only, no dependency in shipped authoring/runtime.
Fixture/strict tests and independent oracle are source drafts, not executed on
qualified official compiler yet. No release claim, no hardware or user config.

References: Microsoft official OOXML [spreadsheet structure](https://learn.microsoft.com/en-us/office/open-xml/spreadsheet/structure-of-a-spreadsheetml-document), [shared strings](https://learn.microsoft.com/en-us/office/open-xml/spreadsheet/working-with-the-shared-string-table), [cell values](https://learn.microsoft.com/en-us/office/open-xml/spreadsheet/how-to-retrieve-the-values-of-cells-in-a-spreadsheet), [sheet and relationship ID](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.spreadsheet.sheet). No copied implementation code.

Required toolchain: see adjacent wang-toolchain.toml (Wang 1.0.11/v1.0.11).
This sidecar records the externally enforced hosted qualification requirement,
not current compiler-native manifest enforcement or an already-published release checksum.
