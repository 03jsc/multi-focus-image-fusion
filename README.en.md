# Multi-Focus Image Fusion

[简体中文](README.md) | **English**

[![Tests](https://github.com/03jsc/multi-focus-image-fusion/actions/workflows/ci.yml/badge.svg)](https://github.com/03jsc/multi-focus-image-fusion/actions/workflows/ci.yml)
[MIT License](LICENSE) · Python ≥ 3.10 · OpenCV · Flask

A multi-focus image fusion tool based on Laplacian pyramids. It combines **registered images of the same scene at different focus distances**, integrating their sharp regions to extend the range of sharp detail in the result. The repository includes ordinary still-life photographs and fiber microscopy images as examples.

The algorithm can process ordinary photography, close-ups and microscopy images that meet the input requirements. It does not depend on fiber recognition or a model trained for a particular subject. Results depend on focus coverage, movement, noise and parameter settings. If a region is out of focus in every input, recovery of its missing detail is not guaranteed. “All-in-focus” describes the fusion goal, not a guaranteed outcome for every scene.

Originally developed as an undergraduate graduation project, this repository provides a command-line interface, a local Flask viewer, sample images and reproducible comparisons.

- Accepts two or more registered images and performs fusion locally, without an API key.
- Saves fused images, comparisons using the same inputs, pyramid visualizations and measured metrics.
- Includes two real examples—ring photography and fiber microscopy—plus a separately labeled synthetic demo.

[Results](#results) · [Quick start](#quick-start) · [Use your own images](#use-your-own-images) · [Parameters and outputs](#parameters-and-outputs) · [Reproduce the figures](#reproduce-the-figures)

## Results

### Ordinary photography: a ring still life

These six real photographs show the same ring, with focus moving from the front gemstones to the rear band. They come from Charles McGuinness's [focusstack project](https://github.com/cmcguinness/focusstack). The original photographs and their image derivatives are distributed under **Apache-2.0**; see the [attribution and modification notice](examples/photography/NOTICE.md).

![Six ring photographs compared with averaging, the baseline and multi-focus fusion](docs/images/photography/overview.png)

The first two rows show the six inputs. The final row shows **Average (simple averaging), Baseline (unenhanced sharpness weights) and Fusion (this project's default method)**. The identical-region crops below let you compare detail in the front gemstones, metal settings and rear band.

![Identical-region detail crops from all six photographs and the three method outputs](docs/images/photography/detail.png)

[Full fused image](docs/images/photography/fused.png) · [Parameters, registration matrices and file checksums](docs/images/photography/report.json)

The original photographs are 1521×1141 pixels. They are downscaled proportionally, with rounding, to 768×576, then **ECC affine registration** aligns them to the third photograph. A 16-pixel border is removed from every side, leaving a shared valid 736×544 field. Registration reduces position and scale changes caused by refocusing. It is implemented in the example preprocessing script; the main CLI still expects registered inputs. The six prepared inputs are included in `examples/photography/aligned/`.

Fusion uses the defaults `levels=4, gamma=2.0, sigma=2.0, ksize=5`. Every method uses the same registered inputs, with no additional sharpening or individual contrast adjustments.

| Method | Spatial frequency (SF) | Grayscale entropy (bits) |
| --- | ---: | ---: |
| Simple averaging | 7.9396 | 5.1870 |
| Unenhanced-weight baseline | 9.6465 | 5.2118 |
| Enhanced and smoothed weights | 9.4765 | 5.1968 |

These metrics describe this example; they do not establish that the default method is best for every metric or scene. The baseline also differs in kernel size, exponent and smoothing settings.

Run the photography example:

```bash
python -m fiber_fusion --inputs examples/photography/aligned/step0.png examples/photography/aligned/step1.png examples/photography/aligned/step2.png examples/photography/aligned/step3.png examples/photography/aligned/step4.png examples/photography/aligned/step5.png --output outputs/photography --serve
```

### Fiber microscopy example

This example demonstrates the same general fusion process using the real images `examples/fiber/fiber1.bmp` through `fiber4.bmp`. **Input 1–4 are the images before fusion; Simple average averages all four; Pyramid fusion is this project's result.** Different inputs have different sharp regions. Fiber edges and intersections help illustrate changes before and after fusion.

![Four microscopy inputs, their average and the pyramid fusion result](docs/images/fusion-overview.png)

#### Detail from the same region

All six panels below use the same crop from their 512×512 processed images: `x=128, y=144, width=192, height=192`, with the origin at the top-left corner. The crops show local texture and edges without additional sharpening or contrast enhancement.

![Identical-region detail crops from the microscopy inputs, average and fused image](docs/images/fusion-detail.png)

[Full fused PNG](docs/images/fused.png) · [Parameters, metrics and input checksums](docs/images/report.json)

Inputs are uniformly resized to **512×512**, with `levels=4`, `gamma=2.0`, `sigma=2.0` and `ksize=5`. Resizing follows the original script and may change aspect ratios. No additional registration is performed for this example. Panels use the same display scale, without individual brightness, sharpening or contrast adjustments.

#### Metrics using the same inputs

The following values were calculated from the generated results. All three methods use all four inputs.

| Method | Spatial frequency (SF) | Grayscale entropy (bits) |
| --- | ---: | ---: |
| Simple averaging | 4.1701 | 6.2798 |
| Unenhanced-weight baseline | 6.9968 | 6.3098 |
| Enhanced and smoothed weights | 7.5099 | 6.2798 |

SF describes spatial intensity variation, while entropy describes the grayscale distribution. **Neither alone establishes fusion quality.** These results describe one example, not an independent dataset evaluation. The baseline uses `ksize=3, gamma=1, sigma=0`, so it differs from the default fusion in kernel size, exponent and smoothing. This is not a single-parameter ablation study.

## Quick start

Use **standard CPython 3.10 or later**. On Windows, if `python` points to MSYS2, specify the path to a standard CPython installation instead.

### 1. Get the code and create an environment

```bash
git clone https://github.com/03jsc/multi-focus-image-fusion.git
cd multi-focus-image-fusion
python -m venv .venv
```

Activate the environment using the command for your system:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

```bash
python -m pip install -e .
```

The GitHub repository and distribution are named `multi-focus-image-fusion`. The Python module remains `fiber_fusion`; use the commands below as written.

### 2. Run the fiber microscopy example

```bash
python -m fiber_fusion --inputs examples/fiber/fiber1.bmp examples/fiber/fiber2.bmp examples/fiber/fiber3.bmp examples/fiber/fiber4.bmp --resize 512 512 --serve
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) to view the inputs, fused images, metrics and pyramids. Press `Ctrl+C` in the terminal to stop the server. Omit `--serve` to save results without launching the viewer; the default output directory is `outputs/`.

The bundled fiber images have slightly different dimensions, so this command explicitly resizes them to 512×512. **Matching dimensions is not the same as registration.** Choose preprocessing appropriate to your own imaging conditions.

The CLI's status and error messages and the local web interface are currently in Chinese; this English README documents the commands and results.

### 3. Try the synthetic demo (optional)

```bash
python -m fiber_fusion --demo --serve
```

This mode generates four synthetic images with a fixed random seed. It does not read the real photographs or microscopy images. Both the viewer and `report.json` label synthetic results explicitly. The comparison figures above use real example images, not this demo.

## Use your own images

Prepare at least two registered, identically sized, 8-bit images of **the same scene at different focus distances**. Place them in a local directory such as `data/`. Still-life photographs, close-ups and microscopy focus stacks can be used; the subject does not need to contain fibers.

```bash
python -m fiber_fusion --inputs data/a.png data/b.png data/c.png --output outputs/experiment-01 --serve
```

- Inputs should contribute complementary sharp regions. If a region is out of focus in every input, fusion cannot guarantee recovery of its missing detail.
- Images are decoded as BGR color. Unicode paths are supported; quote paths containing spaces.
- Dimensions are checked strictly by default. Add `--resize WIDTH HEIGHT` to request resizing explicitly. The main fusion CLI does not register images automatically.
- Missing or undecodable inputs cause an error rather than being replaced with demo images.
- Choose a suitable conversion method for 16-bit or high-dynamic-range images before processing. This version does not preserve their original bit depth.
- `data/` and the default `outputs/` directory are ignored by Git. Add other output directories to `.gitignore` if needed. Runs overwrite files with matching names, so use separate directories to retain multiple experiments.

## Parameters and outputs

```bash
python -m fiber_fusion --inputs data/a.png data/b.png --levels 4 --gamma 2.0 --sigma 2.0 --output outputs/experiment-02
python -m fiber_fusion --help
```

| Parameter | Default | Description |
| --- | --- | --- |
| `--inputs` | Choose either this or `--demo` | Two or more input images |
| `--demo` | Off | Use explicitly labeled synthetic images |
| `--levels` | 4 | Pyramid levels, limited by the smallest input dimension |
| `--gamma` | 2.0 | Sharpness-weight exponent, in `(0, 4]` |
| `--sigma` | 2.0 | Gaussian weight-smoothing standard deviation, in `[0, 20]` |
| `--resize` | Off | Explicit target width and height, such as `512 512` |
| `--output` | outputs | Output directory |
| `--serve` | Off | Launch the local read-only viewer after processing |
| `--port` | 5000 | Local viewer port |

| Output file | Contents |
| --- | --- |
| `fused.png` | Fusion with enhanced and smoothed weights |
| `average.png` | Simple average of the same inputs |
| `baseline.png` | Fusion using the unenhanced-weight baseline |
| `source_*.png` | Images actually processed, after resizing if requested |
| `gaussian_*.png` | Gaussian pyramid of the first input |
| `laplacian_*.png` | Laplacian pyramid visualization of the first input |
| `fused_laplacian_*.png` | Fused Laplacian pyramid visualization |
| `report.json` | Synthetic-mode flag, input count and dimensions, fusion parameters, measured metrics and image indexes |

Laplacian visualizations are normalized separately to 0–255 for display. The final level is a low-frequency residual. Display images are not the original floating-point coefficients.

## Algorithm

1. Build Gaussian pyramids in floating point, then subtract adjacent expanded levels to obtain Laplacian pyramids.
2. At each level, compute absolute Laplacian responses, apply the exponent and Gaussian smoothing, and use the result as sharpness weights.
3. Blend corresponding levels using normalized weights. Where all weights are zero, use the mean of the input layers to preserve brightness in flat regions.
4. Reconstruct from the low-frequency residual by upsampling and adding each level, then clip and round to an 8-bit image.

The project is intended for fusion experiments and learning. It has not undergone an independent quality evaluation on real datasets. Movement, focus-related geometric changes and noise can affect results. The core fusion CLI does not perform registration, denoising or high-bit-depth processing; the photography example has its own registration script.

## Reproduce the figures

After installing the project dependencies, run from the repository root:

```bash
python scripts/generate_readme_assets.py
```

This reprocesses the four microscopy images and generates:

- `docs/images/fusion-overview.png`: four inputs, simple average and fusion overview.
- `docs/images/fusion-detail.png`: comparison of identical-region crops.
- `docs/images/fused.png`: full fused image.
- `docs/images/report.json`: parameters, metrics, crop coordinates, input SHA-256 checksums and the fused PNG checksum.

Other processing outputs are stored in the Git-ignored `outputs/readme/` directory.

To register the ordinary photographs again and rebuild their figures:

```bash
python scripts/generate_photography_assets.py
```

The script reads the six original photos already included in the repository; no downloads are needed. It rebuilds the registered inputs in `examples/photography/aligned/` and the overview, detail comparison, fused PNG and report in `docs/images/photography/`. Intermediate results are written to `outputs/readme-photography/`. Values and transforms are computed by the code; dependency versions may cause small differences.

## Project structure

```text
fiber_fusion/
  core.py             # Pyramids, fusion weights, reconstruction and metrics
  io.py               # Unicode-safe image I/O and synthetic demo
  pipeline.py         # Processing, outputs and reports
  web.py              # Local Flask viewer
  __main__.py         # Command-line entry point
  templates/          # Viewer templates
examples/fiber/       # Four microscopy sample images
examples/photography/ # Six original photos, registered inputs and third-party license
scripts/              # README figure-generation scripts
docs/images/          # Comparison figures and reproduction records
docs/                 # Provenance, refactoring, validation and publishing notes
tests/                # Algorithm and runtime regression checks
.github/workflows/ci.yml
```

## Validation and contributions

```bash
python -m unittest discover -s tests -v
```

GitHub Actions installs the project, runs regression checks, executes the synthetic demo and regenerates the photography figures on Python 3.10 and 3.12. See the [contribution guide](CONTRIBUTING.md), [refactoring notes](docs/REFACTOR_NOTES.md) and [validation report](docs/VALIDATION.md). These supporting documents are currently in Chinese.

## Provenance and licenses

The core implementation was reorganized from `PyramidFusion-main/process1.py` in the original project archive. The project provider confirmed permission to release the main code and four microscopy sample images. External `laplacian_blend-master` material, MATLAB resources and personal graduation documents from that archive are not distributed here. See the [provenance notes](docs/PROVENANCE.md).

The main project code, documentation, original four fiber sample images and their comparison figures use the [MIT License](LICENSE). The additional ordinary photographs, their registered versions, comparison figures and fused image retain **Apache-2.0** licensing and Charles McGuinness's attribution; see the [third-party license and modification notice](examples/photography/NOTICE.md). Dependencies retain their own licenses.
