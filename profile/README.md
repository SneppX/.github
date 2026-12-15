<p align="center">
  <img src="https://raw.githubusercontent.com/SneppX/Brandings/main/assets/logos/raster/sneppx-black-transparent.png#gh-light-mode-only" alt="SneppX logo" width="112">
  <img src="https://raw.githubusercontent.com/SneppX/Brandings/main/assets/logos/raster/sneppx-white-transparent.png#gh-dark-mode-only" alt="SneppX logo" width="112">
</p>

# SneppX

**Open-source AI infrastructure with security built into the design.**

SneppX builds an open core for trustworthy AI systems: a native C/C++ tensor and automatic-differentiation engine with Python bindings, distributed and quantized execution, and layered post-quantum security. Every component states its real maturity, so you can see what is production-path and what is still alpha.

[![CI](https://github.com/SneppX/sneppx-alg/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/SneppX/sneppx-alg/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/sneppx-alg)](https://pypi.org/project/sneppx-alg/)
[![PyPI](https://img.shields.io/pypi/v/sfaa)](https://pypi.org/project/sfaa/)

## Projects

| Project | What it is | Main technologies |
|---|---|---|
| [SneppX-ALG](https://github.com/SneppX/sneppx-alg) | AI framework with a native tensor/autograd core, Python bindings, distributed training, quantization, and S0–S9 security layers | C11, C++20, Python |
| [VSTodo](https://github.com/SneppX/vstodo) | Version-control system exploring Git-compatible local workflows and remote collaboration | Go, C |
| [SneppX-OV](https://github.com/SneppX/sneppxov) | Project website with source-linked catalogues, architecture notes, and contributor information | HTML, CSS, JavaScript, Python |
| [Organization defaults](https://github.com/SneppX/.github) | Community-health files, issue templates, and this profile | Markdown, YAML, Python |

## What we focus on

- **Inspectable performance.** A native C/C++ core with optional accelerator backends, exposed through pip-installable Python bindings.
- **Security as architecture.** The S0–S9 layers cover post-quantum cryptography, memory hardening, obfuscation, monitoring, signed updates, and formal-verification tooling. Maturity varies by layer, so check each repository's status before relying on one.
- **A complete training stack.** Reverse- and higher-order autograd, a PyTorch-familiar functional namespace, distributed parallelism, and quantization paths.
- **Honest status.** Documentation and tests describe the actual maturity of each component. Alpha means alpha.

## Get started

- [SneppX-ALG documentation](https://sneppx.github.io/sneppx-alg/)
- [SneppX-ALG source](https://github.com/SneppX/sneppx-alg)
- [Release history](https://github.com/SneppX/sneppx-alg/releases)
- [Project overview site](https://sneppx.github.io/sneppxov/)

## Contribute

Contributions are welcome. Read the [contribution guide](https://github.com/SneppX/.github/blob/main/CONTRIBUTING.md), then follow the development instructions in the repository you plan to change. Issues labelled `good first issue`, `help wanted`, and `documentation` in [SneppX-ALG](https://github.com/SneppX/sneppx-alg/issues) are good places to begin.

## Security

Report suspected vulnerabilities privately through the form for the affected repository. See the [security policy](https://github.com/SneppX/.github/blob/main/SECURITY.md). Please do not open public issues for unpatched vulnerabilities.

## Roadmap

Priorities and implementation status are tracked in each project's repository. Start with the [SneppX-ALG issue tracker](https://github.com/SneppX/sneppx-alg/issues) for current work.

## Support and sponsorship

For help, read the [support guide](https://github.com/SneppX/.github/blob/main/SUPPORT.md). To back the work, see [SPONSORING.md](https://github.com/SneppX/.github/blob/main/SPONSORING.md).
