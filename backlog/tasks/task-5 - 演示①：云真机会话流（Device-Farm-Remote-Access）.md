---
id: task-5
title: 演示①：云真机会话流（Device Farm Remote Access）
status: To Do
assignee: []
created_date: '2026-12-18 23:09'
updated_date: '2026-12-19 01:31'
labels: []
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
AWS Console → Device Farm → Remote Access 起安卓真机会话，浏览器串流直接点按；测 yunpot.com 按钮拉起 WhatsApp。免费 1000 分钟内。
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 会话流页面可点按
- [ ] #2 WhatsApp 拉起证据（截图）
- [ ] #3 消耗分钟数记录
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-19 demo① 改向落账：无 AWS 凭据且用户未定注册 → 主路线改 187.201 会话流（scrcpy/adb，证据并入 task-4/demo2_*）；AWS Device Farm 留 task-460 可选；h2-104 常驻评估 task-461；决策见 backlog decision。
<!-- SECTION:NOTES:END -->
