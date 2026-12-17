# Upgrade to the current release

The current release is **v1.4.0**. This guide updates a source checkout; it does not require applying versioned patch archives or copying old files over the repository.

## Update an existing checkout

First commit or stash any local changes so the fast-forward update cannot overwrite work:

```bash
git status --short
git fetch origin
git switch main
git pull --ff-only origin main
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

If Git reports local changes or the branch cannot fast-forward, resolve those changes before updating. Do not copy files from an older patch archive over the current checkout.

## Install a fresh checkout

Follow the [installation steps in the README](README.md#install-and-run). The app keeps its current settings and sessions; back up local configuration and session data before making manual changes to them.

For module layout and standalone extension APIs, see the [architecture guide](docs/ARCHITECTURE.md).
