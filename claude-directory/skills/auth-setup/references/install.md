# Install the Goldsky CLI

This copy of the skill ships without install scripts, and it doesn't install software. The user installs the Goldsky CLI from its official guide.

When `goldsky --version` fails, or prints a version older than 13.17.0, ask the user to install or update the CLI by following https://docs.goldsky.com/installation. Wait until they say it's done, then restore PATH and run the Step 1 checks again.

Turbo and Compose are CLI extensions. When the task needs one and its version check fails, ask the user to install it by following https://docs.goldsky.com/turbo-pipelines/cli (Turbo) or https://docs.goldsky.com/compose/quick-start (Compose).

Do not run a remote install script, install packages yourself, or ask for sudo.

**Platform limits:** the current Linux Turbo binary requires x64 and glibc 2.39+ (for example Ubuntu 24.04). The current Turbo Mac binary is Apple Silicon-only. Goldsky and Compose publish macOS Intel/Apple Silicon and Linux x64/ARM64 binaries, so Compose can still work where Turbo can't. Report the CLI's error. A Turbo failure is not a successful full install.

**Windows:** the complete toolset runs inside WSL, not native PowerShell or Git Bash, because Compose has no Windows binary. Ask the user to install the CLI inside an x64 Ubuntu 24.04+ WSL distribution, then run every later command, including `goldsky login`, in that same distribution.
