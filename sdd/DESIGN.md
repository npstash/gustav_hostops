# Design — gustav_hostops

**SDD template version:** 2

## Terms

- **hostops:** The daemon of gustav_hostops. It does host operations and Docker operations for its callers.
- **Service container:** A container of a gustav service.
- **Client:** A gustav service that calls `hostops` through the client library.
- **Caller:** The process that connects to the socket of `hostops` and sends a request.
- **Deployer:** The person or the agent that deploys the containers and writes the grants files.
- **Grant:** The permission of a client to call one method of `hostops`. It has the name of the method.
- **Grant entry:** One item of the grant of a method. It gives the values of the power arguments that it allows.
- **Grants file:** A file with the grants of one client, in the deploy folder of the client.
- **Power argument:** An argument of a request that a grant entry must cover.
- **Free argument:** An argument of a request that is not in the grants.
- **Deploy folder:** The compose working folder of a client on the target host.
- **Deploy root:** The folder of the deployer that holds the deploy folders.
- **Fixed constraints:** The settings of each container that `hostops` creates. No grant and no configuration changes them.
- **Image mount:** A mount of a `containers.run` request with the source `image:<id>`. The container gets a tar file of the image.
- **Stream method:** A method that sends the notifications `stream.data`, then the response.
- **Host job:** A slow operation that `hostops` runs in a transient systemd unit.
- **Audit line:** The journald line that `hostops` writes for each request.

## 1. Constraints

### 1.1 Design constraints

- **DC-01** — The operations need Docker and APT. Thus `hostops` runs as root.
- **DC-02** — The Docker Engine must see the tar file of an image mount. A private `/tmp` of the unit is not visible to
  the Docker Engine.
- **DC-03** — pip in the postinst installs the runtime dependencies. It needs access to github.com and pypi.org.

### 1.2 Constraint map

| Constraint | DESIGN items |
| --- | --- |
| C-01 | 3, 6.1, 8.3 |
| C-02 | 8.1 |
| C-03 | 5.1, 9.3 |
| C-04 | 9.2, 9.4 |
| C-05 | 6.1, 8.2 |
| DC-01 | 4, 9.2 |
| DC-02 | 5.1, 8.3 |
| DC-03 | 9.4 |

## 2. Architecture choices

### AC-01 — Caller identification by the kernel and the Docker Engine

- **Scenarios:** QAS-003
- **Requirements:** none
- **ADRs:** none

A caller gives no identity and no secret in a request. The RPC server of `peercred-rpc` identifies the caller of each
connection from facts of the kernel and of the Docker Engine. `hostops` has no other implementation of the identification.

```mermaid
sequenceDiagram
    participant C as Client library
    participant H as hostops
    participant E as Docker Engine
    C->>H: connect to the socket
    H->>H: get the process, the UID and the GID of the peer from the kernel
    H->>H: get the container of the process from its cgroup
    H->>E: inspect the container
    E-->>H: state, user, security options, labels
    H->>H: refuse the caller, or take the service and the deploy folder from the compose labels
    C->>H: request
    H-->>C: response, or the error -32001 for a refused caller
```

The RPC server refuses the caller in these cases:

- The peer process has the UID 0 or the GID 0.
- The peer process is not in a Docker container, e.g. a host process.
- The container does not run, or its root file system is writable.
- The container runs as root, or it adds the group 0.
- The container has neither `no-new-privileges` nor a drop of all capabilities.
- The container has the label `gustav.hostops.caller`: `hostops` created it.
- The container has no compose labels.

A process that `docker exec` starts in a container gets the identity of that container. Thus a caller needs
`no-new-privileges` or no capabilities: a process that gets root in the container is refused.

## 3. System context (C4 level 1)

System boundary: inside are `hostops` and the client library. Near but outside are the library `peercred-rpc`,
the grants files in the deploy folders, the Docker Engine, systemd and APT.

```mermaid
flowchart TD
    C[Service container<br/><i>gustav_agent_broker, gustav_security_scanner</i>] -->|host operations, JSON-RPC, Unix socket| S[gustav_hostops<br/><i>this system</i>]
    D[Deployer<br/><i>person or agent</i>] -->|writes| G[(Grants files<br/><i>in the deploy folders</i>)]
    S -->|reads| G
    S -->|inspects, creates and controls containers, Engine API| E[Docker Engine<br/><i>external system</i>]
    S -->|starts transient units, systemd-run| Y[systemd<br/><i>external system</i>]
    Y -->|runs apt-get in a transient unit| A[APT<br/><i>external system</i>]
    class D,G,Y,A external
```

- **Service container:** a gustav service. It calls `hostops` through the client library.
- **Deployer:** deploys the containers and writes the grants files through `prepare.sh`.
- **Docker Engine:** gives the labels and mounts of the callers, and runs the containers that `hostops` creates.
- **Grants files:** the grants of each client, in its deploy folder.
- **systemd:** runs the slow operations in transient units.
- **APT:** the package manager of the target host.

## 4. Containers (C4 level 2)

```mermaid
flowchart TD
    subgraph C[Service container]
        L[Client library<br/><i>Python, gustav_hostops_client</i>]
    end
    L -->|JSON-RPC 2.0, /run/gustav/hostops.sock| H
    subgraph S[gustav_hostops]
        H[hostops<br/><i>Python, peercred-rpc, systemd unit, root</i>]
    end
    H -->|inspects, creates, controls containers, Engine API| E[Docker Engine]
    H -->|reads| G[(Grants files<br/><i>in the deploy folders</i>)]
    H -->|starts transient units, systemd-run| Y[systemd]
    H -->|audit lines| J[(journald)]
```

- **hostops:** identifies each caller and does the operations that the grants of the caller allow. It runs as root: see DC-01.
  Its code is Python, in `src/gustav_hostops/`, with the start file `src/main.py`.
- **Client library:** the typed client of each method of the protocol, blocking and with asyncio. It has no
  dependencies. The wheel `gustav-hostops-client` holds it. A verified fake for the tests of a client is in it.
  Its code is Python, in `src/gustav_hostops_client/`.
- **Grants files:** `hostops-grants.yaml` and `hostops-grants.override.yaml` in the deploy folder of each client.
  See section 8.1.

## 5. Components (C4 level 3)

### 5.1 hostops

```mermaid
flowchart TD
    subgraph H[hostops]
        RS[RPC server<br/><i>peercred-rpc</i>] --> ME[Methods]
        ME --> CR[Container runner]
        CR --> IE[Image exporter]
        ME --> HJ[Host job runner]
        ME --> EW[Event watcher]
        ME --> CC[Container control]
        ME --> PG[Path guard<br/><i>peercred-rpc</i>]
        CR --> PG
    end
    RS -->|inspect, events, Engine API| E[Docker Engine]
    RS -->|reads| G[(Grants files)]
    CR -->|create, start, attach, Engine API| E
    IE -->|export image, Engine API| E
    EW -->|events, Engine API| E
    CC -->|start, stop, restart, copy file, Engine API| E
    PG -->|mounts of the containers| RS
    HJ -->|transient units, systemd-run| Y[systemd]
```

- **RPC server:** the server of `peercred-rpc`. It accepts the connections on the socket of the socket unit,
  identifies each caller, reads the grants of the caller, writes the audit lines and gives each request to its
  method. Its configuration comes from the configuration file: see section 8.3. It refuses each caller container
  with the label `gustav.hostops.caller`. See AC-01 and KF-01.
- **Methods:** one JSON-RPC method for each operation. A method reads its parameters and checks them against one
  grant entry. Then it gives the request to its component.
- **Container runner:** creates the containers of `containers.run`. It applies the fixed constraints of section
  6.1. It pulls a missing image of a granted repository. See KF-02. At the start of `hostops`, it removes each
  container with the label `gustav.hostops.caller`: the containers of a former run.
- **Image exporter:** exports an image to a tar file of mode `0444` for a mount source `image:<id>`. It deletes
  the file when the container stops.
  - The file is in the state folder of the unit, `/var/lib/gustav-hostops/exports/`: see DC-02.
  - It exports each image once for each request, by its full image ID. Two mount sources with different prefixes
    of one ID get the same file.
  - At the start of `hostops`, it deletes each tar file of a former run.
- **Host job runner:** runs the slow operations in transient systemd units: `compose.update_services`,
  `deploy.run_script`, `packages.upgrade` and `packages.autoremove`.
  - It starts each job with `systemd-run --wait --pipe --collect` and stdin from `/dev/null`. The unit stops after
    `JOB_TIMEOUT_S` (3600 s).
  - It keeps the last `JOB_OUTPUT_MAX` (1 MiB) of stdout and stderr together.
- **Event watcher:** sends the Docker events of a granted container to a caller of `containers.watch`. It removes
  the command line from each `exec` event. See "Events" in section 6.1.
- **Container control:** starts, stops and restarts a granted container. A stop and a restart wait
  `STOP_TIMEOUT_S` (30 s) before Docker kills the container. It reads a granted file from a container.
- **Path guard:** the path guard of `peercred-rpc` in the context of each request. It checks each host path that
  `hostops` reads, runs or gives to a container: no link, the file type, the owner, no write access for other
  users, and no writable mount of a container, also of a stopped one. With the option "parents", it also checks
  each parent folder up to `/`: no link, no write access for other users, and the owner root or the expected
  owner. It uses the mount list of the RPC server; the check of a `containers.run` mount source reads a new
  list from the Docker Engine. `hostops` has no other implementation of these checks.

### 5.2 Client library

- **Client:** the interfaces `HostOps` (blocking) and `AsyncHostOps` (asyncio), with one method for each method of
  the protocol. The presets `hostops_client()` and `async_hostops_client()` give a client on a socket path.
  - Each call opens its own connection and sends one request.
  - A stream method gives a stream object: an iterator of the notifications, then the exit code of
    `containers.run`. A close of the stream closes the connection.
  - Each error is a `HostOpsError`: `NotGrantedError`, `FailedError`, `InvalidParamsError`, `TransportError` or
    `ProtocolError`. The error class gives the JSON-RPC error code, a transport error or a
    protocol error.
  - The client has these time limits: `CLIENT_CONNECT_TIMEOUT_S` (10 s), `CLIENT_REQUEST_TIMEOUT_S` (60 s),
    `CLIENT_JOB_TIMEOUT_S` (7500 s) and `CLIENT_RUN_MARGIN_S` (300 s). `containers.watch` has no time limit.
- The client has no dependencies. It does not use the code of `hostops`.
- **Fake:** `gustav_hostops_client.fake`: a fake client on an in-memory host state. It checks the parameters as
  the daemon does. The contract tests run the same tests against the fake and against the real client with
  `hostops`.

## 6. Interfaces

### 6.1 Container interfaces

The protocol document `hostops.openrpc.json` defines each method, its parameters, its result and its errors. This section adds the behaviour of `hostops` that the document leaves open.

These rules apply to each method:

- Identify the caller as AC-01 and KF-01 show. Refuse each caller that is not a container of a compose project.
- Read the grants of the caller as KF-01 shows: see "Callers and grants" below. The grant of a method has the name of the method.
- Allow a request only if one single grant entry of the method covers all its power arguments. Entries never
  combine.
- Free arguments are not in the grants. A client can change them without a grant change.
- Write one audit line for each request. See section 8.4.
- Give each refusal the same error, `-32001`: an unknown caller, a tampered grants file and a missing grant. Write
  the reason of the refusal only into the audit line.
- Give `-32602` to a request with an unknown parameter, or a parameter of a wrong type or value. Check the
  parameters before the grants.
- Give `-32002` to a granted request that the daemon cannot do, e.g. a Docker error.

A client service needs these settings:

- Run the container as `gustav`, with `no-new-privileges` and a read-only root file system.
- Mount `/run/gustav` read-only at `/run/gustav`.
- Open its own connection for each call. Keep the connection of a stream method open until the end of the stream.

| Container | Method | Description |
| --- | --- | --- |
| hostops | `containers.list` | Return the containers of the host, also the stopped ones. Remove `Env` at each depth. The grant `{}` allows the method. |
| hostops | `images.list` | Return the images of the host. Remove `Env` at each depth. The grant `{}` allows the method. |
| hostops | `containers.watch` | Send the Docker events of the requested container until the client closes the connection. The grant entry gives one container name. Write the audit line before the first event. Remove the command line from each `exec` event: see "Events" below. Give `-32002` if the Docker events stop while the client is connected. |
| hostops | `containers.control` | Start, stop or restart a container. The grant entry gives the container name. The name must be the exact container name, not an ID prefix. A container that does not exist gives `-32002`. |
| hostops | `containers.run` | Create and start a container, send its stdout and stderr, then give its exit code. See KF-02. |
| hostops | `containers.read_file` | Return the content of one file in a container, up to `READ_FILE_SIZE_MAX` (1 MiB). The grant entry gives a (container, path) pair. The path must be absolute and normalized. Refuse a path that is not a regular file, e.g. a link. |
| hostops | `compose.update_services` | Pull the images of the services of a compose project and recreate the services from the compose files of the project. The grant entry gives a project, or `*` for all projects. Run two transient units: `docker compose pull`, then `docker compose up --detach --no-deps` if the pull succeeds. The option `--no-deps` keeps the other services of the project as they are. See "Compose projects" below. |
| hostops | `deploy.run_script` | Run `<folder>/deploy.sh` of a deploy folder. The grant entry gives the folder. Start the script as root in a transient unit. The script runs itself again as the owner of the folder. See "Deploy scripts" below. |
| hostops | `packages.upgrade` | Run `apt-get update`, then `apt-get install --only-upgrade -y` for the requested packages, in one transient unit. Run the install only if the update succeeds. Use the apt options of "Package jobs" below. The grant `{}` allows the method. Give the exit code, the output and `reboot_required`. |
| hostops | `packages.autoremove` | Run `apt-get autoremove --purge -y` in a transient unit. It removes each package that apt marks as removable, e.g. old kernels. Use the apt options of "Package jobs" below. The grant `{}` allows the method. Give the exit code, the output and `reboot_required`. |

#### Callers and grants

`peercred-rpc` identifies the caller of each connection (AC-01) and reads its grants (KF-01). `hostops` gives it these
values:

- The daemon name `hostops`: the grants files are `hostops-grants.yaml` and `hostops-grants.override.yaml`.
- The refused label `gustav.hostops.caller`: a container that `hostops` created cannot call `hostops`.
- The deploy root and the pattern of the grants folder from the configuration file. The default pattern is the
  compose working folder of the caller.
- A method with the grant form "flag" for `containers.list`, `images.list`, `packages.upgrade` and
  `packages.autoremove`. Each other method has a list of entries. `hostops` checks each entry when the server
  reads the grants file. An entry that is not valid makes the complete file not valid.

`peercred-rpc` refuses each request of a caller in these cases:

- The grants folder is not in `deploy_root`, is a link, or another user can write it.
- A grants file is a link, belongs to a user other than the owner of the folder, or another user can write it.
- A grants file is not valid, e.g. it has an unknown method.
- A container has a writable mount of a grants file, of the grants folder or of a parent of it.

A changed grants file takes effect at the next request.

#### Fixed constraints of containers.run

The fixed constraints apply to each container that `hostops` creates. No grant and no configuration changes them:

- Make the root filesystem read-only.
- Drop all capabilities. Set `no-new-privileges`.
- Do not use `--privileged`, devices, or the host PID, IPC, UTS or network namespace. Use a private IPC and cgroup
  namespace.
- Refuse the network `host` and each network `container:<name>`. A request without a network gets the network
  `none`.
- Never run as root. Refuse UID 0 and GID 0, also from a grant entry. The default user is the UID and the GID of
  the caller. The container always gets an explicit `<uid>:<gid>`.
- Make each bind mount non-recursive. Mount each `image:` source read-only.
- Mount each `tmpfs` path with the options `rw,nosuid,nodev`.
- Use the entrypoint of the image.
- Set the labels only in `hostops`. Set the label `gustav.hostops.caller` to `<service>@<deploy folder>` of the
  caller. Use it to count the containers of a caller and to remove the containers after a restart of `hostops`.
- Limit the memory to `RUN_MEMORY_MAX` (2 GiB) without swap. Limit the CPUs to `RUN_CPUS_MAX` (2 CPUs).
- Limit the process count to `RUN_PIDS_MAX` (256).
- Limit the containers of a caller to `RUN_CONCURRENT_MAX` (1). The Docker Engine counts them: each container
  with the label `gustav.hostops.caller=<caller>` that did not stop. A lock for each caller keeps two requests of
  one caller from both passing the count.
- Use the log driver `none`. The output goes to the caller only through the attach to the container.
- Copy no proxy configuration of the Docker client of root into the container.
- Stop the container after `timeout_s`. The default is `RUN_TIMEOUT_DEFAULT` (900 s). Stop it also when the
  caller closes the connection.
- Remove the container and its anonymous volumes after the run.
- Refuse a host mount source in `/run`. Do this check after the grant check. Use the real path of the source:
  follow each link, e.g. `/var/run` becomes `/run`. Refuse the real path `/run` and each real path in `/run/`.
- Refuse the host mount source `/` if `root_bind_unsafe` is true. `hostops` sets `root_bind_unsafe` one time at
  its start, and logs a warning:
  - if `/` and `/run` have the same device ID, i.e. `/run` is not a separate mount;
  - if the real path of the Docker socket or of the containerd socket is not in `/run`.

  A non-recursive bind of `/` does not show the separate mounts below it. Thus it does not show the sockets and
  `/run/gustav` in the tmpfs `/run`.
- Check each host mount source with the path guard. Refuse a source that is a link, that is not a file or a
  folder, or that a user other than its owner can write. Refuse it if a container can write it, or a parent of
  it, through a mount. Such a container can put a link in place of the source after the check, before Docker
  resolves the source. A missing source is no refusal: the Docker Engine refuses it. The check reads the
  mounts from the Docker Engine, not from the cache of the server. Do the check, the creation and the start under
  one lock of `hostops`.

A container that `hostops` creates has the label `gustav.hostops.caller`. Thus it cannot call `hostops` (AC-01).

Read each `containers.run` grant entry as "can run any code with this image, user, network and mounts". A client
can give any arguments to the image.

#### Events

Docker writes the command line of `docker exec` into the action of each `exec` event, e.g.
`exec_start: <command>`. A command line can contain a secret. Thus `containers.watch` changes each `exec` event:

- Keep only the part of the action before the `:`, e.g. `exec_start`. Do the same for the old field `status`.
- Keep only the attributes `name`, `image`, `execID` and `exitCode`. Remove each attribute value that contains the
  command line.

#### Package jobs

`packages.upgrade` and `packages.autoremove` run apt with these options:

- the environment `DEBIAN_FRONTEND=noninteractive`;
- the environment `NEEDRESTART_MODE=l` and `NEEDRESTART_SUSPEND=1`: `needrestart` only lists the services to
  restart, and does not run during the job;
- the apt option `-o DPkg::Lock::Timeout=<APT_LOCK_TIMEOUT_S>`: wait `APT_LOCK_TIMEOUT_S` (900 s) for a lock of apt
  or `dpkg`, e.g. of `unattended-upgrades`. `apt-get update` gets this option too;
- the `dpkg` options `--force-confdef` and `--force-confold`: keep a changed configuration file of the host.

The package names of `packages.upgrade` are arguments of the command, not shell text.

After the unit stops, `reboot_required` is `true` if the file `/run/reboot-required` exists on the host. apt
writes this file when an installed package needs a reboot. The method never reboots the host.

#### Compose projects

`compose.update_services` finds the folder and the compose files of a project in the labels of its containers.
It ignores each container with the label `gustav.hostops.caller`: the image of such a container can give compose
labels. The containers of the project must agree on the folder and the files.

The method refuses the request in these cases:

- The path guard refuses the project folder: a link, write access for other users, or a writable container mount.
- The path guard refuses a compose file, with its parents: see "Deploy scripts" below for the checks.
- A compose file has `include`, or a service with `extends` of another file. `hostops` does not check the files
  that they name.
- The path guard refuses an env file, with its parents, as a compose file. The env files are the `.env` of the
  folder and each `env_file` of a service. For a missing env file, the guard checks the deepest existing parent
  folder, with the owner of the project folder.
- A variable of an `env_file` path cannot be resolved from the `.env` of the folder. A literal `$` in the path is
  refused too.

A missing env file is no refusal. A relative `env_file` path is relative to the project folder. Also check the
path relative to the folder of its compose file, if that file exists. A compose file or an env file has a maximum
of `COMPOSE_FILE_SIZE_MAX` (1 MiB).

#### Deploy scripts

`deploy.run_script` runs the script as root. Thus the method checks the folder and `deploy.sh` with the path guard
and its option "parents". It refuses the request in these cases:

- The folder or `deploy.sh` is a link, or `deploy.sh` is not a regular file.
- `deploy.sh` has an owner other than the owner of the folder.
- A user other than its owner can write the folder, `deploy.sh` or a parent folder.
- A parent folder is a link, or its owner is not root and not the owner of the folder.
- A container has a writable mount of the folder, of `deploy.sh` or of a parent of them.
- The owner of `deploy.sh` cannot execute it.

#### Known limits

The checks of the owner and the write bits do not read POSIX ACLs. An ACL can give write access to another user.
Do not set ACLs on the deploy folders, the grants files, the compose files, the env files and `deploy.sh`.

### 6.2 Component interfaces

| Component | Interface | Used by |
| --- | --- | --- |
| RPC server | Accept a connection, identify the caller, read the grants, give each request to its method, write the audit line | systemd socket |
| Methods | Check the parameters and one grant entry, do the request, give the result | RPC server |
| Container runner | Run a checked `containers.run` request and send its output | Methods |
| Image exporter | Give a read-only tar file of an image, and delete it | Container runner |
| Host job runner | Run a command in a transient systemd unit and give its output and exit code | Methods |
| Event watcher | Send the events of one container | Methods |
| Container control | Start, stop or restart a container. Read a file from a container | Methods |
| Path guard (`peercred-rpc`) | Check a host path and, as an option, its parents. Give the owner of the path | Methods, container runner |
| Client | One call for each method of the protocol, blocking or with asyncio | Client services |

## 7. Key flows

### KF-01 — Request of a caller

- **Story, requirements or operations:** `containers.list`, `images.list`, `containers.watch`, `containers.control`, `containers.run`, `containers.read_file`, `compose.update_services`, `deploy.run_script`, `packages.upgrade`, `packages.autoremove`

```mermaid
sequenceDiagram
    participant C as Client library
    participant H as hostops
    participant E as Docker Engine
    participant G as Grants files
    participant J as journald
    C->>H: connect, then send a request
    H->>E: inspect the container of the caller (AC-01)
    H->>H: check the parameters
    H->>G: read the grants files of the caller
    H->>H: check one grant entry of the method
    alt the request is allowed
        H->>H: do the request
        H->>J: audit line with the result
        H-->>C: result, or the error -32002
    else the request is refused
        H->>J: audit line with the reason
        H-->>C: error -32001, or -32602 for a parameter that is not valid
    end
```

### KF-02 — containers.run

- **Story, requirements or operations:** `containers.run`

```mermaid
sequenceDiagram
    participant C as Client library
    participant H as hostops
    participant E as Docker Engine
    C->>H: containers.run request
    H->>H: identify caller, read grants (KF-01), check one grant entry
    H->>E: pull image (if missing)
    H->>E: export image for each image: mount source
    H->>E: create container with the fixed constraints
    H->>E: start container
    E-->>H: stdout, stderr
    H-->>C: stream.data notifications
    E-->>H: exit code
    H-->>C: response with exit_code
    H->>E: remove container, delete tar files
```

Before the match, apply the fixed constraints of section 6.1 that the request shows: the network and the user.
After the match, check the host mount sources against `/run` (section 6.1).

The grant entry matches the request when all these are true:

- The repository of `image` is exactly the repository of the entry. Each tag and each digest of it is allowed. A
  longer repository name with the same start is another repository.
- `user` matches:
  - no `user`, or the UID and the GID of the caller: the container gets the UID and the GID of the caller;
  - else exactly the `user` of the entry: the container gets that UID, and the GID of the entry or of the caller.
- `network` is in the networks of the entry.
- Each mount source is a source of the entry. A sub-folder of a source is another source. The mode is the mode of
  the entry, or read-only under a read-write entry.
- A mount source `image:<id>` needs a source `image:*` in the entry, and the mode `ro`. `<id>` is an image ID or a
  prefix of it with at least 12 hex digits. It must be an existing image.
- `timeout_s` is not more than the `max_timeout_s` of the entry.

The first matching entry gives the user. Then the container runner pulls a missing image and exports the image
mounts. Then it does these steps under its locks:

1. Count the containers of the caller.
2. Check the host mount sources with the path guard.
3. Create the container, attach to it and start it.

### KF-03 — Host job

- **Story, requirements or operations:** `compose.update_services`, `deploy.run_script`, `packages.upgrade`, `packages.autoremove`

The flow of `compose.update_services`, `deploy.run_script`, `packages.upgrade` and `packages.autoremove`. The diagram
shows `packages.upgrade`.

```mermaid
sequenceDiagram
    participant C as Client library
    participant H as hostops
    participant Y as systemd
    participant A as APT
    C->>H: packages.upgrade request
    H->>H: identify caller, read grants (KF-01), check the parameters and the grant
    H->>Y: start a transient unit with systemd-run, wait for it
    Y->>A: run apt-get update, then apt-get install --only-upgrade
    A-->>Y: exit code, output
    Y-->>H: exit code, end of the output
    H-->>C: response with exit_code, output and reboot_required
```

## 8. Data model

### 8.1 Grants files

Each client has two levels of grants files:

| File | Place | Content |
| --- | --- | --- |
| `hostops-grants.yaml` | Client project, beside `compose.yaml` | Grants that do not depend on the host. A host path is an `.env` variable. |
| `hostops-grants.override.yaml` | Deployment project, beside `compose.override.yaml` | Grants that depend on the host. |

`prepare.sh` copies both files into the deploy folder and replaces the variables with the values of `.env`. The
entries of the override file add to the entries of the base file.

One key for each method. The value is a list of entries, or `{}` for a method without power arguments:

```yaml
containers.run:
  - image: <repository>            # each tag and digest is allowed
    user: <uid>[:<gid>]            # optional; default: the UID of the caller; never 0
    networks: [<network>]
    mounts:
      - {source: <host path>, mode: ro | rw}
      - {source: "image:*", mode: ro}
    max_timeout_s: <seconds>
containers.list: {}
images.list: {}
containers.watch:
  - {container: <name>}
containers.control:
  - {container: <name>}
containers.read_file:
  - {container: <name>, path: <path in the container>}
compose.update_services:
  - {project: <project name> | "*"}
deploy.run_script:
  - {folder: <deploy folder>}
packages.upgrade: {}
packages.autoremove: {}
```

### 8.2 Requests and responses

The protocol document `hostops.openrpc.json` gives each request, result, notification and error. A stream method sends the notifications `stream.data`, then the response. `containers.watch` has no
response, except an error (section 6.1). The connection closes after a stream method.

### 8.3 Configuration and files on the target host

The configuration file `/etc/gustav-hostops/hostops.yaml` is a YAML mapping with these keys. Other keys are errors.
The option `--config` of the daemon gives another file.

| Key | Required | Default | Meaning |
| --- | --- | --- | --- |
| `deploy_root` | yes | none | The grants folder of each caller must be in this folder: the deploy root of the deployer, e.g. `/home/<deployer>/containers`. An absolute normalized path. |
| `grants_folder` | no | `{deploy_folder}` | The pattern of the grants folder of a caller. Fields: `{deploy_root}`, `{deploy_folder}`, `{project}`, `{service}`. `peercred-rpc` defines them. |
| `socket` | no | none | An absolute normalized path binds a new socket, e.g. `/run/gustav/hostops.sock`. Without it, the daemon takes the socket of the socket unit. |
| `exports` | no | `/var/lib/gustav-hostops/exports` | The folder of the image tar files of `containers.run`. See DC-02. An absolute normalized path. |
| `docker_url` | no | `unix:///run/docker.sock` | The Docker Engine API. |
| `limits` | no | each limit has its default | The limits of the server: a mapping with the keys below. Each key is optional. |
| `limits.request_size_max` | no | `REQUEST_SIZE_MAX` (65536 bytes) | Section 11. |
| `limits.connections_max` | no | `CONNECTIONS_MAX` (64 connections) | Section 11. |
| `limits.caller_connections_max` | no | `CALLER_CONNECTIONS_MAX` (16 connections) | Section 11. |
| `limits.idle_timeout_s` | no | `CONNECTION_IDLE_TIMEOUT_S` (60 s) | Section 11. |
| `limits.grants_file_size_max` | no | `GRANTS_FILE_SIZE_MAX` (1048576 bytes) | Section 11. |

| Path | Owner, mode | Content |
| --- | --- | --- |
| `/opt/gustav-hostops/` | root, not writable by others | Code (`src/`), `requirements.txt`, `packaging/create-user.sh` and venv (`.venv/`) of the daemon. Readable by all users, so that a host scan covers it. |
| User and group `gustav` | system user, locked password, home `0750` | The user of the client containers and the group of the socket. `packaging/create-user.sh` makes them. It stops if `gustav` is in the group `docker`, `sudo` or `admin`. The package owns them. |
| `/etc/gustav-hostops/hostops.yaml` | root | The configuration. |
| `/usr/lib/systemd/system/gustav-hostops.service`, `gustav-hostops.socket` | root | The units. |
| `/usr/lib/tmpfiles.d/gustav-hostops.conf` | root | The tmpfiles entry of `/run/gustav`. A file of the same name in `/etc/tmpfiles.d/` replaces it. |
| `/run/gustav/` | root:gustav, `0750` | The folder of the sockets of the gustav host daemons. This project owns it. Other daemons put their sockets into it through their configuration. The socket `hostops.sock` has mode `0660` and group `gustav`. |
| `/var/lib/gustav-hostops/exports/` | root, `0700` | The image tar files of `containers.run`. |
| `<deploy folder>/hostops-grants*.yaml` | deployer | The grants of a client. |

### 8.4 Audit line

`peercred-rpc` writes one journald line for each request: `AUDIT <JSON object>` on stdout of the daemon. Read the
lines with `journalctl -u gustav-hostops.service | grep AUDIT`. The
object has the keys `time`, `daemon`, `op`, `caller`, `details` and `result`. `hostops` adds these details:

- the power arguments and the free arguments that are not secret;
- the exit code of a job or a container, and `reboot_required` of an apt job;
- for a refusal or a failure: the reason.

The line never contains an `env` value.

## 9. Deployment

### 9.1 Target environment

| Item | Value |
| --- | --- |
| Hardware | ASUS NUC 15 (NUC15CRSU5), Intel Core Ultra 5 225H, 30 GiB RAM |
| OS | Ubuntu 26.04.1 LTS, kernel 7.0 |
| systemd | 259 |
| Container runtime | Docker 29.1.3, containerd image store, cgroup v2 with the systemd driver |
| `/proc` | Mounted without `hidepid` |

### 9.2 Units

| Unit | User | Main settings |
| --- | --- | --- |
| `gustav-hostops.service` | root | `CapabilityBoundingSet=CAP_DAC_READ_SEARCH`, `NoNewPrivileges=yes`, `ProtectSystem=strict`, `ProtectHome=read-only`, `StateDirectory=gustav-hostops` with mode `0700`, `PrivateTmp=yes`, `SystemCallFilter=@system-service`, `IPAddressDeny=any`, `LimitCORE=0`. The slow operations run in transient units without this hardening. |
| `gustav-hostops.socket` | — | Makes the socket `/run/gustav/hostops.sock`: `SocketMode=0660`, `SocketGroup=gustav`. The socket stays when the daemon restarts. |

The service unit also sets `PrivateDevices=yes`, `ProtectKernelTunables=yes`, `ProtectKernelModules=yes`,
`ProtectKernelLogs=yes`, `ProtectControlGroups=yes`, `ProtectClock=yes`, `ProtectHostname=yes`,
`RestrictNamespaces=yes`, `RestrictRealtime=yes`, `RestrictSUIDSGID=yes`, `LockPersonality=yes`, `UMask=0077`,
`RestrictAddressFamilies=AF_UNIX` and `SystemCallArchitectures=native`.

- `CAP_DAC_READ_SEARCH` lets `hostops` read the grants files, the compose files, the env files and `deploy.sh` of
  other users. `ProtectHome=read-only` lets it see them.
- The containers mount `/run/gustav` read-only. A read-only mount does not prevent a connection to a socket.

### 9.3 Dependencies

| Dependency | Container | Use |
| --- | --- | --- |
| Python 3.12 to 3.14 (`python3`, `python3-venv`), own venv | hostops | Runtime |
| Python 3.11 or later | client library | Runtime |
| `peercred-rpc` | hostops | RPC server, peer identification, grants loader, path guard, audit log |
| Docker Engine API | hostops | Operations |
| Docker SDK for Python | hostops | Engine API |
| PyYAML (`safe_load` only) | hostops | Compose files, configuration |
| `systemd-run` | hostops | Transient units |
| Docker CLI with the Compose plugin | hostops | Compose operations, in a transient unit |
| `apt-get` | hostops | Package operations, in a transient unit |

### 9.4 Installation

The apt package `gustav-hostops` installs `hostops`. `packaging/build-deb.sh` builds it, and the workflow
`release-deb.yml` publishes it. The package has the architecture `all` and needs `python3` (3.12 to 3.14),
`python3-venv`, `systemd` and `docker.io` or `docker-ce`. Section 8.3 gives its files.

| Maintainer script | Action |
| --- | --- |
| `postinst configure` | Makes `/opt/gustav-hostops/.venv` with `python3 -m venv`. Makes it again if its Python version is not the version of `python3`. Installs `requirements.txt` with pip; a pip failure stops the postinst. Runs `create-user.sh` and `systemd-tmpfiles --create`. If systemd runs: `systemctl daemon-reload`. Then, if `/etc/gustav-hostops/hostops.yaml` exists, enables and restarts the socket unit and the service unit; a failed restart gives a warning. Else it prints the steps of the configuration. |
| `prerm remove` | Stops and disables the units. Deletes the `__pycache__` folders in `/opt/gustav-hostops/src/`. |
| `postrm remove` | Deletes `/opt/gustav-hostops/.venv` and the empty folders of `/opt/gustav-hostops/`. |
| `postrm purge` | Also deletes `/var/lib/gustav-hostops/`. The configuration in `/etc/gustav-hostops/` and the user `gustav` stay. |

The postinst does not write the configuration: only the administrator gives `deploy_root`. Without systemd, e.g.
in a container, the postinst does not use `systemctl`.

- `requirements.txt` pins the wheel of `peercred-rpc` by the URL of its GitHub release. See DC-03.
- `packaging/build-deb.sh [OUT_DIR]` builds the package without root. The default `OUT_DIR` is `dist/`.

Install the daemon on the target host with these steps:

1. Add the apt source and install the package:

   ```bash
   echo 'deb [trusted=yes] https://npstash.github.io/apt stable main' | sudo tee /etc/apt/sources.list.d/npstash.list
   sudo apt update
   sudo apt install gustav-hostops
   ```

2. Write `/etc/gustav-hostops/hostops.yaml` with the keys of section 8.3. Give the deploy root of the deployer in
   `deploy_root`.
3. Enable and start the units: `sudo systemctl enable --now gustav-hostops.socket gustav-hostops.service`.
4. Check the daemon with `systemctl status gustav-hostops.service`.

The client library is the wheel `gustav-hostops-client` of `pyproject.toml`. A client project pins the wheel by the
URL of its GitHub release in its `requirements.txt`.

Each tag starts a release workflow. The releases are immutable.

| Tag | Workflow | Release files |
| --- | --- | --- |
| `gustav-hostops-vX.Y.Z` | `release-deb.yml` | `gustav-hostops_X.Y.Z_all.deb`, `SHA256SUMS` |
| `gustav-hostops-client-vX.Y.Z` | `release-client.yml` | `gustav_hostops_client-X.Y.Z-py3-none-any.whl`, `SHA256SUMS` |

- The version of the tag must be the version of `packaging/VERSION` or of `pyproject.toml`.
- Each workflow runs the tests on Python 3.12 and 3.14 first.
- `release-deb.yml` installs the package in `ubuntu:24.04` and `ubuntu:26.04` containers, checks it and purges it.
  It creates the release only after these checks.

### 9.5 Test phases

`./run.sh test` makes the venv `.venv/`, installs the dependencies and runs the static analysis and the automatic
tests. It measures the line coverage of `src/` and writes the detailed report into `.local_assets/coverage/`.

| Phase | Folder or tool |
| --- | --- |
| Static analysis | mypy on `src/`, `tests/` and `conftest.py` |
| Unit and integration tests | `tests/` |
| QAS tests | None: the project has no automatic test of a scenario |
| Manual tests | No folder: a person does them |

## 10. Open issues

- **DESIGN-OI-01** — Verify after the installation: the output of `containers.run` reaches the caller with the log driver
  `none`.
- **DESIGN-OI-02** — Verify after the installation: `hostops` logs no warning about `root_bind_unsafe` at its start.
  `/run` is a separate mount in its unit, and the sockets are in `/run`.
- **DESIGN-OI-03** — Verify after the installation: `apt-get update` waits for the lock of the package lists with
  `DPkg::Lock::Timeout`.
- **DESIGN-OI-04** — Verify after the installation: a host scan as `gustav` finds almost the same packages as a scan as
  root.

## 11. Default values

| Name | Default | Unit | Configuration key | Meaning |
| --- | --- | --- | --- | --- |
| `READ_FILE_SIZE_MAX` | 1048576 | bytes | n/a (constant) | Largest file of `containers.read_file` |
| `RUN_MEMORY_MAX` | 2147483648 | bytes | n/a (constant) | Memory limit of a container of `containers.run` |
| `RUN_PIDS_MAX` | 256 | processes | n/a (constant) | Process limit of a container of `containers.run` |
| `RUN_CPUS_MAX` | 2 | CPUs | n/a (constant) | CPU limit of a container of `containers.run` (`NanoCpus`) |
| `RUN_CONCURRENT_MAX` | 1 | containers | n/a (constant) | Running containers of `containers.run` for each caller |
| `RUN_TIMEOUT_DEFAULT` | 900 | s | n/a (constant) | Timeout of `containers.run` when the request gives none |
| `REQUEST_SIZE_MAX` | 65536 | bytes | `limits.request_size_max` | Largest request line |
| `CONNECTION_IDLE_TIMEOUT_S` | 60 | s | `limits.idle_timeout_s` | Time limit of one request line, from its start |
| `CONNECTIONS_MAX` | 64 | connections | `limits.connections_max` | Connections of the daemon at the same time |
| `CALLER_CONNECTIONS_MAX` | 16 | connections | `limits.caller_connections_max` | Connections of one caller container at the same time |
| `GRANTS_FILE_SIZE_MAX` | 1048576 | bytes | `limits.grants_file_size_max` | Largest grants file |
| `COMPOSE_FILE_SIZE_MAX` | 1048576 | bytes | n/a (constant) | Largest compose file or env file of `compose.update_services` |
| `JOB_TIMEOUT_S` | 3600 | s | n/a (constant) | `RuntimeMaxSec=` of a transient unit of `hostops` |
| `JOB_OUTPUT_MAX` | 1048576 | bytes | n/a (constant) | End of the job output in the result of a host job |
| `STOP_TIMEOUT_S` | 30 | s | n/a (constant) | Wait of a stop or restart of `containers.control` before Docker kills the container |
| `APT_LOCK_TIMEOUT_S` | 900 | s | n/a (constant) | Wait of apt for a lock of apt or `dpkg` in `packages.upgrade` and `packages.autoremove` (`DPkg::Lock::Timeout`) |
| `CLIENT_CONNECT_TIMEOUT_S` | 10 | s | parameter of the client | Time limit of the connection to the socket |
| `CLIENT_REQUEST_TIMEOUT_S` | 60 | s | parameter of the client | Time limit of `containers.list`, `images.list`, `containers.control` and `containers.read_file` |
| `CLIENT_JOB_TIMEOUT_S` | 7500 | s | parameter of the client | Time limit of a host job |
| `CLIENT_RUN_MARGIN_S` | 300 | s | parameter of the client | Time that the client adds to the timeout of `containers.run` |
