# mcp-git Provider Configuration

## Environment Variable Pattern

```
GIT_PROVIDER__{NAME}__{FIELD}=value
```

- `NAME` — Instance name (e.g. `WORK`, `PERSONAL`, `OSS`)
- `FIELD` — Configuration field (see below per type)
- Double underscores (`__`) separate segments

## Provider Types

### GitHub (`type=github`)

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `TYPE` | ✅ | — | Must be `github` |
| `TOKEN` | ✅ | — | Personal access token (`ghp_...`) |
| `URL` | ❌ | `https://api.github.com` | API base URL (for GitHub Enterprise) |
| `USER` | ❌ | — | Username hint |

**Required token scopes:** `repo`, `read:org`, `workflow` (for Actions)

### GitLab (`type=gitlab`)

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `TYPE` | ✅ | — | Must be `gitlab` |
| `TOKEN` | ✅ | — | Personal access token (`glpat-...`) |
| `URL` | ❌ | `https://gitlab.com` | Instance URL (for self-hosted) |
| `USER` | ❌ | — | Username hint |

**Required token scopes:** `api` or `read_api` + `read_repository`

### Future: Bitbucket, Gitea

Not yet implemented. Contributions welcome.

## Example Configuration

### Docker Compose

```yaml
services:
  mcp-git:
    image: mcp-git:latest
    environment:
      GIT_PROVIDER__PERSONAL__TYPE: github
      GIT_PROVIDER__PERSONAL__TOKEN: ghp_xxxxxxxxxxxx
      GIT_PROVIDER__PERSONAL__USER: myuser

      GIT_PROVIDER__WORK__TYPE: gitlab
      GIT_PROVIDER__WORK__URL: https://gitlab.company.com
      GIT_PROVIDER__WORK__TOKEN: glpat-xxxxxxxxxxxx
      GIT_PROVIDER__WORK__USER: myuser-bot
```

### Shell

```bash
export GIT_PROVIDER__PERSONAL__TYPE=github
export GIT_PROVIDER__PERSONAL__TOKEN=ghp_xxxxxxxxxxxx

export GIT_PROVIDER__WORK__TYPE=gitlab
export GIT_PROVIDER__WORK__URL=https://gitlab.company.com
export GIT_PROVIDER__WORK__TOKEN=glpat-xxxxxxxxxxxx
```

## Tool Usage

All tools accept an optional `provider` parameter:

```
# Uses default (first configured) provider
list_repos()

# Explicit provider
list_repos(provider="work")
list_issues(provider="personal", repo_path="owner/repo")
```

Use `list_providers()` to see all configured providers.
