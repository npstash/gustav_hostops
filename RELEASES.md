# Releases

## maya-hostops 0.0.5 — 2026-12-29 — 042cf9d6706c

### Functional changes
- The package installs the signed apt source `/etc/apt/sources.list.d/npstash.sources` with the public key of the repository. No manual change of the apt sources is necessary. Delete the old file `/etc/apt/sources.list.d/npstash.list`.
- A purge of the last npstash package deletes the apt source.

## maya-hostops 0.0.4 — 2026-12-28 — 594d9fc671b6

### Functional changes
- The project has the new name maya_hostops. The apt package is `maya-hostops`, the socket is `/run/maya/hostops.sock`, and the configuration is `/etc/maya-hostops/hostops.yaml`. Remove the package `gustav-hostops` first.
- hostops accepts a caller only if its image has a valid signature (AC-01). The configuration needs the new key `image_accounts`, and the grants files need the new key `image.repository`.
- Each local process can connect to the socket. The package makes no user and no group.
- The new method `host.reboot` reboots the host. It has its own grant.
- The label of a container of `containers.run` is `maya.hostops.caller`.
- hostops serves each service that has a grants file on the host (C-01).

### Quality attributes
- hostops also refuses a container whose image has no valid signature (QAS-003).

## maya-hostops-client 0.0.3 — 2026-12-28 — 594d9fc671b6

### Functional changes
- The wheel has the new name `maya-hostops-client`, and its Python package is `maya_hostops_client`.
- The clients have the new call `host_reboot`.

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
