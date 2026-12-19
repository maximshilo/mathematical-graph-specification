# Security and untrusted graphs

The draft describes data. Treat input, labels, metadata, module identifiers, schema identifiers and reports as untrusted. Resolve schema references locally. Never fetch code, evaluate expressions or visit a URI merely because a document contains it. Escape output appropriate to the display context.

Set input byte, nesting, object count, incidence, numeric token, memory and time limits before expanding or verifying data. Preserve duplicate-key detection during parsing. Record skipped and incomplete checks. Keep evidence separate from trusted results.

For a suspected issue, use the affected implementation's private reporting channel or GitHub's **Report a vulnerability** option if enabled. Otherwise open a minimal issue requesting a private channel without sensitive details. Avoid posting exploit inputs, private topology, credentials or personal information.
