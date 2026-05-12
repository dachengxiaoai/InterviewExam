---
description: 运行企业问答 CLI（SQLite + knowledge/），传入自然语言问题
argument-hint: "[你的问题，例如：张三的部门是什么？]"
---

## 用法

在用户消息中提出的问题为：**$ARGUMENTS**

请以仓库 **根目录**（含 `enterprise-qa-data`、`scripts`）为上下文，在项目终端执行：

### Windows（推荐）

```text
powershell -ExecutionPolicy Bypass -File scripts/run-enterprise-qa.ps1 "$ARGUMENTS"
```

### macOS / Linux

```text
bash scripts/run-enterprise-qa.sh "$ARGUMENTS"
```

若首次使用，可先执行：`powershell -ExecutionPolicy Bypass -File scripts/setup.ps1` 或 `bash scripts/setup.sh`

将终端输出原文返回给用户。
