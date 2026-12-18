# modelconda/.github

The organization profile, security policy, and maintainers for ModelConda. `profile/README.md` is
shown on the organization's GitHub page.

The code of conduct is still to be decided.

## Bump pixi

Every workflow pins pixi with `pixi-version`. To move all repositories to a new release:

```bash
python scripts/bump-pixi.py v0.88.0 --dry-run
python scripts/bump-pixi.py v0.88.0
```

The script opens one pull request per repository, so each repository's CI tries the new pixi
before it merges. It needs `gh` logged in with write access to the repositories.
