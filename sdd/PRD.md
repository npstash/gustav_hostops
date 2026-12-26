# Product Requirements Document (PRD) — gustav_hostops

**SDD template version:** 2/Service

## Terms

- **hostops:** The daemon of gustav_hostops. It does host operations and Docker operations for its callers.
- **Service container:** A container of a gustav service.
- **Client:** A gustav service that calls `hostops` through the client library.
- **Caller:** The process that connects to the socket of `hostops` and sends a request.
- **Deployer:** The person or the agent that deploys the containers and writes the grants files.
- **Grant:** The permission of a client to call one method of `hostops`. It has the name of the method.
- **Grants file:** A file with the grants of one client, in the deploy folder of the client.
- **Deploy folder:** The compose working folder of a client on the target host.

## 1. Goal and context

- **Problem:** The gustav service containers need some host operations and Docker operations. A caller must have no Docker socket and must hold no secret.
- **Vision:** gustav_hostops gives the gustav service containers a limited set of host and Docker operations.

## 4. Scope

### In scope

- The daemon `hostops`: it identifies each caller and does the operations that the grants of the caller allow.
- The client library `gustav_hostops_client` for the service containers, with a fake for the tests of a client.
- These operations: list the containers and the images, watch the events of a container, control a container, run a container, read a file of a container, update the services of a compose project, run a deploy script, upgrade packages and remove packages that are not necessary.

### Out of scope (non-goals)

- Protection against the deployer. The deployer is trusted and has root-equivalent access.
- A service name, a job or a tool of a client in `hostops`.
- A reboot of the host.

## 6. Drivers

- **D-01** — Protect the host against a compromised service container.
- **D-02** — A caller has no Docker socket and holds no secret.
- **D-03** — A grant change takes effect with a normal deploy. It needs no install step.
- **D-04** — Keep `hostops` independent of its clients. It knows no service name, no job and no tool of a client.
- **D-05** — Each host operation is traceable to its caller.

## 7. Constraints

- **C-01** — Serve only the gustav services, e.g. `gustav_agent_broker` and `gustav_security_scanner`.
- **C-02** — Keep grants out of the compose files.
- **C-03** — Use Python. Use the library `peercred-rpc` for the server part.
- **C-04** — Run the daemon as a host systemd unit, not as a container.
- **C-05** — Implement the server and the client from the protocol document `hostops.openrpc.json` only.

## 8. Open issues

None.
