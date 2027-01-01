# Monid optional provider: qualification lane

Status: read-only adapter and offline estimate; live rendering not qualified. Local-first video and existing FFmpeg mastering remain unchanged. No packages are installed. No vendor repositories are vendored.

## Setup
Use an existing isolated Monid account with verified promotional credit only. Set MONID_API_KEY locally via a secret manager; never put keys or assets in Git. No top-ups, BYOK, auto-retries or payment methods. The adapter cannot submit runs. Install neither the CLI nor the MCP automatically.

```sh
python pipelines/monid-preflight.py balance
python pipelines/monid-preflight.py discover "image to video five second reference image"
python pipelines/monid-preflight.py inspect PROVIDER ENDPOINT
python pipelines/monid-preflight.py plan templates/monid/benchmark.json --balance 1.00
python -m unittest discover -s tests -p 'test_monid_preflight.py'
```

Official references: https://monid.ai/SKILL.md ; https://docs.monid.ai/api/overview.html ; https://monid.ai/docs/api-reference/runs/start-an-endpoint-run ; https://monid.ai/tutorial/how-to-monid-ai-video

## Benchmark
Use an authorized local copy of two project stills, chosen for meaningful motion and identity preservation. Use the same first still, framing, five-second length, and compatible resolution across three models; on the second still repeat the best qualifying image-to-video model. Verify current endpoint schemas, image-input capability, per-resolution duration pricing, promo-only funding and closed billing boundaries before submission. Example prices are documentary estimates, not live quotes; a different resolution may change them. Estimated total $0.745, reserve $0.15, max promotional budget $1. Stop on ambiguous pricing, BYOK, provider eligibility or rights. A provider's estimate limit is not a guaranteed final charge for metered inputs.

After each run record run ID, actual cost, wall time, output metadata, source hash, prompt hash, and five equally weighted scores: identity continuity, motion naturalness, anatomy, temporal artifacts, and framing. Require at least 4/5 average and no identity/anatomy failure. Compare clips in silence and retain the existing authorized audio separately. Local QA includes ffprobe for duration, frame rate, dimensions, codec and decoding; use local-only media storage. No publishing without a separate approval. No render or cost evidence exists until a real run completes.

## Remaining gates
- Confirm authenticated Claude Code on the authorized workstation.
- Verify a promo-only workspace and hard provider billing limits, including whether a fixed-duration model really has a hard upper charge.
- Add a schema-validated submission implementation only after those guarantees are demonstrated. Current adapter intentionally blocks all execution.
- Reconcile local asset and production manifest before uploading any still; commercial rights, retention, and processing location need verification.
- Run benchmark sequentially, reconcile actual charges after each, and compare against local baseline. Keep the PR draft until verified.
