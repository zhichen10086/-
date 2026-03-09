from pathlib import Path

from src.agent import Action, Skill, SkillStore


def test_save_load_and_match(tmp_path: Path):
    store = SkillStore(tmp_path)
    s = Skill(
        name="open_notepad",
        description="打开记事本并输入模板",
        trigger_keywords=["记事本", "notepad"],
        actions=[Action(kind="hotkey", args={"keys": ["win", "r"]})],
    )
    store.save(s)
    loaded = store.load_all()
    assert len(loaded) == 1
    assert loaded[0].name == "open_notepad"
    assert store.match("帮我打开记事本")
