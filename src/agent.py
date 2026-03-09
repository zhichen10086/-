from __future__ import annotations

import argparse
import json
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any



@dataclass
class Action:
    kind: str
    args: dict[str, Any]


@dataclass
class Skill:
    name: str
    description: str
    trigger_keywords: list[str]
    actions: list[Action]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "trigger_keywords": self.trigger_keywords,
            "actions": [asdict(a) for a in self.actions],
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Skill":
        return cls(
            name=raw["name"],
            description=raw["description"],
            trigger_keywords=list(raw.get("trigger_keywords", [])),
            actions=[Action(**a) for a in raw.get("actions", [])],
        )


class SkillStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, skill: Skill) -> Path:
        path = self.root / f"{skill.name}.json"
        with path.open("w", encoding="utf-8") as f:
            json.dump(skill.to_dict(), f, ensure_ascii=False, indent=2)
        return path

    def load_all(self) -> list[Skill]:
        skills: list[Skill] = []
        for f in sorted(self.root.glob("*.json")):
            with f.open("r", encoding="utf-8") as fp:
                skills.append(Skill.from_dict(json.load(fp)))
        return skills

    def match(self, task_text: str) -> list[Skill]:
        text = task_text.lower()
        result = []
        for skill in self.load_all():
            if any(k.lower() in text for k in skill.trigger_keywords):
                result.append(skill)
        return result


class DesktopExecutor:
    """执行层。默认 dry-run，只打印动作，避免误触发。"""

    def __init__(self, dry_run: bool = True) -> None:
        self.dry_run = dry_run

    def run(self, actions: list[Action]) -> None:
        for idx, action in enumerate(actions, start=1):
            print(f"[{idx}] {action.kind} -> {json.dumps(action.args, ensure_ascii=False)}")
            if self.dry_run:
                continue
            self._real_execute(action)

    def _real_execute(self, action: Action) -> None:
        import pyautogui

        if action.kind == "move_click":
            pyautogui.moveTo(action.args["x"], action.args["y"], duration=0.2)
            pyautogui.click()
        elif action.kind == "hotkey":
            pyautogui.hotkey(*action.args["keys"])
        elif action.kind == "type":
            pyautogui.typewrite(action.args["text"], interval=0.02)
        elif action.kind == "wait":
            time.sleep(float(action.args.get("seconds", 1)))
        else:
            raise ValueError(f"Unsupported action: {action.kind}")


def generate_skill_from_demo(name: str, description: str, demo_path: Path) -> Skill:
    """从录制的演示 JSON 生成 skill（MVP 版本）。"""
    with demo_path.open("r", encoding="utf-8") as f:
        demo = json.load(f)

    actions = [Action(kind=a["kind"], args=a.get("args", {})) for a in demo["actions"]]
    trigger_keywords = demo.get("trigger_keywords") or [name]
    return Skill(name=name, description=description, trigger_keywords=trigger_keywords, actions=actions)


def build_cli() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Self-growing desktop skill agent (MVP)")
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("grow", help="从 demo 生成新 skill")
    g.add_argument("--name", required=True)
    g.add_argument("--description", required=True)
    g.add_argument("--demo", required=True)
    g.add_argument("--skills-dir", default="skills")

    r = sub.add_parser("run", help="按任务文本匹配 skill 并执行")
    r.add_argument("--task", required=True)
    r.add_argument("--skills-dir", default="skills")
    r.add_argument("--real", action="store_true", help="真实执行鼠标键盘（默认 dry-run）")
    return p


def main() -> None:
    args = build_cli().parse_args()
    store = SkillStore(Path(args.skills_dir))

    if args.cmd == "grow":
        skill = generate_skill_from_demo(args.name, args.description, Path(args.demo))
        path = store.save(skill)
        print(f"skill created: {path}")
        return

    if args.cmd == "run":
        matched = store.match(args.task)
        if not matched:
            print("未匹配到 skill。请先用 grow 命令学习一次你的演示。")
            return
        executor = DesktopExecutor(dry_run=not args.real)
        for skill in matched:
            print(f"执行 skill: {skill.name} ({skill.description})")
            executor.run(skill.actions)


if __name__ == "__main__":
    main()
