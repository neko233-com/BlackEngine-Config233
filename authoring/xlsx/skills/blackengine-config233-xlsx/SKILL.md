---
name: blackengine-config233-xlsx
description: "Optional bounded authoring XLSX first-sheet import and Config233 side projection."
---
# Config233 XLSX authoring
- Work in authoring/xlsx only. Runtime Config233 package does not depend on Archive or XML.
- Exact all-Git v3 Config233 runtime b39283e4 and Archive a4d05fb8 lock pins; latest official Wang 1.0.11, CWANG=0; no old syntax.
- ParseFirstSheet accepts caller-owned workbook bytes and explicit Limits, returns raw authoring grid or empty failure. CompileFirstSheet invokes existing side compiler; runtime only selected side.
- First sheet exact workbook order/relationship URI and content type; no guessed names or namespace stripping. Strict plain shared/inline text, safe numeric lexeme, explicit A1 metadata, no formulas/external/macro/directory/unsupported style. Large exact numbers as text.
- Run only tiny synthetic tests on free standard public hosted runner after qualified compiler. Independent Python oracle generates actual ZIP/XML (not runtime dependency), verifies actual Wang JSON. No claimed compile/test result until actual. No user/private workbook or routine local test.
