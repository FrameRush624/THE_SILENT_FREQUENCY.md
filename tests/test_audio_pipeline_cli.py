from silent_frequency import cli


def test_prepare_shorts_audio_runs_all_local_stages(monkeypatch):
    calls = []
    monkeypatch.setattr("sys.argv", ["silent-frequency", "prepare-shorts-audio"])
    monkeypatch.setattr(cli, "generate_sound_pack", lambda output: calls.append(("sfx", output)) or [1, 2])
    monkeypatch.setattr(cli, "synthesize_voice_script", lambda script, output, executable: calls.append(("voice", script, output, executable)) or [1])
    monkeypatch.setattr(cli, "execute_mix_plan", lambda plan: calls.append(("mix", plan)) or [1, 2, 3])

    assert cli.main() == 0
    assert [call[0] for call in calls] == ["sfx", "voice", "mix"]
