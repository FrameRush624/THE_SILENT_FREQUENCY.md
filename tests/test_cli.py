from silent_frequency import cli


def test_shorts_prompts_exports_all_three_plans(monkeypatch):
    calls = []
    monkeypatch.setattr(
        "sys.argv",
        ["silent-frequency", "shorts-prompts"],
    )
    monkeypatch.setattr(
        cli,
        "export_prompt_sheet",
        lambda plan, output: calls.append((plan, output)) or output,
    )

    assert cli.main() == 0
    assert len(calls) == 3
    assert calls[0][0].endswith("short_01_camera_09_asset_plan.json")
    assert calls[1][0].endswith("short_02_the_voice_asset_plan.json")
    assert calls[2][0].endswith("short_03_subject_017_asset_plan.json")
    assert all(output.startswith("production/") for _, output in calls)
