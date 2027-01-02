# GitHub Management & Control Plane

The portal includes an authenticated, read-only GitHub control-plane view for repository inventory, pull requests, issues and GitHub Actions workflow runs.

## Configure

Set `GITHUB_TOKEN` in the backend environment (for example, in `backend/.env` for local development). Do not set it as a `VITE_*` variable or commit the token.

Use a fine-grained personal access token scoped to the repositories that should appear in the portal. Grant read-only access to:
- Metadata
- Contents (only if needed by future capabilities; not required for the current inventory)
- Issues
- Pull requests
- Actions

Restart the backend after setting the environment variable. The GitHub Control Plane page reports the authenticated GitHub login and lists accessible repositories.

## API

All routes require the portal's normal bearer-token authentication. Versioned routes are available under `/api/v1/github` and compatibility routes under `/api/github`.

- `GET /status` — connection status and authenticated account
- `GET /repositories` — accessible repositories (limit 1–100)
- `GET /repositories/{owner}/{repo}/pulls` — pull requests
- `GET /repositories/{owner}/{repo}/issues` — issues (pull requests excluded)
- `GET /repositories/{owner}/{repo}/workflow-runs` — Actions runs

GitHub credentials remain server-side. The API applies bounded request timeouts, response shaping, and safe error messages. The initial control plane is deliberately read-only: it does not merge PRs, change issues, dispatch workflows, or modify repository settings.
