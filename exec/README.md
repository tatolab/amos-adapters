# Exec Adapter for Amos

Runs any shell command and returns the output. The universal escape hatch.

## Usage

In your amos node:

```yaml
adapters:
  exec: "@github:tatolab/amos-adapters#exec"
```

In the body:

```
@exec:ls -la /tmp
@exec:kubectl logs deploy/api --tail=20
@exec:psql -c '\d users' mydb
@exec:curl -s https://api.example.com/health
@exec:docker ps --format 'table {{.Names}}\t{{.Status}}'
```

Everything after `exec:` is the command. It runs in a shell, stdout + stderr are captured and returned as the body.

## No auth needed

This adapter has no auth-status or auth commands — it runs locally with your shell's existing credentials and environment.
