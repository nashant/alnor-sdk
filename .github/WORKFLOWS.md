# GitHub Configuration

This directory contains GitHub-specific configuration for the Alnor SDK.

## Workflows

### CI Workflow (`.github/workflows/ci.yml`)

Runs on every push and pull request to `main` and `develop` branches.

**Jobs:**

1. **Test** - Runs pytest with coverage on Python 3.13
   - Executes all unit and integration tests
   - Generates coverage reports (terminal, XML, HTML)
   - Uploads coverage to Codecov
   - Stores HTML coverage report as artifact

2. **Lint** - Code quality checks
   - Black (code formatting)
   - isort (import sorting)
   - Pylint (linting)
   - Mypy (type checking)

3. **Security** - Security scanning
   - Bandit (security linter for Python)
   - Safety (checks for known vulnerabilities in dependencies)

### Publishing Workflows

#### Publish to Test PyPI (`.github/workflows/publish-test.yml`)

Manual workflow for publishing to Test PyPI for testing before production release.

**Trigger:** Manual (workflow_dispatch)

**Steps:**
1. Go to Actions → "Publish to Test PyPI"
2. Click "Run workflow"
3. Enter version number (e.g., 0.3.1)
4. Workflow builds, validates, and publishes to Test PyPI
5. Tests installation from Test PyPI

**Use this to:**
- Test package before production release
- Verify README renders correctly
- Ensure dependencies install properly

#### Publish to PyPI (`.github/workflows/publish.yml`)

Manual workflow for publishing to production PyPI.

**Trigger:** Manual (workflow_dispatch) with confirmation

**Safety Features:**
- Requires typing "publish" to confirm
- Runs unit tests before publishing
- Validates version matches pyproject.toml
- Optional environment protection (requires approval)
- Creates GitHub Release automatically

**Steps:**
1. Update version in pyproject.toml
2. Create git tag: `git tag -a v0.3.1 -m "Release v0.3.1"`
3. Go to Actions → "Publish to PyPI"
4. Enter version and type "publish" to confirm
5. Approve deployment (if environment protection enabled)

See [PUBLISHING.md](PUBLISHING.md) for complete setup and usage guide.

### Dependabot (`.github/dependabot.yml`)

Automatically creates PRs to update dependencies:
- Python dependencies (weekly, Mondays)
- GitHub Actions versions (weekly, Mondays)

## Issue Templates

Located in `.github/ISSUE_TEMPLATE/`:

- **bug_report.md** - For reporting bugs
- **feature_request.md** - For requesting new features
- **device_compatibility.md** - For reporting device testing results

## Pull Request Template

`.github/pull_request_template.md` - Standard PR template with checklist

## Setting Up Locally

### Install Pre-commit Hooks

```bash
pip install pre-commit
pre-commit install
```

Pre-commit will now run automatically before each commit to check:
- Code formatting (black)
- Import sorting (isort)
- Type checking (mypy)
- Security issues (bandit)
- General file checks (trailing whitespace, etc.)

### Run Pre-commit Manually

```bash
# Run on all files
pre-commit run --all-files

# Run specific hook
pre-commit run black --all-files
```

### Run Tests with Coverage

```bash
# Run all tests with coverage
pytest tests/ --cov=src/alnor_sdk --cov-report=html

# View HTML coverage report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

## Badges

Add these badges to the main README:

```markdown
[![CI](https://github.com/yourusername/alnor-sdk/workflows/CI/badge.svg)](https://github.com/yourusername/alnor-sdk/actions)
[![codecov](https://codecov.io/gh/yourusername/alnor-sdk/branch/main/graph/badge.svg)](https://codecov.io/gh/yourusername/alnor-sdk)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
```
