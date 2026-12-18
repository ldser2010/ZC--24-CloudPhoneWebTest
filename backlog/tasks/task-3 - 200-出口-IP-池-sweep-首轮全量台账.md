---
id: task-3
title: 200 出口 IP 池 sweep 首轮全量台账
status: To Do
assignee: []
created_date: '2026-12-18 21:14'
updated_date: '2026-12-18 21:15'
labels: []
dependencies: []
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
192.168.0.254 SOCKS5 池（port=51000+n*10, us001..us200）：probe 全量 200 口出口 IP 台账 + 对目标站点 sweep 一轮，核查可达性/TTFB/重定向/地域一致性。脚本 scripts/proxy_sweep.py 已就位。
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 out/probe_*.csv 覆盖 200 口（失败口有标注）
- [ ] #2 至少一个目标站点 sweep CSV 落盘
- [ ] #3 异常出口（超时/非美IP/被墙）单独列出
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-19 烟测通过：probe 全量 200 口 → out/probe_20261219.csv（200 行，us001=38.55.162.135 … us200=38.55.166.130，全 38.55.16x 段）；sweep https://example.com 全量 200 口 → out/sweep_20261219.csv（200 行全 200，TTFB ~2.1s）。AC#1 已满足；AC#2 待真实目标站点；AC#3 待汇总异常口。脚本修复：sweep 子命令不认 -L（curl -L 已内置），三份文档已同步。
<!-- SECTION:NOTES:END -->
