---
title: "Quickstart"
description: "Install the CLI and create your first local sandbox. Nothing is uploaded."
---

## Create a local sandbox

Install the CLI from [npm](https://www.npmjs.com/package/@raytrace-cli/cli) or [PyPI](https://pypi.org/project/raytrace-cli/), then create a sandbox in any Git repository.

```sh
npm install -g @raytrace-cli/cli
# or:  pip install raytrace-cli
# or:  uv tool install raytrace-cli

cd your-project                              # any Git repository
raytrace sandbox create --local              # first time: sets up the VM, a few minutes
raytrace connect your-project --claude       # a terminal in it, with Claude Code running
raytrace open                                # run in another terminal to open the dashboard
```

- The sandbox is named after the folder. Use `--name my-box` to choose the name.
- Use `--codex` instead of `--claude` to start Codex, or leave both off for a plain shell where you run `claude` or `codex` yourself.
- `connect` prints a link to the dashboard showing only this sandbox's prompts. Run `raytrace open` to open the full local dashboard and sign your browser in. The dashboard is at `http://127.0.0.1:8797` by default. If you set `RAYTACE_PORT` in `~/.raytrace/config.env`, the dashboard is on that port instead.

The npm package needs **Node.js 22.16 or newer** (`node --version`) on macOS or Linux. The PyPI package installs the same CLI with its own Node.js, so you don't need Node on the machine. Where the docs say `npx -y @raytrace-cli/cli@latest` (for example in [MCP setup](/mcp)), use `uvx --from raytrace-cli raytrace` instead.

<Tip>
Or skip the commands and ask your editor's agent: [set up MCP](/mcp), then say "create a local sandbox and connect this repo".
</Tip>

## What you need

| | Requirement |
|---|---|
| **macOS 13.5 or later** | Nothing to install. RayTrace uses your [Lima](https://lima-vm.io) 2.0+ if you have it, or offers to download Lima into `~/.raytrace/lima` (no admin rights; checked against a pinned checksum). |
| **Older macOS** | QEMU too: `brew install qemu` |
| **Linux** | Lima, QEMU, and access to `/dev/kvm` (`sudo usermod -aG kvm $USER`, then log out and in) |
| **Windows** | Experimental. RayTrace doesn't download Lima there, so local sandboxes need WSL2. See [Windows](/windows). |
| **Disk and memory** | The first setup downloads about 1 GB. The VM uses 4 GiB of memory while it runs. |

`raytrace doctor` checks all of this and says how to fix anything missing. For slow downloads, port conflicts, Linux KVM access or an interrupted setup, see [first local sandbox setup](/troubleshooting#first-local-sandbox-setup).

## Day to day

```sh
raytrace sandbox list --local         # your local sandboxes
raytrace connect my-box --claude      # back in; the sandbox keeps running when you leave
raytrace open                         # open the local dashboard and sign in
raytrace sandbox stop my-box          # stop it; its files are kept
raytrace sandbox start my-box
raytrace sandbox destroy my-box       # asks whether to delete its captured logs too
limactl stop raytrace                 # stop the whole VM to free its 4 GiB of memory
```

When you destroy a sandbox, you're asked what to do with its logs:

- **Yes** deletes them everywhere, the dashboard and Playground forks included.
- **No** moves them to `~/.raytrace/archive/<name>-<time>/`: the agent transcripts, the recorded commands, files and connections as JSON lines, and any forks. Its sessions stay in your dashboard.

`--delete-logs` or `--keep-logs` answers without asking. To keep the logs in the cloud, `raytrace upload logs --sandbox my-box` sends them to [app.raytracer.si](https://app.raytracer.si) (needs a sign-in).
