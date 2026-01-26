# Release Checklist

Use this checklist when preparing a new release.

## Pre-Release Checklist

### Code & Tests
- [ ] All unit tests passing: `pytest tests/unit -v`
- [ ] Code quality checks passing:
  - [ ] `black src/ tests/ --check`
  - [ ] `isort src/ tests/ --check`
  - [ ] `mypy src/alnor_sdk`
  - [ ] `pylint src/alnor_sdk`
- [ ] No security issues: `bandit -r src/alnor_sdk`
- [ ] Pre-commit hooks passing: `pre-commit run --all-files`

### Documentation
- [ ] Update `CHANGELOG.md` with release notes
- [ ] Update version in `pyproject.toml`
- [ ] Review `README.md` for accuracy
- [ ] Check all code examples still work
- [ ] Update API documentation if needed

### Version Control
- [ ] All changes committed to main branch
- [ ] Branch is up to date: `git pull origin main`
- [ ] No uncommitted changes: `git status`

## Test PyPI Release (Recommended)

- [ ] Run "Publish to Test PyPI" workflow:
  1. Go to Actions → "Publish to Test PyPI"
  2. Click "Run workflow"
  3. Enter version: `_____`
  4. Wait for completion
- [ ] Test installation:
  ```bash
  pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple alnor-sdk==X.X.X
  ```
- [ ] Verify package works:
  ```bash
  python -c "import alnor_sdk; print(alnor_sdk.__version__)"
  ```
- [ ] Check Test PyPI page renders correctly: https://test.pypi.org/project/alnor-sdk/

## Production Release

### Create Git Tag
```bash
git tag -a vX.X.X -m "Release vX.X.X"
git push origin vX.X.X
```

### Publish to PyPI
- [ ] Run "Publish to PyPI" workflow:
  1. Go to Actions → "Publish to PyPI"
  2. Click "Run workflow"
  3. Enter version: `_____`
  4. Type `publish` to confirm
  5. Click "Run workflow"
- [ ] Approve deployment (if using environment protection)
- [ ] Wait for workflow to complete

### Verify Release
- [ ] Check PyPI page: https://pypi.org/project/alnor-sdk/
- [ ] Test installation: `pip install alnor-sdk==X.X.X`
- [ ] Verify GitHub Release created: https://github.com/yourusername/alnor-sdk/releases
- [ ] Check badges in README are up to date

## Post-Release

### Announcements
- [ ] Update repository description with latest version
- [ ] Post release announcement (if applicable):
  - [ ] GitHub Discussions
  - [ ] Reddit (r/homeassistant if relevant)
  - [ ] Community forums
- [ ] Update any external documentation

### Monitoring
- [ ] Monitor PyPI download statistics
- [ ] Watch for GitHub issues
- [ ] Check for installation problems
- [ ] Monitor CI/CD for the release tag

### Next Version Planning
- [ ] Create milestone for next version
- [ ] Update project board (if using)
- [ ] Triage open issues for next release
- [ ] Update development branch

## Version Numbering Guide

Following [Semantic Versioning](https://semver.org/):

- **Patch** (0.1.1): Bug fixes, no new features, backward compatible
- **Minor** (0.2.0): New features, backward compatible
- **Major** (1.0.0): Breaking changes, not backward compatible

Pre-release suffixes:
- `0.1.0a1` - Alpha (early testing)
- `0.1.0b1` - Beta (feature complete, testing)
- `0.1.0rc1` - Release Candidate (final testing)

## Rollback Procedure

If something goes wrong after release:

1. **Identify the issue** - What's broken?

2. **Quick fix possible?**
   - Yes → Fix, bump patch version, release X.X.X+1
   - No → Consider yanking release (see below)

3. **Yank release from PyPI** (last resort):
   ```bash
   # PyPI doesn't support deletion, only "yanking"
   # This prevents new installs but doesn't break existing ones
   ```
   - Go to PyPI project page
   - Select version → Options → Yank release
   - Provide reason for yanking

4. **Notify users**:
   - Update GitHub Release with warning
   - Pin issue explaining the problem
   - Post announcement if critical

5. **Prepare fixed version**:
   - Fix the issue
   - Increment version
   - Follow normal release process

## Emergency Hotfix Release

For critical bugs in production:

1. Create hotfix branch from the release tag:
   ```bash
   git checkout -b hotfix-X.X.Y vX.X.X
   ```

2. Fix the bug and commit

3. Update version to X.X.Y (patch bump)

4. Run tests: `pytest tests/unit -v`

5. Create tag:
   ```bash
   git tag -a vX.X.Y -m "Hotfix: [description]"
   git push origin vX.X.Y
   ```

6. Publish to PyPI via workflow

7. Merge hotfix back to main:
   ```bash
   git checkout main
   git merge hotfix-X.X.Y
   git push origin main
   ```

## Questions?

See [PUBLISHING.md](PUBLISHING.md) for detailed setup and troubleshooting.
