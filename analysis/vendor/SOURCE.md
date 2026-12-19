# Power Curve Working Group analysis tool

Source: [PCWG/PCWG, pcwg/core/rews.py at commit 795e3ea267c7b87187dce04721c91a9d9c7999a7](https://github.com/PCWG/PCWG/blob/795e3ea267c7b87187dce04721c91a9d9c7999a7/pcwg/core/rews.py). Original Git blob: `f312902468980739a3dbe2d43fb20043eaf33206`. Copyright © 2016 Peter Stuart, [MIT license](LICENSE_PCWG.txt).

The file is distributed as `pcwg_rews.py`. We changed one line for Python 3 in `ProfileLevels.create_interpolator`: `xy = tuple(zip(*sorted(values)))` materializes height and speed arrays before the next line indexes them. The interpolation, rotor-area and speed-equivalence calculations are the upstream implementation.

The notebook specifies ten bands by passing their actual bounds to `RotorLevel`. The upstream convenience constructor `EvenlySpacedRotor` accepts only odd band counts. Hub-speed interpolation calls `InterpolatedHubWindSpeed.hubWindSpeed`. Rotor-speed interpolation, weighting and the cube root call `RotorEquivalentWindSpeed.rews`, with exponent 3 and veer and upflow disabled.
