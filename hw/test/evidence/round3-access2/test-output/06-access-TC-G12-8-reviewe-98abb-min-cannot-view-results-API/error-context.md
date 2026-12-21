# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 06-access.spec.mjs >> TC-G12-8 reviewer cannot submit and admin cannot view results @API
- Location: hw/test/e2e/tests/06-access.spec.mjs:45:1

# Error details

```
Error: page.evaluate: TypeError: Cannot read properties of null (reading 'appendChild')
    at eval (eval at evaluate (:368:30), <anonymous>:6:11)
    at UtilityScript.evaluate (<anonymous>:370:16)
    at UtilityScript.<anonymous> (<anonymous>:1:44)
```

# Page snapshot

```yaml
- generic [active] [ref=f2e1]:
  - paragraph [ref=f2e2]: ไม่มีสิทธิ์เข้าหน้านี้
  - contentinfo
```