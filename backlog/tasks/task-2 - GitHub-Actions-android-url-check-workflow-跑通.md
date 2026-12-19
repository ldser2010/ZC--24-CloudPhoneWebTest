---
id: task-2
title: GitHub Actions android-url-check workflow 跑通
status: To Do
assignee: []
created_date: '2026-12-18 21:14'
updated_date: '2026-12-18 23:09'
labels: []
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
推仓库到 GitHub（公共仓库分钟不限），Actions → android-url-check → workflow_dispatch 填 URL，产出 screenshot.png + logcat 归档。action 选型 Malinskiy/action-android/emulator-run-cmd@release/0.1.6（README 已核实输入项）。
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 仓库已推 GitHub
- [ ] #2 至少一次 Run workflow 成功并留下截图 artifact
- [ ] #3 单次运行耗时与分钟数有记录
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-19 两轮实测判「headless 截图路线不够用」：run1 缺 system-images;android-34;default;x86（api32+ 只发 x86_64）；run2 改 x86_64 后 emulator boot failed。用户裁决转①云真机会话流 + ②他机模拟器局域网调试（task-4/task-5）。GH Actions workflow 保留作回归用。
<!-- SECTION:NOTES:END -->
