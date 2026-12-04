# Third-party photography attribution and modification notice

Copyright 2015 Charles McGuinness.

Source: [cmcguinness/focusstack](https://github.com/cmcguinness/focusstack), revision `4159421da9503b6a75de1cc4003e6b9ebd3e5ee8`.

The upstream README explicitly includes the six sample images in its Apache-2.0 project. The original `Input/step0.jpg` through `Input/step5.jpg` are copied here without changing their bytes. The original project README is retained as `UPSTREAM_README.md`.

The source images and their image derivatives in this repository are distributed under **Apache License 2.0**, not the root MIT license. See the complete [license text](LICENSE-APACHE-2.0.txt) and [upstream license](https://github.com/cmcguinness/focusstack/blob/4159421da9503b6a75de1cc4003e6b9ebd3e5ee8/LICENSE).

## Modifications made in this repository

- `aligned/step0.png` through `aligned/step5.png`: resized to 768 x 576, registered to `step2.jpg` using ECC affine transforms, and cropped by 16 pixels on every side to a shared valid 736 x 544 field.
- `docs/images/photography/overview.png`: aligned inputs and computed method outputs assembled into a labeled comparison figure; display panels resized uniformly to 512 x 378.
- `docs/images/photography/detail.png`: identical 300 x 300 crops from the processed inputs and outputs, with labels.
- `docs/images/photography/fused.png`: computed using this repository's pyramid fusion algorithm, rather than copied from the upstream result.

The modifications above were made on 2026-12-05. No additional sharpening, contrast enhancement or manual retouching was applied to individual image panels. Processing parameters, affine transforms and checksums are recorded in `docs/images/photography/report.json`. The original author does not endorse this project.
