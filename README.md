# LatentSpectrum Public Results Release

This repository contains a sanitized release of aggregate experimental results and the script used to regenerate the project figures locally. It is intended to accompany the paper PDF, which will be uploaded separately.

## Scope

Included in this release are

- aggregate JSON and CSV results for the reported ImageNet-1k, Imagenette, factorial, spatial-diagnostic, and public-VAE audits
- per-seed metric tables and training-window summaries where they are part of the reported results
- `scripts/generate_figures.py`, which reads only the included `data/` directory
- a small data manifest and the plotting dependencies

This release does not include the paper source or PDF, generated figures, original images, image embeddings, training logs, posterior caches, model weights, private checkpoints, or the internal data-consolidation script. It is a results-and-plotting release, not a full training reproduction package.

## Reproduce the plots

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-figures.txt
python3 scripts/generate_figures.py
```

The command writes generated plots to `figures/`. The directory is intentionally absent from this release so that the paper PDF and figures can be distributed separately. Plot appearance can vary with Matplotlib, NumPy, and installed font versions.

## Data and provenance

The released files contain aggregate metrics and the seed-level values used for the reported summaries. Internal filesystem paths, checkpoint paths, implementation paths, and private provenance records were removed. The original ImageNet-1k and Imagenette images, model weights, and feature extractors are not redistributed. Users must obtain those resources from their official sources and follow their terms.

The public-VAE audit contains measurements of publicly released checkpoints, not the checkpoints themselves. The corresponding model authors and license terms should be cited and checked before reuse.

## Claims and limits

The empirical claims in the paper are supported only within the tested configurations, datasets, model families, samplers, and three-seed or four-seed audits represented in the data. The release does not establish that the observed behavior holds for every end-to-end latent diffusion system.

The following boundaries are part of the release record.

1. The Gaussian flow-matching result is an analytic statement for the stated linear-Gaussian setup. It should not be read as an exact risk formula for arbitrary non-Gaussian latents or arbitrary generators.
2. The counterfactual coordinate map is mathematically bijective. Numerical implementations use finite precision, so the practical statement is that reconstruction invariance was checked up to numerical tolerance.
3. The 2x2 result supports the reported interaction within that factorial. It does not prove a universal necessity claim about backbone and objective choices.
4. The public-VAE spectral audit is observational. It is consistent with reduced channel shrinkage under the tested audit, but it does not by itself prove that a particular regularizer blocks every shortcut branch.
5. The `alpha=0.03` Z-Image Seed 2 net-gain result is marked unconfirmed in the underlying results. The ImageNet-1k `alpha=0.10` recolored arm does not show a consistent net gain over the healthy baseline.

## Numerical corrections recorded before release

The following corrections are made explicit here so that the release is not read using stale manuscript wording.

- In the frozen-VAE power-law sweep, the included data give a mean last-500-step loss of `0.7421878` at `p=1` and `0.2092524` at `p=3`, a ratio of about `3.55x`. The value `0.9867835` belongs to `p=0.5`, not `p=1`.
- The full-dose tail-shrinkage range is approximately `1.8748-1.9554` decades for the reported 4-channel SD-VAE rows. The 16-channel rows are larger, approximately `2.1223-2.2215` decades across the included ImageNet-1k and Imagenette entries.
- The independent 100k branch is not within `0.4%` on every endpoint. For the three headline arms, the mean FID differences are approximately `0.46%`, `-0.19%`, and `0.53%` for `alpha=0 native`, `alpha=1 native`, and `alpha=1 recolored`, respectively. Recall differences reach about `3.0%` for the recolored arm. The branch should therefore be described by metric-specific differences.

## License and third-party terms

The MIT license in this repository applies to original scripts and release documentation. It does not grant rights to ImageNet-1k, Imagenette, DINOv2, public VAE checkpoints, or other third-party assets. Aggregate derived measurements may also be subject to the terms of the corresponding source models and datasets. Check those terms before redistribution or commercial use.

## Citation

Please cite the accompanying paper PDF. Author names, venue status, and the final citation should be filled in after the publication version is approved for release.

