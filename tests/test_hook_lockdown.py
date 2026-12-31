"""The baseline runtime hook's lockdown, exercised against a stand-in `renpy`."""

import types

import pytest

from renmori.runtime import hook


def _renpy_with_command(command):
    return types.SimpleNamespace(
        config=types.SimpleNamespace(developer=True, console=True),
        game=types.SimpleNamespace(args=types.SimpleNamespace(command=command)))


@pytest.mark.parametrize("command", [
    "compile", "dialogue", "translate", "add_from", "merge_strings",
    "extract_strings",                  # writes out the translation strings
    "test",
    "a_command_from_a_later_renpy",     # unknown commands are refused too
])
def test_lockdown_refuses_commands_outside_the_allow_list(command):
    with pytest.raises(SystemExit):
        hook._install_lockdown(_renpy_with_command(command))


@pytest.mark.parametrize("command", ["run", "lint", "rmpersistent", "quit", None])
def test_lockdown_keeps_run_and_lint(command):
    renpy = _renpy_with_command(command)
    hook._install_lockdown(renpy)
    assert renpy.config.developer is False and renpy.config.console is False
