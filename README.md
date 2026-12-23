# Discord 4-char username checker

A Python script that looks for available 4-character Discord usernames.
No token or account login required.

## Features
- checks random 4-character usernames
- saves available ones to `free.txt`
- skips already checked names after a restart
- waits when Discord applies a rate limit

## Installation
Requires Python 3.9 or newer.

```
pip install -r requirements.txt
```

## Usage
```
python main.py --limit 20
```

Options:

| Option | Description | Default |
|---|---|---|
| `--charset` | `letters` (letters only), `alnum` (letters and digits), `all` (also `_` and `.`) | `alnum` |
| `--limit` | number of usernames to check | `500` |
| `--delay` | pause between requests in seconds | `3.0` |

Example:
```
python main.py --charset all --limit 100
```

## Disclaimer
- Discord prohibits automated requests and may restrict your IP.
  Use at your own risk.
- Discord may still reject a username that showed as available.
- This project is not affiliated with Discord.
