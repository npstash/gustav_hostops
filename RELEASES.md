# Releases

## gustav-hostops 0.0.3 — 2026-12-19 — 2ba240cb1d99

### Functional changes
- The project has the new name gustav. The apt package is `gustav-hostops`, the service user and its group are `gustav`, and the socket folder is `/run/gustav`.

## gustav-hostops-client 0.0.2 — 2026-12-19 — 2ba240cb1d99

### Functional changes
- The wheel has the new name `gustav-hostops-client`, and its Python package is `gustav_hostops_client`.

## gustav-hostops 0.0.2 — 2026-12-16 — a979b2dc291e

### Functional changes
- hostops waits 30 s for the stop of a container before Docker kills it. Before, it waited 10 s.
- The apt package does not install a configuration example. The install message refers to the configuration keys in the design.

## gustav-hostops 0.0.1 — 2026-12-10 — 4886a7067f3d

### Functional changes
- The daemon `hostops` gives the gustav service containers host and Docker operations through JSON-RPC 2.0 on a Unix socket.
- The methods list, watch, control and run containers, read a file and list images.
- The methods update compose services, run a deploy script, and upgrade and remove apt packages.
- The apt package `gustav-hostops` installs the daemon as systemd units.

### Quality attributes
- hostops meets the scenarios QAS-001, QAS-002 and QAS-003.

## gustav-hostops-client 0.0.1 — 2026-12-10 — 4886a7067f3d

### Functional changes
- The wheel `gustav-hostops-client` gives a typed client of the hostops protocol, with a blocking API and an asyncio API.
- The wheel contains a verified fake of hostops for the tests of a client.
