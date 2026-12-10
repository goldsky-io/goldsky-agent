# Goldsky

Build, deploy, and debug onchain data infrastructure on [Goldsky](https://goldsky.com) from a conversation with Claude. The plugin covers Turbo pipelines that stream chain data into your own database, Mirror pipelines, hosted subgraphs, Edge and Boost RPC endpoints, and Feeds, Goldsky's ready-made REST APIs for wallet balances and transfers, token prices, Polymarket activity, and blocks.

## What's included

- **Skills** for each Goldsky product: `turbo-builder`, `turbo-doctor`, `turbo-pipelines`, `turbo-transforms`, `turbo-operations`, `mirror`, `mirror-doctor`, `subgraph-builder`, `subgraph-doctor`, `subgraph-migrate`, `edge`, `boost`, `feeds`, `datasets`, `secrets`, and `auth-setup`.
- **The `goldsky` agent**, which builds and debugs Turbo pipelines and answers one-off onchain lookups with Feeds.
- **The `get-started` command**, which checks the Goldsky CLI and your login, then asks what you want to build.
- **The Goldsky docs connector**, a read-only search over the public Goldsky documentation at `https://docs.goldsky.com/mcp`. It needs no sign-in.

## Use it

Ask for what you want in plain language, for example "stream USDC transfers on Base into my Postgres database", "why is my subgraph stuck?", or "what are this wallet's token balances?". Claude picks the matching skill.

Most skills run the Goldsky CLI on your computer. If it isn't installed, Claude points you to the [installation guide](https://docs.goldsky.com/installation). Claude then runs `goldsky login`, and you approve the sign-in in your browser. Claude never asks for an API token in the chat.

To install it in Claude Code from this repository's marketplace:

```
/plugin install goldsky --marketplace goldsky-io/goldsky-agent
```

## What it runs, sends, and fetches

- **Goldsky CLI commands** that a skill describes, such as listing, validating, and deploying pipelines and subgraphs. Claude Code asks for your permission before it runs a command, as its settings say. The CLI uses its own login and sends the pipeline configuration, project identifiers, and secret values that a command needs to Goldsky's API.
- **Docs searches** to `docs.goldsky.com`.
- **Feeds and RPC requests** to `edge.goldsky.com`, using a key that you supply, when you ask for wallet, token, Polymarket, block, or RPC data.

The plugin itself has no hooks, scripts, or local servers. It collects no data and stores nothing. The [Goldsky privacy policy](https://goldsky.com/privacy) covers the Goldsky services the CLI and connector reach.

## Support

- Documentation: https://docs.goldsky.com
- Support: https://docs.goldsky.com/getting-support
- Source: https://github.com/goldsky-io/goldsky-agent
