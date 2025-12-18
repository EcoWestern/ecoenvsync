# ecoenvsync

A tiny CLI to **compare** `.env` with `.env.example` and optionally **sync missing keys**.

It’s meant for teams so “works on my machine” becomes “works everywhere”.

## Install

```bash
pip install .
```

## Usage

Check what’s missing / extra:

```bash
ecoenvsync check --example .env.example --env .env
```

Sync missing keys into `.env` (does **not** overwrite existing values):

```bash
ecoenvsync sync --example .env.example --env .env
```

## License

MIT (see LICENSE).
