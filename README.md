# Fabloud MCP

Turn text you have the right to narrate into full-cast audiobooks. This local
stdio server connects your MCP client to [Fabloud](https://fabloud.com).

## Install

Download [fabloud.mcpb](https://github.com/VicBioDev/fabloud-mcp/releases/latest/download/fabloud.mcpb)
and open it in a client that supports MCPB 0.4 with the uv runtime.
Enter a personal [Fabloud API key](https://fabloud.com/account) in the secret field.

For other stdio clients, install [uv](https://docs.astral.sh/uv/), clone this repository,
and run `uv run /absolute/path/to/fabloud_mcp.py` with `FABLOUD_API_KEY` set in the
client's secret environment. Keep keys and generated audio links out of shared logs.

## Tools

- `add_book` sends the title and text to Fabloud. Confirm processing and narration rights first.
- `chapter_status` returns a quote, progress or a finished audio URL.
- `generate_audio` can spend credits. Confirm the chapter and budget before running it.
  Set `max_units` in hundredths of an Echo (100 units = 1 Echo).

[Setup guide](https://fabloud.com/documentation/mcp/setup) · [Pricing](https://fabloud.com/pricing)
