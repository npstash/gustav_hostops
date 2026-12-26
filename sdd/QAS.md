# Quality Attribute Scenarios (QAS) — gustav_hostops

**SDD template version:** 2

## Terms

- **hostops:** The daemon of gustav_hostops. It does host operations and Docker operations for its callers.
- **Caller:** The process that connects to the socket of `hostops` and sends a request.

---

## QAS-003 — Caller that is not a compose container

- **Quality attribute:** Security (authentication)
- **Source of stimulus:** A host process, a container that hostops created, or a container that runs as root or can
  get privileges
- **Stimulus:** Connects to the socket of hostops and sends a request
- **Environment:** Normal operation
- **Artifact:** The socket of hostops
- **Response:** hostops refuses the request
- **Response measure:** 0 requests allowed

---

## Scenario register

| ID | Attribute | Measure |
| :-: | :-: | :-: |
| QAS-003 | Security (authentication) | 0 requests allowed |

## PRD map

| PRD entry | Scenarios |
| --- | --- |
| D-01 | QAS-003 |
| D-02 | QAS-003 |
| D-03 | none |
| D-04 | none |
| C-01 | none |
| C-02 | none |
| C-03 | none |
| C-04 | none |
| C-05 | none |

## Open issues

None.

## Default values

None.
