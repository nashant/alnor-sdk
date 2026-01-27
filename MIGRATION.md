# Migration Guide

This guide documents breaking changes and migration steps between major versions of the Alnor SDK.

## Version 0.1.x (Current)

Initial release - no migrations required.

## Future Versions

### Version 1.0.0 (Planned)

When version 1.0.0 is released, this guide will include:
- Breaking changes from 0.x to 1.0
- Step-by-step migration instructions
- Deprecated feature replacements
- New feature highlights

## General Migration Tips

### Check Deprecation Warnings
Before upgrading major versions, run your code with Python warnings enabled:

```bash
python -W default your_script.py
```

### Review Changelog
Always review the [CHANGELOG.md](CHANGELOG.md) before upgrading to understand what has changed.

### Test Thoroughly
After upgrading:
1. Run your test suite
2. Test with real devices in a staging environment
3. Monitor logs for unexpected behavior

### Pin Dependencies
Use version pinning in production to avoid surprise breakage:

```bash
# pyproject.toml or requirements.txt
alnor-sdk>=0.3.1,<0.4.0  # Allows patch updates, blocks minor/major updates
```

## Backward Compatibility

The SDK follows [Semantic Versioning](https://semver.org/):
- **Patch versions** (0.1.x): Bug fixes, no breaking changes
- **Minor versions** (0.x.0): New features, no breaking changes
- **Major versions** (x.0.0): Breaking changes may occur

## Getting Help

If you encounter issues during migration:
1. Check the [CHANGELOG.md](CHANGELOG.md) for version-specific notes
2. Review closed issues on GitHub
3. Open a new issue with details about your migration problem
