# Help test AKTAN Skills

Work against `codex/aktan-director-3.0` in [AkamiroCooL/aktan](https://github.com/AkamiroCooL/aktan). Run commands inside `aktan-skills/`.

## A five-minute test

1. Create an empty test folder with `python install.py --dest ./sandbox`.
2. Run it again. Expect zero new installations and 34 unchanged skills.
3. Run `python install.py --dest ./sandbox --check`. Expect 34 verified skills.
4. Try [one example](examples.md) in Codex if you have the skills installed in its active directory. Tell us which part of the answer you could use directly.

[Open a report](https://github.com/AkamiroCooL/aktan/issues/new?title=%5BAKTAN%20Skills%5D%20Test%20report). Include OS, Python version, commit, exact command or prompt, expected behavior and actual behavior. Remove personal paths, credentials and private footage. Never include OAuth files.

## First patches

- Add a regression test for a real installation problem on Linux or macOS.
- Supply a bilingual prompt and explain one concrete translation ambiguity.
- Contribute a version of a worked example that needs fewer shots. Explain which shot you removed and why.

Fork the repository, create a topic branch from `codex/aktan-director-3.0` and keep the patch in this directory. After an intentional change under `skills/`, inspect the changed files, exclude local data, then refresh the manifest from a clean source tree.

```sh
python -c "import json, install; print(json.dumps(install.inventory(install.SOURCE), indent=2))" > manifest.json
python -m unittest -v
python install.py --dry-run --dest ./sandbox
```

Use a fresh destination if your test folder holds an earlier version. Save the manifest as UTF-8. Open a pull request targeting `codex/aktan-director-3.0` with the problem, the change and your test result. Keep real account actions out of tests.
