import click

from ghostystudio.cli import main


def _get_command(name: str) -> click.Command:
    # click.Group.get_command resolves subcommands.
    cmd = main.get_command(click.Context(main), name)
    assert cmd is not None
    return cmd


def test_create_command_has_new_flags():
    cmd = _get_command("create")
    option_names = {p.name for p in cmd.params if isinstance(p, click.Option)}

    # Factuality axis
    assert "story_kind" in option_names
    assert "source" in option_names

    # Rendering axis
    assert "visual_preset" in option_names

    # Kids mode
    assert "kids_theme" in option_names


def test_visual_preset_choices_are_nonempty():
    cmd = _get_command("create")
    preset_opt = next(p for p in cmd.params if isinstance(p, click.Option) and p.name == "visual_preset")
    # click.Choice stores choices in .type.choices
    assert getattr(preset_opt.type, "choices", None)
    assert "3d_mannequin" in preset_opt.type.choices
    assert "kids_cocomelon" in preset_opt.type.choices


def test_story_kind_includes_kids():
    cmd = _get_command("create")
    kind_opt = next(p for p in cmd.params if isinstance(p, click.Option) and p.name == "story_kind")
    assert "kids" in kind_opt.type.choices


def test_kids_command_exists():
    cmd = _get_command("kids")
    assert isinstance(cmd, click.Command)
