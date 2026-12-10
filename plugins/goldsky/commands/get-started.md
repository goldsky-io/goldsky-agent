---
name: get-started
description: Check the Goldsky CLI and login, then ask what the user wants to do
---

Set up Goldsky. Skip a step that is already done. Do not ask the user to paste a token or edit config files.

1. Docs MCP. This plugin bundles the Goldsky docs server, `goldsky-docs` at `https://docs.goldsky.com/mcp`. On claude.ai and in Cowork, the user adds it under Connectors on the plugin's page.

2. CLI and login. Follow the `auth-setup` skill. It checks the Goldsky CLI, sends the user to the install guide for anything missing, and logs in with `goldsky login`. Do not ask for an API token and do not pass `--token`. If Turbo or Compose doesn't run on this platform, say which one and continue with the ones that run.

3. Run `goldsky project list` again. Report the CLI version and the active project.

4. Ask what they are trying to accomplish. Suggest only jobs the skills can do, for example:

- Stream an event from a chain into their database, such as USDC transfers on Base
- Check whether Goldsky already has a dataset they need
- Build a subgraph for a contract
- Get a managed RPC endpoint
- Look up a wallet's balances or transfers with Feeds

Do not create a secret, pipeline, subgraph, or deployment until they pick one and agree.
