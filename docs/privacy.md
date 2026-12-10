---
title: "Privacy"
description: "What stays on your machine, and what a cloud sandbox stores."
---

- **Local sandboxes** keep everything on your machine, in `~/.raytrace`, readable only by you. The local dashboard's API needs the token in `~/.raytrace/api-token`, so other accounts on the machine can't read your traces. Opening the dashboard signs your browser in with a one-time link.
- **Cloud sandboxes** upload your project ([what is uploaded](/cloud#what-is-uploaded)) and record prompts, model requests and answers, tool calls and commands on RayTrace's servers. Members of your organization can see them; other organizations can't.
- **Your sign-in** is kept in the macOS Keychain or the Linux secret service (or a file only you can read where neither exists). `raytrace auth logout` removes it. Cloud commands ask you to sign in again after 2 days without cloud use.

The optional AI features on your own keys send data to TypeSafe or OpenRouter, not to RayTrace, and only when you open a view that needs them. See [Limitations](/limitations).
