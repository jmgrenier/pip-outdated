from pip_outdated.find_requirements import find_requirements


def test_requirements_patterns_comments_and_options(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "dev.txt").write_text(
        "# comment\n--index-url https://example.org/simple\nalpha>=1,\\\n<2 # comment\nbeta --hash=sha256:abc\n"
        "gamma @ https://example.org/demo.whl#fragment",
        encoding="utf-8",
    )

    requirements = list(find_requirements(["*.txt"]))
    assert [r.name for r in requirements] == ["alpha", "beta", "gamma"]
    assert str(requirements[0].specifier) == "<2,>=1"
    assert requirements[2].url == "https://example.org/demo.whl#fragment"


def test_setup_cfg_and_pyproject_including_extras(tmp_path):
    cfg = tmp_path / "setup.cfg"
    cfg.write_text(
        "[options]\nsetup_requires = buildtool\ninstall_requires = alpha>=1\n[options.extras_require]\ndev = beta\n",
        encoding="utf-8",
    )
    project = tmp_path / "pyproject.toml"
    project.write_text(
        '[project]\ndependencies = ["gamma"]\n[project.optional-dependencies]\ntest = ["delta"]\ndocs = ["epsilon"]\n',
        encoding="utf-8",
    )

    requirements = find_requirements([str(cfg), str(project)])
    assert [r.name for r in requirements] == ["buildtool", "alpha", "beta", "gamma", "delta", "epsilon"]
