# Third-party notices

CS2 Feature Builder’s own code uses the [MIT license](LICENSE). Dependencies retain their respective licenses. The portable distribution includes the original license and notice texts in `licenses/` along with a version list.

## Replay parsing

[LaihoE / demoparser](https://github.com/LaihoE/demoparser) provides the **demoparser2 0.42.2** Python bindings and native replay parser. See the [upstream MIT text](licenses/demoparser2.txt), reproduced as published including its original copyright placeholders, and [Rust component notices](licenses/demoparser2-components.txt) based on the Windows wheel’s CycloneDX inventory. Published Rust sources are available from [crates.io](https://crates.io/), including [smartstring 1.0.1](https://crates.io/crates/smartstring/1.0.1) under MPL-2.0 or later.

CS2 Feature Builder implements the editor, template interpreter, grouping of live rounds, caching, event associations, observation-time checks, and exports. No Valve map textures or match recordings are distributed.

## Local CS2 maps

The optional radar view reads overview metadata and images from the user's installed copy of Counter-Strike 2. These assets belong to Valve and their respective rights holders. They are displayed locally and omitted from the distribution, exported map images and reports. A custom image supplied by the user may be visible in an exported map image.

## Windows distribution

| Component | License or notice |
| --- | --- |
| [Python](https://www.python.org/) and its bundled libraries | Python Software Foundation license and included notices |
| [PyInstaller](https://pyinstaller.org/) | GPL with the bootloader exception, see COPYING in the portable package |
| [NumPy](https://numpy.org/), [pandas](https://pandas.pydata.org/) | BSD-3-Clause and bundled notices |
| [Polars](https://pola.rs/) and its runtime | MIT |
| [Apache Arrow / PyArrow](https://arrow.apache.org/) | Apache-2.0 with LICENSE and NOTICE |
| [XlsxWriter](https://xlsxwriter.readthedocs.io/) | BSD-2-Clause |
| [tqdm](https://github.com/tqdm/tqdm) | MPL-2.0 and MIT. The unmodified source matching the included version is available on [PyPI](https://pypi.org/project/tqdm/#files). |
| colorama, packaging, python-dateutil, pytz, tzdata, six, setuptools | Individual notices in the portable package |
| Microsoft runtime components | Microsoft Visual C++ and Universal CRT redistributables distributed with the Python runtime and binary wheels. Microsoft’s corresponding terms apply. |

The game and its trademarks belong to their respective owners. This independent project has no affiliation with Valve.
