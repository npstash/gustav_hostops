# Software Test Plan (STP) — maya_hostops

**SDD template version:** 2

## Terms

- **Test caller:** The caller that the server of `maya-peercred-rpc` gives to each connection in a test. It replaces the identification of the peer.

## Test environment

### Test doubles

The automatic tests use the fakes of `tests/fakes.py`:

| Fake | Stands for |
| --- | --- |
| `FakeDockerEngine` | The Docker Engine: containers, images and events in memory. |
| `FakeJobs` | The runner of `systemd-run`: it records each command and gives a set exit code. |
| `AuditLines` | The audit sink: it keeps the audit lines in memory in place of journald. |

- A test of a method of `hostops` runs the method in a real `maya-peercred-rpc` server on a Unix socket in the folder
  of the test (`tests/daemons.py`). The server has a test caller with the deploy folder of the test. It reads and
  checks the grants files and the host paths as in production. The test gives the container mounts of the host to
  the server at its start.
- The contract tests of `tests/test_client_contract.py` run each test two times: with the real client and `hostops`,
  and with the fake `maya_hostops_client.fake`.
- The tests of the package build the package with `packaging/build-deb.sh` without root and read it with `dpkg-deb`.

### Test data

None. Each test makes its files in its test folder.

### Isolation

- pytest makes the folder of each test in `.local_assets/pytest/`. The cache of pytest and the coverage report are
  in `.local_assets/` too.
- The tests of pytest need no Docker Engine, no systemd, no APT, no root and no network.
- Each `hostops` of a test runs as a thread of the test process, on its own socket.

## 1. Automatic tests

- **Framework:** pytest
- **Command:** `./run.sh test`. `.venv/bin/python -m pytest` runs the tests without the line coverage.
- **Marks:** none
- **Needs:** none

| Item | Tests |
| --- | --- |
| DESIGN 6.1 | `tests/test_run_container.py::test_entries_never_combine`, `tests/test_run_container.py::test_power_arguments_are_checked`, `tests/test_run_container.py::test_any_tag_of_repository_is_allowed`, `tests/test_run_container.py::test_missing_image_is_pulled`, `tests/test_run_container.py::test_each_image_is_exported_once`, `tests/test_combined_entries.py`, `tests/test_operations.py::test_list_methods_remove_env`, `tests/test_operations.py::test_read_file_needs_pair`, `tests/test_operations.py::test_container_name_is_not_an_id_prefix`, `tests/test_operations.py::test_control_container`, `tests/test_operations.py::test_watch_takes_exactly_one_container`, `tests/test_operations.py::test_watch_fails_when_the_docker_events_stop`, `tests/test_operations.py::test_compose_up_never_starts_dependencies`, `tests/test_operations.py::test_upgrade_script_runs_update_before_the_upgrade`, `tests/test_operations.py::test_autoremove_packages` |
| DESIGN 6.1: Callers and grants | `tests/test_operations.py::test_invalid_grant_entry_refuses_each_request`, `tests/test_units.py::test_config_needs_only_the_deploy_root` |
| DESIGN 6.1: Fixed constraints of containers.run | `tests/test_run_container.py::test_fixed_constraints_are_applied`, `tests/test_run_container.py::test_root_is_refused`, `tests/test_run_container.py::test_default_user_is_caller_uid`, `tests/test_run_container.py::test_sources_in_run_are_refused`, `tests/test_run_container.py::test_link_to_run_is_refused`, `tests/test_run_container.py::test_source_check_follows_the_grant_check`, `tests/test_run_container.py::test_root_is_allowed_with_a_separate_run`, `tests/test_run_container.py::test_root_is_refused_when_unsafe`, `tests/test_run_container.py::test_root_is_allowed_by_the_method`, `tests/test_run_container.py::test_concurrent_limit`, `tests/test_run_container.py::test_docker_counts_the_containers_of_a_caller`, `tests/test_run_container.py::test_two_starts_of_one_caller_at_the_same_moment`, `tests/test_run_container.py::test_writable_mount_of_a_source_is_refused`, `tests/test_run_container.py::test_source_that_others_can_write_is_refused`, `tests/test_run_container.py::test_image_mount_needs_no_mount_check`, `tests/test_run_container.py::test_timeout_kills_the_container`, `tests/test_run_container.py::test_close_of_the_client_kills_the_container`, `tests/test_run_container.py::test_sdk_calls_remove_volumes_add_no_proxy_and_attach_without_logs` |
| DESIGN 6.1: Events | `tests/test_operations.py::test_exec_events_have_no_command_line` |
| DESIGN 6.1: Package jobs | `tests/test_operations.py::test_upgrade_script_runs_update_before_the_upgrade`, `tests/test_operations.py::test_package_names_are_checked`, `tests/test_operations.py::test_valid_package_names_are_upgraded`, `tests/test_operations.py::test_package_jobs_wait_for_the_lock_and_skip_needrestart`, `tests/test_operations.py::test_package_jobs_report_the_reboot_marker` |
| DESIGN 6.1: Reboot | `tests/test_operations.py::test_reboot_starts_a_timer_and_gives_the_response_first`, `tests/test_operations.py::test_reboot_needs_its_own_grant` |
| DESIGN 6.1: Compose projects | `tests/test_operations.py::test_interpolation_of_env_file_paths` |
| DESIGN 6.2: RPC server | `tests/test_units.py::test_config_needs_only_the_deploy_root`, `tests/test_operations.py::test_audit_line_of_a_refusal`, `tests/test_operations.py::test_invalid_grant_entry_refuses_each_request` |
| DESIGN 6.2: Methods | `tests/test_units.py::test_methods_are_the_methods_of_the_protocol`, `tests/test_operations.py::test_list_methods_remove_env`, `tests/test_operations.py::test_read_file_needs_pair`, `tests/test_operations.py::test_control_container`, `tests/test_operations.py::test_watch_takes_exactly_one_container`, `tests/test_operations.py::test_package_names_are_checked`, `tests/test_run_container.py::test_entries_never_combine`, `tests/test_run_container.py::test_power_arguments_are_checked`, `tests/test_combined_entries.py` |
| DESIGN 6.2: Container runner | `tests/test_run_container.py::test_fixed_constraints_are_applied`, `tests/test_run_container.py::test_concurrent_limit`, `tests/test_run_container.py::test_docker_counts_the_containers_of_a_caller`, `tests/test_run_container.py::test_two_starts_of_one_caller_at_the_same_moment`, `tests/test_run_container.py::test_writable_mount_of_a_source_is_refused`, `tests/test_run_container.py::test_missing_image_is_pulled`, `tests/test_run_container.py::test_timeout_kills_the_container`, `tests/test_run_container.py::test_close_of_the_client_kills_the_container` |
| DESIGN 6.2: Image exporter | `tests/test_run_container.py::test_fixed_constraints_are_applied`, `tests/test_run_container.py::test_each_image_is_exported_once` |
| DESIGN 6.2: Host job runner | `tests/test_operations.py::test_job_name_is_checked`, `tests/test_operations.py::test_valid_package_names_are_upgraded`, `tests/test_operations.py::test_autoremove_packages` |
| DESIGN 6.2: Event watcher | `tests/test_operations.py::test_exec_events_have_no_command_line`, `tests/test_operations.py::test_watch_fails_when_the_docker_events_stop` |
| DESIGN 6.2: Container control | `tests/test_operations.py::test_control_container`, `tests/test_operations.py::test_container_name_is_not_an_id_prefix`, `tests/test_operations.py::test_read_file_needs_pair` |
| DESIGN 6.2: Path guard | `tests/test_run_container.py::test_writable_mount_of_a_source_is_refused`, `tests/test_run_container.py::test_source_that_others_can_write_is_refused` |
| DESIGN 6.2: Client | `tests/test_client.py::test_request_methods`, `tests/test_client.py::test_errors_of_the_daemon`, `tests/test_client.py::test_run_streams_the_output_then_the_exit_code`, `tests/test_client.py::test_close_of_a_run_stops_the_container`, `tests/test_client.py::test_watch_gives_the_events_until_the_close`, `tests/test_client.py::test_watch_fails_when_the_docker_events_stop`, `tests/test_client.py::test_unreachable_socket_and_time_limit`, `tests/test_client.py::test_damaged_line_of_the_daemon`, `tests/test_client.py::test_async_client`, `tests/test_client.py::test_async_watch_ends_on_cancel`, `tests/test_client.py::test_async_unreachable_socket`, `tests/test_client_contract.py` |
| DESIGN 8.1 | `tests/test_operations.py::test_invalid_grant_entry_refuses_each_request`, `tests/test_run_container.py::test_root_is_refused` |
| DESIGN 8.2 | `tests/test_units.py::test_methods_are_the_methods_of_the_protocol`, `tests/test_operations.py::test_watch_fails_when_the_docker_events_stop` |
| DESIGN 8.3 | `tests/test_units.py::test_config_needs_only_the_deploy_root`, `tests/test_units.py::test_config_gives_the_socket_and_the_limits`, `tests/test_units.py::test_invalid_config_is_refused`, `tests/test_units.py::test_config_with_each_key_is_valid`, `tests/test_units.py::test_units_have_the_hardening_and_socket_settings`, `tests/test_package.py::test_files_modes_and_owners` |
| DESIGN 8.4 | `tests/test_operations.py::test_audit_line_of_a_refusal`, `tests/test_operations.py::test_package_jobs_report_the_reboot_marker`, `tests/test_run_container.py::test_fixed_constraints_are_applied` |
| DESIGN 9.2 | `tests/test_units.py::test_units_have_the_hardening_and_socket_settings` |
| DESIGN 9.3 | `tests/test_package.py::test_control_fields`, `tests/test_client.py::test_client_imports_only_the_standard_library` |
| DESIGN 9.4 | `tests/test_package.py` |

## 2. Automatic tests with safe parent folders

- **Framework:** pytest
- **Command:** `./run.sh test`: the run of procedure 1.
- **Marks:** `target`: the test needs something from the target environment. `target_safe_parents`: the test needs
  the safe parent folders of "Needs".
- **Needs:** a test folder whose parents pass the parent check of the path guard: no link, no write access for other
  users, and the owner root or the user of the test. `conftest.py` skips a test with the mark `target_safe_parents`
  in a clone below an unsafe parent, e.g. a folder of mode `0777`.

| Item | Tests |
| --- | --- |
| DESIGN 6.1 | `tests/test_operations.py::test_update_compose_services_needs_the_project_or_any`, `tests/test_operations.py::test_compose_up_runs_only_after_a_successful_pull` |
| DESIGN 6.1: Compose projects | `tests/test_operations.py::test_update_compose_services`, `tests/test_operations.py::test_compose_labels_of_a_run_container_are_ignored`, `tests/test_operations.py::test_update_compose_services_checks_the_env_files`, `tests/test_operations.py::test_compose_files_that_hostops_cannot_check_are_refused`, `tests/test_operations.py::test_parents_of_a_missing_env_file_are_checked` |
| DESIGN 6.1: Deploy scripts | `tests/test_operations.py::test_deploy_script_owner_checks`, `tests/test_operations.py::test_deploy_script_writable_mount_is_refused`, `tests/test_operations.py::test_deploy_script_parents_are_checked` |
| DESIGN 6.2: Methods | `tests/test_operations.py::test_update_compose_services_needs_the_project_or_any`, `tests/test_operations.py::test_compose_up_runs_only_after_a_successful_pull` |
| DESIGN 6.2: Host job runner | `tests/test_operations.py::test_deploy_script_owner_checks`, `tests/test_operations.py::test_update_compose_services`, `tests/test_operations.py::test_compose_up_runs_only_after_a_successful_pull` |
| DESIGN 6.2: Path guard | `tests/test_operations.py::test_deploy_script_owner_checks`, `tests/test_operations.py::test_deploy_script_writable_mount_is_refused`, `tests/test_operations.py::test_deploy_script_parents_are_checked`, `tests/test_operations.py::test_update_compose_services_checks_the_env_files`, `tests/test_operations.py::test_parents_of_a_missing_env_file_are_checked` |

## 3. Install test of the package

- **Framework:** GitHub Actions
- **Command:** a push of a tag `maya-hostops-vX.Y.Z` starts the job `install-test` of the workflow `release-deb.yml`.
- **Marks:** none
- **Needs:** the containers `ubuntu:24.04` and `ubuntu:26.04`

| Item | Tests |
| --- | --- |
| DESIGN 9.4 | `.github/workflows/release-deb.yml::install-test` |

## 4. Manual tests

- **Framework:** manual
- **Needs:** the target host with the units installed. The images of the callers have an attestation.

### M-01 — Callers of the socket

Preconditions: target host with the units installed; a test container of a compose project with `/run/maya` mounted read-only and the grant `containers.list: {}`.

1. Run `docker exec` in the test container to send `containers.list` through the read-only mount. Expected: the container list.
2. Send the same request from a host shell. Expected: `-32001`.
3. Send the request from a container that `hostops` created. Expected: `-32001`.
4. Send the request from a container whose grants folder has no `image-signature.json`. Expected: `-32001`.

### M-02 — Package jobs

Preconditions: target host with the units installed; a test container of a compose project with `/run/maya` mounted read-only and the grants `packages.upgrade: {}` and `packages.autoremove: {}`.

1. Send `packages.upgrade` with one installed package. Expected: the journal of the transient unit shows `apt-get update`, then the upgrade; the result has `exit_code` 0 and `reboot_required`.
2. Compare `reboot_required` with `test -e /run/reboot-required` on the host. Expected: the same value.
3. Send `packages.autoremove`. Expected: `exit_code` 0, and `apt-get autoremove --dry-run` on the host lists no package.

### M-03 — Host scan without root

Preconditions: the scanner can scan the host root as its own user through `containers.run`.

1. Scan the host root one time as this user.
2. Scan it one time as root, with the same hidden paths.
3. Compare the package lists. Expected: the lists differ only by packages in folders that only root can read.

### M-04 — Reboot

Preconditions: target host with the units installed; a test container of a compose project with the grant `host.reboot: {}`.

1. Read `/proc/sys/kernel/random/boot_id` on the host.
2. Send `host.reboot`. Expected: `exit_code` 0, then the host reboots.
3. Read the file again. Expected: another value.

| Item | Tests |
| --- | --- |
| QAS-003 | M-01 |
| DESIGN 6.1 | M-03 |
| DESIGN 6.1: Package jobs | M-02 |
| DESIGN 6.1: Reboot | M-04 |
| DESIGN 6.2: RPC server | M-01 |

## Open issues

None.
