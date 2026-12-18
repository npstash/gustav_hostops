# Releases

## gustaw-hostops 0.0.2 — 2026-12-16 — 6675cbdc3343

### Functional changes
- hostops waits 30 s for the stop of a container before Docker kills it. Before, it waited 10 s.
- The apt package has no configuration example. The install message refers to the configuration keys in the design.

## gustaw-hostops 0.0.1 — 2026-12-10 — be3226e5d5a2

### Functional changes
- The daemon `hostops` gives the gustaw service containers host and Docker operations through JSON-RPC 2.0 on a Unix socket.
- The methods list, watch, control and run containers, read a file and list images.
- The methods update compose services, run a deploy script, and upgrade and remove apt packages.
- The apt package `gustaw-hostops` installs the daemon as systemd units.

### Quality attributes
- hostops refuses a request that no single grant entry covers (QAS-001).
- hostops refuses each request of a client that can write its own grants (QAS-002).
- hostops refuses a caller that is not a compose container with no privileges (QAS-003).

## gustaw-hostops-client 0.0.1 — 2026-12-10 — be3226e5d5a2

### Functional changes
- The wheel `gustaw-hostops-client` with a typed client of the hostops protocol: a blocking API and an asyncio API.
- The wheel contains a verified fake of hostops for the tests of a client.
