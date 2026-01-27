# Publishing to PyPI

This guide explains how to publish the Alnor SDK to PyPI using GitHub Actions.

## Setup (One-time)

### 1. Create PyPI Accounts

Create accounts on both platforms:
- **Test PyPI**: https://test.pypi.org/account/register/
- **Production PyPI**: https://pypi.org/account/register/

### 2. Generate API Tokens

#### Test PyPI Token

1. Go to https://test.pypi.org/manage/account/token/
2. Click "Add API token"
3. Name: `alnor-sdk-github-actions`
4. Scope: "Entire account" (or specific project after first upload)
5. Copy the token (starts with `pypi-`)

#### Production PyPI Token

1. Go to https://pypi.org/manage/account/token/
2. Click "Add API token"
3. Name: `alnor-sdk-github-actions`
4. Scope: "Entire account" (or specific project after first upload)
5. Copy the token (starts with `pypi-`)

### 3. Add Secrets to GitHub

1. Go to your repository on GitHub
2. Navigate to **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Add two secrets:

   **Secret 1:**
   - Name: `TEST_PYPI_API_TOKEN`
   - Value: Your Test PyPI token

   **Secret 2:**
   - Name: `PYPI_API_TOKEN`
   - Value: Your Production PyPI token

### 4. (Optional) Set Up Environment Protection

For extra safety on production releases:

1. Go to **Settings** → **Environments**
2. Create a new environment called `pypi`
3. Add protection rules:
   - ✅ Required reviewers (add yourself)
   - ✅ Wait timer: 5 minutes (optional)

This requires manual approval before publishing to production PyPI.

## Publishing Workflow

### Step 1: Update Version

Update the version in `pyproject.toml`:

```toml
[project]
version = "0.3.1"  # Change this
```

### Step 2: Update CHANGELOG

Add release notes to `CHANGELOG.md`:

```markdown
## [0.3.1] - 2024-01-25

### Added
- Initial release
- Modbus TCP support
- Cloud API support
...
```

### Step 3: Commit and Push

```bash
git add pyproject.toml CHANGELOG.md
git commit -m "Bump version to 0.3.1"
git push origin main
```

### Step 4: Test on Test PyPI (Recommended)

1. Go to **Actions** tab on GitHub
2. Click **Publish to Test PyPI** workflow
3. Click **Run workflow**
4. Enter the version (e.g., `0.3.1`)
5. Click **Run workflow** button

Wait for the workflow to complete, then test the installation:

```bash
pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple alnor-sdk==0.3.1
```

### Step 5: Create Git Tag

```bash
git tag -a v0.3.1 -m "Release v0.3.1"
git push origin v0.3.1
```

### Step 6: Publish to Production PyPI

1. Go to **Actions** tab on GitHub
2. Click **Publish to PyPI** workflow
3. Click **Run workflow**
4. Enter the version (e.g., `0.3.1`)
5. Type `publish` in the confirmation field
6. Click **Run workflow** button

If you set up environment protection, you'll need to approve the deployment.

### Step 7: Verify Publication

Check that the package is available:

```bash
pip install alnor-sdk==0.3.1
```

Visit the PyPI page: https://pypi.org/project/alnor-sdk/

## Workflow Features

### Test PyPI Workflow (`publish-test.yml`)

- **Trigger**: Manual via workflow_dispatch
- **Actions**:
  - Validates version matches pyproject.toml
  - Builds source and wheel distributions
  - Checks package with twine
  - Publishes to Test PyPI
  - Tests installation from Test PyPI
  - Uploads build artifacts

### Production PyPI Workflow (`publish.yml`)

- **Trigger**: Manual via workflow_dispatch with confirmation
- **Safety Features**:
  - Requires typing "publish" to confirm
  - Validates version matches pyproject.toml
  - Checks for git tag (warns if missing)
  - Runs unit tests before publishing
  - Optional environment protection (requires approval)
- **Actions**:
  - All Test PyPI actions, plus:
  - Creates GitHub Release
  - Links to PyPI page

## Troubleshooting

### Error: "403 Forbidden"

- Check that your API token is correct in GitHub Secrets
- Ensure the token has the correct scope
- For first upload, token scope must be "Entire account"
- After first upload, you can create a project-scoped token

### Error: "Version already exists"

- PyPI does not allow re-uploading the same version
- Increment the version number in `pyproject.toml`
- Delete the version from Test PyPI if testing (only works on Test PyPI)

### Error: "Invalid token"

- Ensure the secret name matches exactly: `TEST_PYPI_API_TOKEN` or `PYPI_API_TOKEN`
- Regenerate the token and update the secret

### Workflow Fails on "Run tests"

- The production workflow runs unit tests before publishing
- Fix failing tests and try again
- Tests must pass before publishing to production

## Version Numbering

Follow [Semantic Versioning](https://semver.org/):

- **Major** (1.0.0): Breaking changes
- **Minor** (0.3.1): New features, backward compatible
- **Patch** (0.1.1): Bug fixes, backward compatible

For pre-releases:
- Alpha: `0.3.1a1`
- Beta: `0.3.1b1`
- Release Candidate: `0.3.1rc1`

## Manual Publishing (Alternative)

If you prefer to publish locally:

```bash
# Install tools
pip install build twine

# Build
python -m build

# Upload to Test PyPI
twine upload --repository testpypi dist/*

# Upload to PyPI
twine upload dist/*
```

You'll need `~/.pypirc` configured with your API tokens.

## Next Steps After Publishing

1. **Announce the release**:
   - Update README badges
   - Post to relevant communities
   - Update documentation links

2. **Monitor PyPI**:
   - Check download statistics
   - Watch for reported issues
   - Respond to GitHub issues

3. **Plan next version**:
   - Create milestone for next version
   - Prioritize feature requests
   - Address bugs

## Links

- Test PyPI: https://test.pypi.org/project/alnor-sdk/
- Production PyPI: https://pypi.org/project/alnor-sdk/
- PyPI Publishing Guide: https://packaging.python.org/tutorials/packaging-projects/
- Twine Documentation: https://twine.readthedocs.io/
