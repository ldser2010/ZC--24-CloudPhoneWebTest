---
id: task-3
title: 200 出口 IP 池 sweep 首轮全量台账
status: To Do
assignee: []
created_date: '2026-12-18 21:14'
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
