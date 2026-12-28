---
description: Keep automated browser tests from turning on macOS Secure Input on AeroSpace hosts
alwaysApply: true
---

# Browser tests and Secure Input

This Mac uses AeroSpace with Option shortcuts. A focused password field turns
on macOS Secure Input for the whole Mac, even in a headless browser, and those
shortcuts stop working until it is released.

- Automated browser tests and scripts run directly on this Mac must not focus
  password fields. Set the value without focus (the native value setter plus an
  `input` event) or reuse a saved login. Playwright's `fill`, `type` and
  `pressSequentially` all focus the field.
- Use the project's own helper for this when it has one.
- Type into a password field only when typing or focus is what the test checks,
  and keep such tests few.
- This does not apply to browsers running in a Linux container or on another
  machine.
