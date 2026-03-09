# 自成长屏幕操作 Agent（MVP）

这是一个**可在日常生活场景中不断“长技能”**的桌面自动化原型：
- 通过一次人工演示（demo JSON）学习动作序列；
- 自动沉淀为可复用 skill（JSON）；
- 按任务文本匹配 skill 并执行（支持键盘/鼠标动作）。

> 默认是 **dry-run**（只打印动作），避免误触发。只有加 `--real` 才会真实操作。

## 安装

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 1) 让它“长出一个技能”

```bash
python src/agent.py grow \
  --name expense_entry \
  --description "打开记账页面" \
  --demo demo.json
```

执行后会在 `skills/expense_entry.json` 生成技能。

## 2) 让它替你执行任务

```bash
# 安全预演（默认）
python src/agent.py run --task "帮我记账"

# 真实执行（会操作键盘鼠标）
python src/agent.py run --task "帮我记账" --real
```

## demo.json 格式

```json
{
  "trigger_keywords": ["关键词1", "关键词2"],
  "actions": [
    {"kind": "move_click", "args": {"x": 100, "y": 200}},
    {"kind": "hotkey", "args": {"keys": ["ctrl", "c"]}},
    {"kind": "type", "args": {"text": "hello"}},
    {"kind": "wait", "args": {"seconds": 1.5}}
  ]
}
```

## 下一步建议（你要的“不断成长”）

1. 接入屏幕理解：
   - OCR（Tesseract/PaddleOCR）提取文字；
   - UI 检测（如 YOLO）定位按钮、输入框。
2. 接入“演示录制器”：
   - 记录真实鼠标/键盘事件，自动导出 demo JSON。
3. 接入策略模型：
   - 根据当前屏幕状态 + 任务目标，动态选择或组合多个 skill。
4. 增加安全护栏：
   - 危险操作二次确认、白名单窗口、紧急停止热键。
