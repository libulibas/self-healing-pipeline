# self-healing-pipeline

An AI pipeline that detects its own runtime errors and retries with Claude-generated fixes.

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env
```

## Usage

```bash
python pipeline.py
```

> Note: self-repair uses `exec` on model output — run only in a trusted sandbox.
## Model

`claude-sonnet-4-20250514` (Anthropic Python SDK).

## License

MIT
