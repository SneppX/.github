# Contributing to SneppX

Thanks for your interest in contributing to the SneppX ecosystem. This guide
covers the shared contribution process. Each repository's `AGENTS.md` and
`README.md` contain project-specific commands and conventions.

## Repository map

| Repository | Purpose | Main technologies |
|---|---|---|
| `sneppx-alg` | Core machine-learning framework and tensor/autograd APIs | C11, C++20, Python |
| `sneppxov` | SneppX organization website and project catalog | HTML, CSS, JavaScript, Python |
| `vstodo` | Git-compatible version-control tool | Go, C |
| `.github` | Organization profile, community-health files, and default workflows | Markdown, YAML, Python |

All repositories under the SneppX organization are MIT-licensed unless a
repository explicitly states otherwise. Check the target repository's license
before contributing.

## Development setup

### Python projects

```powershell
git clone https://github.com/SneppX/<repo>.git
cd <repo>
python -m pip install -e ".[dev]"
```

### sneppx-alg (C and Python)

```powershell
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
$env:PYTHONPATH = "bindings/python"
python -m pytest tests/python/test_tensor.py -q -p no:cacheprovider
```

The pure NumPy Python fallback can be used without building the C backend.

### sneppxov (website)

```powershell
node --test tests/*.test.js
python scripts/validate_catalog.py --core sneppx-alg
```

The browser and accessibility smoke tests are documented in the website
repository's workflow and development notes.

### vstodo (Go)

```powershell
gofmt -w .
go vet ./...
go test -count=1 ./...
go build ./...
```

## Pull request process

1. Fork the repository and create a focused feature branch.
2. Make changes with clear, conventional commit messages.
3. Add or update tests for changed behavior.
4. Run the relevant project checks before opening a pull request.
5. Describe the change, its compatibility impact, and the verification performed.

Keep changes scoped. Avoid unrelated formatting churn and generated files unless
the change specifically requires them.

## Code style

- **Python:** four-space indentation; add type hints where they improve clarity.
- **C and C++:** use the repository's formatter and the `SNEPPX_` prefix for
  public SneppX-ALG APIs.
- **Go:** use `gofmt`.
- **JavaScript, HTML, CSS, YAML, and Markdown:** follow the target repository's
  formatter and lint configuration.
- **Commit messages:** use
  `<type>(<scope>): <short description>`, for example
  `fix(transport): reject insecure redirects`.

Common types include `feat`, `fix`, `docs`, `test`, `chore`, `refactor`,
`perf`, and `style`.

## Testing

Run the smallest relevant test suite first, then the repository's complete
required checks when practical. For SneppX-ALG Python changes, a focused test
can be run with:

```powershell
python -m pytest tests/python/test_<module>.py -q -p no:cacheprovider
```

The SneppX-ALG `AGENTS.md` documents safe test selections for resource-limited
environments. Do not describe a test as passing unless it was actually run.

## License

By contributing, you agree that your contributions are provided under the
license in the target repository.

## Reporting security issues

Please do not open a public issue containing details of an unpatched
vulnerability. See [SECURITY.md](SECURITY.md) for the private disclosure policy
and the available reporting route.

## First-time contributors

Browse issues labelled:

- [good first issue](https://github.com/SneppX/sneppx-alg/labels/good%20first%20issue)
  for small, well-scoped tasks.
- [help wanted](https://github.com/SneppX/sneppx-alg/labels/help%20wanted) for
  contributions that are actively encouraged.
- [documentation](https://github.com/SneppX/sneppx-alg/labels/documentation)
  for documentation improvements.

Questions can be raised using the target repository's question issue template.

## Commit message format

We use [Conventional Commits](https://www.conventionalcommits.org/):

```text
<type>(<scope>): <short description>

[optional body]

[optional footer]
```

Examples:

- `feat(tensor): add einsum operation`
- `fix(autograd): correct gradient accumulation`
- `docs(quickstart): add GPU setup section`
- `test(nn): add conv2d gradient check`
- `chore(deps): update the NumPy minimum version`
