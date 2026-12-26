# Authentication

## Overview

Synapse supports API key authentication for securing agent communication endpoints.

## Setup

```bash
synapse auth setup
```

This generates API keys and shows setup instructions.

## Generate Keys

```bash
# Generate a single key
synapse auth generate-key

# Generate multiple keys
synapse auth generate-key -n 3

# Export format (easy to copy)
synapse auth generate-key -n 3 -e
```

## Enable Authentication

Set environment variables:

```bash
export SYNAPSE_AUTH_ENABLED=true
export SYNAPSE_API_KEYS="key1,key2,key3"
export SYNAPSE_ADMIN_KEY="admin-key-here"
```

Or in `.synapse/settings.json`:

```json
{
  "env": {
    "SYNAPSE_AUTH_ENABLED": "true",
    "SYNAPSE_API_KEYS": "key1,key2,key3"
  }
}
```

## Localhost Bypass

By default, localhost requests skip authentication:

```bash
export SYNAPSE_ALLOW_LOCALHOST=true    # Default
export SYNAPSE_ALLOW_LOCALHOST=false   # Require auth even for localhost
```

## Protected Endpoints

When authentication is enabled, all API endpoints require an API key in the `X-API-Key` header:

```bash
curl -H "X-API-Key: <api-key>" \
  http://localhost:8100/tasks/send \
  -d '...'
```

## Network Exposure

`synapse <agent>`, `synapse start`, and the Canvas server listen on `127.0.0.1` only. To accept connections from another machine, start the server directly with authentication and TLS:

```bash
export SYNAPSE_AUTH_ENABLED=true
export SYNAPSE_API_KEYS="$(openssl rand -hex 32)"
python -m synapse.server --profile claude --port 8100 --host 0.0.0.0 \
  --ssl-cert cert.pem --ssl-key key.pem
```

Without TLS, API keys and messages cross the network in plain text. Leave it out only behind a TLS proxy or on an encrypted network such as a VPN.

An SSH tunnel also works, including for Canvas, which has no authentication of its own: `ssh -L 3000:127.0.0.1:3000 <host>`. The gRPC server has no authentication either and always listens on `127.0.0.1`.

!!! warning "Reverse proxies"
    An agent server can treat requests forwarded by a proxy on the same machine as localhost requests, which skip authentication by default. Set `SYNAPSE_ALLOW_LOCALHOST=false` when you use one.

    That setting has no effect on Canvas. Do not put Canvas behind a proxy that does not authenticate users. Canvas accepts only `localhost` or a loopback address in the `Host` header.

## Trust Model

One agent session serves one trusted user. Tasks belong to the API key that created them: another key gets a `404` for them, in every task route and in `in_reply_to`. Localhost callers can access every task, unless `SYNAPSE_ALLOW_LOCALHOST=false` makes them use a key too.

The terminal session itself is shared. The agent remembers earlier messages, whatever their `context_id`, and task output is taken from the shared screen, so a task can contain text from another key's messages. Any valid key can also read the screen (`/status`, `/debug/pty`) and type into it (`/pty/write`). Give keys for one agent only to people who may see and do everything that agent can. Run a separate agent for each user who must be isolated.

## Key Features

- **SHA-256 hashing**: Keys are stored as hashes, not plaintext
- **Key scoping**: Read/write/admin permission levels
- **Rate limiting**: Planned (data field exists, not yet enforced)
- **Key expiration**: Optional TTL per key

## Security Best Practices

- Rotate API keys regularly
- Use separate keys for each agent or service
- Enable `SYNAPSE_ALLOW_LOCALHOST=false` in production environments
- **Development**: Store keys in `.synapse/settings.json` (add to `.gitignore`)
- **Production**: Store keys in environment variables or a secrets manager — never commit to source control
- Use the admin key only for management operations
