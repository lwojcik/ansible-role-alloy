# Working in this repository

This is the Ansible role `lwojcik.alloy`. It supports Debian 13 (trixie) and ansible-core 2.21 or newer. [README.md](README.md) describes how to use it.

Entry point names, variable names and the files installed on servers are the public interface. Treat renaming or removing any of them as a breaking change. That includes `loki.write "default"` in `config.alloy`, which the `source` files send to.

The role depends on no other role or collection. Alloy and its package are Grafana's own; add to them, and change them only for what a variable asks for.

## Checks

```sh
pip install -r requirements-test.txt
```

| Command | Checks | Needs |
|---|---|---|
| `ansible-lint` | Ansible and YAML | |
| `shellcheck --shell=sh .githooks/commit-msg tests/*.sh` | Shell scripts | |
| `tests/molecule.sh` | The role installs real Alloy, ships to a stand-in for Loki, and refuses bad settings | Docker with privileged containers, `rsync`, access to apt.grafana.com |

## Conventions and releases

Conventional Commits (`git config core.hooksPath .githooks`), tests in CircleCI, releases through the Release workflow, which uses [lwojcik/github-action-ansible-galaxy-release](https://github.com/lwojcik/github-action-ansible-galaxy-release) and has a dry run option. The version is the git tag; do not tag or edit `CHANGELOG.md` by hand. The workflow needs the secrets `GALAXY_API_KEY` and `RELEASE_TOKEN`.
