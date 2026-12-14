# lwojcik.alloy

[![CircleCI](https://dl.circleci.com/status-badge/img/circleci/V1dwBRtheV4cbV1fcyMadH/Jy8Y6V7XhLy3hUK6A6FFF4/tree/main.svg?style=shield)](https://dl.circleci.com/status-badge/redirect/circleci/V1dwBRtheV4cbV1fcyMadH/Jy8Y6V7XhLy3hUK6A6FFF4/tree/main)

Ships the systemd journal, and any log files you name, to [Grafana Loki](https://grafana.com/oss/loki/) with [Grafana Alloy](https://grafana.com/docs/alloy/), installed from Grafana's apt repository. It works with Grafana Cloud and with a Loki you run yourself.

Supported and tested: Debian 13 (trixie), ansible-core 2.21 or newer.

## Install

In `requirements.yml`:

```yaml
roles:
  - name: lwojcik.alloy
    version: v0.1.1
```

Then `ansible-galaxy install -r requirements.yml`.

## Use

Run it with `become: true`.

```yaml
- hosts: servers
  become: true
  tasks:
    - ansible.builtin.include_role:
        name: lwojcik.alloy
      vars:
        alloy_loki_url: https://logs-prod-012.grafana.net/loki/api/v1/push
        alloy_loki_user: "123456"
        alloy_loki_token: "{{ vault_loki_token }}"
        alloy_groups: [systemd-journal, adm]
    - ansible.builtin.include_role:
        name: lwojcik.alloy
        tasks_from: source
      vars:
        alloy_source_name: audit
        alloy_source_files:
          - path: /var/log/audit/audit.log
            labels: {job: auditd}
```

| Entry point | What it does                                                                                              |
| ----------- | --------------------------------------------------------------------------------------------------------- |
| `main`      | Installs Alloy, ships the journal, and sandboxes and starts the service.                                  |
| `source`    | Ships a named list of files. Other playbooks can add their own, next to what writes them.                 |

## Variables

| Variable                | Default            | Used by           | What it does                                                                                                                                      |
| ----------------------- | ------------------ | ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `alloy_enabled`         | `true`             | all               | Set to `false` for servers that should not ship logs. The role then does nothing on them.                                                         |
| `alloy_loki_url`        |                    | `main`            | Required. Where Loki takes logs, ending in `/loki/api/v1/push`.                                                                                   |
| `alloy_loki_user`       | `""`               | `main`            | User for basic authentication. Grafana Cloud's is the number on the Loki details page. Empty sends no login.                                      |
| `alloy_loki_token`      | `""`               | `main`            | Password for basic authentication. Grafana Cloud's is an access policy token that may write logs. It is kept in a file only root can read.        |
| `alloy_hostname`        | inventory name     | `main`, `source`  | The `host` label of everything shipped.                                                                                                           |
| `alloy_labels`          | `{}`               | `main`, `source`  | More labels for everything shipped, such as `{env: production}`.                                                                                  |
| `alloy_journal`         | `true`             | `main`            | Ships the systemd journal, with the labels `job`, `unit`, `syslog_identifier` and `level`.                                                        |
| `alloy_journal_max_age` | `12h`              | `main`            | How far back to start when Alloy has no position yet.                                                                                             |
| `alloy_groups`          | `[systemd-journal]` | `main`           | Groups Alloy's user joins. `systemd-journal` lets it read the journal; add `adm` for most files in `/var/log`.                                    |
| `alloy_sandbox`         | `true`             | `main`            | Sandboxes the service with systemd's hardening options. It may then only read the system, write `/var/lib/alloy` and use the network.            |
| `alloy_usage_reporting` | `true`             | `main`            | Alloy tells Grafana which of its components are in use. Set to `false` to turn that off.                                                          |
| `alloy_auto_upgrade`    | `false`            | `main`            | Lets unattended-upgrades upgrade what comes from Grafana's repository. A release that changes a configuration file the role edits is held back: upgrade that one yourself. |
| `alloy_source_name`     |                    | `source`          | Required. Names a list, so it can be replaced or removed later. Letters, digits and `_`.                                                          |
| `alloy_source_files`    |                    | `source`          | Required. The files, each with a `path` (wildcards work) and optionally `labels`. `[]` removes the list.                                          |

## How it works

Alloy loads every `*.alloy` file in `/etc/alloy`: `config.alloy` from `main`, and one `source-<name>.alloy` per `source` list. Debian's `/etc/default/alloy` is kept; the role sets `CONFIG_FILE` and `CUSTOM_ARGS`, adds the token, and makes the file readable by root only.

A file source needs the file to be readable by the `alloy` user, and with the sandbox on, to be outside `/home`.

Alloy keeps its position in `/var/lib/alloy/data`, so a restart continues where it stopped.

## License

MIT
