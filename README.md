# Nexus Memory System

[![Rust](https://img.shields.io/badge/Rust-Workspace-black?logo=rust)](https://www.rust-lang.org/)
[![SQLite](https://img.shields.io/badge/Storage-SQLite-07405E?logo=sqlite)](https://sqlite.org/)
[![MCP](https://img.shields.io/badge/Protocol-MCP-4B5563)](https://modelcontextprotocol.io/)
[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Give coding agents a memory they can carry into the next session.**

Nexus stores project decisions, observations and session context in local
SQLite. Supported hooks and wrappers capture activity; recall and the cognition
runtime turn stored information into context an agent can use. Use the CLI,
MCP or web interface rather than maintaining a separate memory service for each
client.

[Try it without installing](#quick-start) · [Installation](INSTALLATION.md) ·
[Supported integrations](HOOKS.md) · [Architecture](ARCHITECTURE.md) ·
[Releases](https://github.com/scooter-lacroix/Nexus-Memory-System/releases)

![Nexus Memory System banner](docs/images/banner.png)

## Quick Start

**For published v1.3.2:** export `NEXUS_NO_STAR=1` in your shell before
launching Nexus, including installed commands. This disables that release's
automatic GitHub repository-star attempt. The isolated demo below sets it
explicitly for every invocation.

### Try a memory across two commands

Start with a small, isolated SQLite database. Store a project decision in
one process and recall it from another. You don't need to
install hooks, start the dashboard, or configure an AI provider to try this.

Build [v1.3.2](https://github.com/scooter-lacroix/Nexus-Memory-System/releases/tag/v1.3.2)
with Rust and Cargo on Linux:

```bash
git clone --branch v1.3.2 --depth 1 https://github.com/scooter-lacroix/Nexus-Memory-System.git
cd Nexus-Memory-System
cargo build -p nexus-memory --bin nexus
```

From the checkout, run the demo in a subshell:

```bash
(
  set -e
  demo_dir="$(mktemp -d)"
  export NEXUS_DATABASE_PATH="$demo_dir/nexus.db"
  export NEXUS_CONFIG_FILE="$demo_dir/demo.env"
  export NEXUS_NO_STAR=1
  export NEXUS_EMBEDDINGS_ENABLED=false
  export NEXUS_AGENT_ENABLED=false

  ./target/debug/nexus init
  ./target/debug/nexus store --agent checkout-demo --category facts \
    --content "Checkout retry budget is 3 attempts." --labels checkout,retry
  ./target/debug/nexus recall --agent checkout-demo \
    --query "retry budget" --format compact
)
```

The recall result includes the saved decision, even though it runs in another
process. `--agent` selects the memory namespace; the CLI's simple recall query
matches stored text. The example creates only synthetic memory in a temporary
directory and opts out of the published release's automatic repository-star
behavior.

### Connect Nexus to your normal workflow

Follow the [Installation Guide](INSTALLATION.md) to install the user-level
binary, or run directly from the checkout. Review the [hook support guide](HOOKS.md)
before enabling capture for the agents you use.

Configure generation and embeddings separately when you're ready for semantic
retrieval, session digests, and background dreaming. The memory store is local;
remote providers, when selected, can receive the inputs needed for those
operations. See [Embeddings Guide](docs/guide/embeddings.md) and
[Cognition Rollout](docs/guide/cognition-rollout.md).

## The Big Ideas

### 1. Capture what matters, not just the noise

Nexus hooks and wrappers capture lifecycle events, tool activity, and session context from supported agent environments. Low-signal operational events are not simply dumped into the main memory table forever. They can be buffered, distilled, summarized, and folded into higher-value session memory.

### 2. Turn raw activity into explicit memory

The cognition runtime derives explicit observations from raw activity, attaches evidence lineage, and stores cognitive metadata that higher-level recall can reason over.

### 3. Dream in bounded cycles

Nexus enables consolidation and reflection through dreaming. Dream cycles are bounded, replay-safe, and practical. They reinforce recurring truths, detect contradictions, refresh digests, and produce more retrieval-friendly memory than a plain event log ever could.

### 4. Recall with a working representation

Instead of searching raw text and hoping for the best, Nexus builds a working representation from:

- recent explicit memories
- vector-ranked semantic matches
- session digests
- derived insights
- contradictions and conflict markers

That gives your agent a usable context window instead of a bag of unranked lines.

### 5. Stay flexible about models

Nexus supports remote and local generation and embeddings. You can:

- use the same provider and same model for both
- use the same provider with a different embedding model
- use different providers for generation and embeddings
- run local OpenAI-compatible backends through `vLLM`, `LM Studio`, or `llama.cpp`
- keep local ONNX embeddings if you prefer

## Fast Examples

With Nexus installed, use `nexus --help` and the subcommand help for your
version. These are v1.3.2 command names. Use an existing namespace and a query
that matches your stored context; replace the example agent names as needed.

### Find a stored decision

```bash
nexus recall --agent checkout-demo --query "retry budget" --format compact
```

### Assemble a bounded memory representation

Use a namespace with cognition-enriched observations; this command does not
include every manually stored raw record.

```bash
nexus representation --agent codex --observer codex \
  --subject codex --query "retry budget" --max-items 5
```

### Generate a session digest or run a dream cycle

Configure a generation provider first. These operations can perform inference
and write derived memories. Replace the session key with one from your capture
workflow.

```bash
nexus digest --agent codex --session-key "YOUR_SESSION_KEY"
nexus dream --agent codex
```

### Inspect the evidence lineage of a memory

Use the ID from a stored or derived memory.

```bash
nexus lineage 1
```

## What Ships

### Cognition runtime

- explicit derivation from raw activity
- short and long session digests
- bounded dreaming with contradiction handling and reinforcement
- identity-aware, representation-first recall
- introspection and lineage explanation

### Multi-agent integration

- native lifecycle integrations for Claude Code and the pi-family tools
- wrapper-based lifecycle support for Codex, Amp, OpenCode, Droid, and Hermes
- monitor-aware support for Gemini and Qwen
- honest support-tier reporting so the system tells you what is truly installed and active

### Retrieval and embeddings

- vector-first semantic retrieval with bounded text fallback
- provider-backed embeddings
- local ONNX embeddings
- local OpenAI-compatible runtimes
- configurable provider/model inheritance between generation and embeddings

### Operator tooling

- CLI commands for `list`, `recall`, `representation`, `digest`, `dream`, `lineage`, `session`, and migration flows
- MCP server access to the same cognition layer
- web agent and observability routes
- runtime health, digests, recall composition, and job visibility

## Architecture At A Glance

```text
Agent tools and clients
    |
    +-- nexus-cli
    +-- nexus-hooks
    +-- nexus-mcp
    +-- nexus-web
             |
             v
         nexus-core
             |
             +-- nexus-storage
             +-- nexus-vectors
             +-- nexus-embeddings
             +-- nexus-llm
             +-- nexus-orchestrator
             +-- nexus-agent
```

The shared domain model lives in `nexus-core`. The canonical store lives in `nexus-storage`. The cognition engine lives primarily in `nexus-agent`, powered by `nexus-llm`, `nexus-embeddings`, and `nexus-vectors`. CLI, hooks, MCP, and web all sit on top of the same memory runtime rather than building parallel silos.

For the full architectural walkthrough, see [ARCHITECTURE.md](ARCHITECTURE.md).

## Why Nexus Works

Many agent memory tools either:

- store too little to be useful
- store too much noise to be usable
- depend on a heavy remote stack
- or pretend retrieval is solved once a vector search returns ten strings

Nexus takes a different route:

- keep the source of truth local and understandable
- enrich memory gradually instead of pretending raw logs are knowledge
- dream in bounded cycles instead of open-ended background churn
- build a working representation for recall instead of a loose search result list
- give operators visibility into what the system is doing

That combination is why the system feels more like a subconscious and less like a database wrapper.

## Provider and Embedding Flexibility

Nexus supports generation through providers such as OpenAI, Anthropic, Gemini, OpenRouter, Groq, Z.ai, Minimax, and Mistral. Embeddings are independently configurable.

You can run:

- remote generation + remote embeddings
- remote generation + local embeddings
- local generation + local embeddings
- local generation + remote embeddings

That includes OpenAI-compatible local runtimes such as:

- `vLLM`
- `LM Studio`
- `llama.cpp`

## Documentation

### Start here

- [Installation Guide](INSTALLATION.md)
- [Architecture](ARCHITECTURE.md)
- [Hooks](HOOKS.md)
- [Documentation Index](docs/index.md)

### Guides

- [Getting Started](docs/guide/getting-started.md)
- [Cognition Rollout Guide](docs/guide/cognition-rollout.md)
- [Embeddings Guide](docs/guide/embeddings.md)
- [Cognition Excellence Release Note](docs/guide/cognition-excellence-release-note.md)

### Reference

- [CLI Reference](docs/api/cli-reference.md)
- [REST API Reference](docs/api/rest-api.md)

## Repository Layout

```text
.
├── crates/
│   ├── nexus-agent/
│   ├── nexus-cli/
│   ├── nexus-core/
│   ├── nexus-embeddings/
│   ├── nexus-hooks/
│   ├── nexus-lephase/
│   ├── nexus-llm/
│   ├── nexus-mcp/
│   ├── nexus-orchestrator/
│   ├── nexus-storage/
│   ├── nexus-vectors/
│   └── nexus-web/
├── docs/
├── scripts/
├── Cargo.toml
└── Cargo.lock
```

## Recorded LLM Provider Evaluation

The `nexus eval` command tests an LLM provider against the memory system's core operations: structured extraction, consolidation, and query synthesis. Each aspect is scored out of 200 for a total of 600.

| Provider / Model | Extraction | Consolidation | Query | Total | Rating |
|---|---|---|---|---|---|
| OpenRouter / `arcee-ai/trinity-large-preview:free` | 185 | 185 | 185 | **555 / 600** | GOOD |
| Z.ai / `glm-4.5` | 180 | 170 | 170 | **520 / 600** | GOOD |
| Gemini / `gemini-3.1-flash-lite-preview` | 100 | 80 | 55 | **235 / 600** | EXPERIMENTAL |
| Groq / `moonshotai/kimi-k2-instruct-0905` | 100 | 80 | 55 | **235 / 600** | EXPERIMENTAL |
| Groq / `llama-3.3-70b-versatile` | 160 | 155 | 150 | **465 / 600** | ACCEPTABLE |

These are project-recorded evaluation results, not a guarantee of current model
availability or pricing. Run `nexus eval --help` and evaluate the model you
intend to use.

## Validation

Recommended validation before opening a pull request:

```bash
cargo fmt --all --check
cargo clippy --workspace --all-targets -- -D warnings
cargo test --workspace
cargo bench -p nexus-memory-agent --bench cognition
```

## License

This project is licensed under the [MIT License](LICENSE).
