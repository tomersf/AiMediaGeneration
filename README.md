# AiMediaGeneration

Coursework for [Production AI Agents for Media Generation](https://github.com/DataTalksClub/production-ai-agents-for-media-generation).

## Homework 1: GPU media worker

Ten storybook holiday cards of a cream Pomeranian, generated in one run with Sana on a Nebius Serverless AI Endpoint, with the run timed and costed.

| | |
|---|---|
| Model | `Efficient-Large-Model/Sana_1600M_1024px_diffusers` |
| Modality | Image (512x512) |
| Run mode | Endpoint |
| GPU | L40S |
| Median generation time | 4.30 s per image, network included |
| Projected cost at N = 1000 | about $0.00098 per image |

The cost uses $0.81 per hour, 48.1 s startup and 1.9 s readiness wait. Images and `metrics.json` are under `01-consistent-media-generation/runs/`.

## Files

- `01-consistent-media-generation/main.ipynb`: runs the homework
- `common.py`: Endpoint access, run files, cost calculation
- `image.py`: image generation client

## Running it

1. Install dependencies: `uv sync`
2. Create or start a Sana Endpoint in the Nebius console.
3. Open the notebook in PyCharm, with the project root on the Python path.
4. Run the first cell. It asks for the Endpoint URL and token and saves them to `.env` (git-ignored).
5. When the console shows `RUNNING`, run the second and third cells.
6. **Stop the Endpoint.** It bills while `RUNNING`, even when idle.
7. Set `STARTUP_S`, `PRICE_PER_HOUR` and `GPU` for your run, then run the last cell.

A new URL or token means deleting `.env` first.
