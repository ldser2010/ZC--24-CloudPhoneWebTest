# AGENTS.md — ZC--24-CloudPhoneWebTest 入口

> 国外网址测试项目：云手机真机基准 + CI 长期白嫖 + 200 出口 IP 池 HTTP 层扫测。
> 操作手册（真源）：`docs/how-to.md`。台账：`backlog/tasks/`。聊天不是真源。

## 1. 三支柱

| 支柱 | 用途 | 免费度 |
|---|---|---|
| ① AWS Device Farm Remote Access | 真机可视化基准（一轮吃完） | 一次性 1,000 设备分钟（限时促销，标准 250），后 $0.17/分钟 |
| ② GitHub Actions + emulator-action | 可重复的安卓模拟器开网址→截图→logcat 归档 | 公共仓库 Actions 分钟不限；私有 2,000 分钟/月 |
| ③ 200 出口 IP 池 sweep | HTTP 层批量测可达性/TTFB/重定向/地域一致性 | 全免费（本机资源） |

## 2. 出口 IP 池（已核实 2026-12-19）

- 入口 `192.168.0.254`，SOCKS5，端口公式 **`port = 51000 + n×10`，n=1..200**（us001→51010 … us200→53000）。
- 抽验：us001=38.55.162.135、us002=38.55.163.145、us199=38.55.160.157、us200=38.55.166.130，全部 38.55.16x 段美国出口。
- 与 u1 的「200 个养号出口 IP」同段（00-CENTRAL task-93 提及）；本机→192.168.0.254 **直连可达，不需代理**。
- 池清单 `config/proxy-pool.json`，由 `scripts/proxy_sweep.py pool` 生成。

## 3. 常用命令

```powershell
cd F:\01-Projects\ZC--24-CloudPhoneWebTest
python scripts/proxy_sweep.py pool                          # 生成/重写池清单
python scripts/proxy_sweep.py probe [--sample 8]            # 探每口出口IP → out/probe_<date>.csv
python scripts/proxy_sweep.py sweep --url https://目标      # 每出口测URL → out/sweep_<date>.csv（内置跟跳转）
```

GitHub Actions：仓库页 Actions → `android-url-check` → Run workflow → 填 URL/API。
产物：`screenshot.png` + `artifacts/logcat.log`（upload-artifact 归档）。

## 4. 网络铁律（承 00-CENTRAL）

- 本机访问海外网页/下载走 SOCKS5 `127.0.0.1:2000`；探活先 `curl --socks5 127.0.0.1:2000 https://api.ipify.org`。
- AWS 账号凭据在 识海私藏库 `10-笔记/01-账号凭据/本地账号/aws.amazon.com/`（jiumu89@sina.com）。
- GitHub Actions runner 出口是 GitHub 的 IP，**不经过 200 池**（192.168.0.254 是内网地址，runner 够不着）；要在 CI 里用指定出口需经 u1 公网转发，待议。

## 5. 台账

- `backlog task list --plain` 开场必查；过程 `--append-notes`；完成勾 AC 再 Done。
- 结果 CSV 落 `out/`，结论进任务 notes，别只留在聊天里。