# how-to — 三支柱操作手册

> 核实日期 2026-12-19，全程经 SOCKS5 192.168.0.254:2005（出口 154.12.63.18）与 DuckDuckGo + GitHub API 聚合搜索 + 逐页官网核实。

## 支柱① AWS Device Farm — 1,000 免费分钟真机基准

官网实核（aws.amazon.com/device-farm/pricing）：
- **一次性 1,000 设备分钟免费**（限时促销；标准 Free Tier 是 250 分钟）。
- 之后 $0.17/设备分钟；包月不限量 $250/月起（本项目用不到）。

步骤：
1. 登录 AWS Console（本机访问海外走 SOCKS5 `127.0.0.1:2000`）。账号 `jiumu89@sina.com`，凭据在识海私藏库 `10-笔记/01-账号凭据/本地账号/aws.amazon.com/`。
2. Console → **Device Farm** → 左侧 **Remote access** → 选区域（`us-east-1` 设备最全）→ 平台过滤 Android → 挑一台在列设备（优先近三代 Pixel/三星）→ **Start session**。
3. 会话里是设备实时画面（浏览器投屏），在设备 Chrome 地址栏输入目标网址，人工走查：首屏、滚动、表单、跳转、深色模式等；边看边记。
4. **预算**：1,000 分钟 ≈ 16.7 小时设备时间。建议分轮：每轮 10 个 URL × 3 台设备 × 5 分钟 = 150 分钟，可跑 ~6 轮；每轮结果记入 backlog 任务 notes + `out/` CSV。
5. **防超支**：Cloud Billing → Budgets/告警设 $0 阈值邮件告警；免费分钟用尽后自动转 $0.17/分钟计费。
6. 可选 CLI 化（需 aws cli + 本账号 key，经代理）：
   ```powershell
   aws devicefarm list-devices --service-type REMOTE_ACCESS --arn <fleet-arn>   # 在列设备
   aws devicefarm create-remote-access-session --project-arn <proj> --remote-access-device-fleet-arn <fleet>
   ```

## 支柱② GitHub Actions + emulator-action — 长期白嫖

选型（GitHub API 实核）：
- **[Malinskiy/action-android](https://github.com/Malinskiy/action-android)**（197★）：`emulator-run-cmd@release/0.1.6` 一个 action 完成「装 SDK→起模拟器→等 boot→执行 cmd→停模拟器」，README 明示 ubuntu-latest 需 KVM（标准 runner 自带 `/dev/kvm`）。输入：`api` / `tag`(default|google_apis) / `abi`(x86 最快) / `hardwareProfile`(如 pixel_5) / `cmd` / `bootTimeout`(默认 600s)。自带 `artifacts/logcat.log`。
- 备选：`reactivecirculator/emulator-action`、`vgaidarji/android-github-actions-emulator`（47★）、`droidrun/mobilerun`（10.4k★，开源框架可接云手机机队，含免费额度后转付费）。

步骤：
1. 本目录 `git init` 后推到 GitHub（**公共仓库 = Actions 分钟不限**；私有仓库 2,000 分钟/月也够）。
2. Actions → **android-url-check** → Run workflow → 填 `url`（必填）与 `api`（默认 34）。
3. 流程：Enable KVM → `am start -a android.intent.action.VIEW -d <url>` 在系统浏览器开网址 → `sleep 25` 等渲染 → `screencap` 截图 + `dumpsys window` 记焦点 → upload-artifact 归档 `screenshot.png` + `logcat.log`。
4. 单次运行约 5–8 分钟 runner 时间；公共仓库成本 $0。可加 schedule（如每周一）做例行回归。
5. 注意：runner 出口是 GitHub 的 IP，**不经 200 池**（192.168.0.254 是内网地址）；若 CI 内需要指定美国出口 IP，需经 u1 公网转发 SOCKS，待议。

## 支柱③ 200 出口 IP 池 — HTTP 层批量扫测

池规格（2026-12-19 抽验 4 口全通）：
- `192.168.0.254` SOCKS5，`port = 51000 + n×10`，n=1..200 → us001(51010)=38.55.162.135 … us200(53000)=38.55.166.130。
- 与 u1「200 个养号出口 IP」同段（00-CENTRAL task-93）。本机直连可达。

```powershell
python scripts/proxy_sweep.py pool                # 生成 config/proxy-pool.json（200 条）
python scripts/proxy_sweep.py probe --sample 8    # 抽 8 口探出口IP → out/probe_<date>.csv
python scripts/proxy_sweep.py probe               # 全量 200 口探活台账
python scripts/proxy_sweep.py sweep --url https://your-site.com      # 每出口测URL（内置跟随跳转）
```

sweep 每行记录：tag、proxy、http_code、time_total、ttfb、size、redirects、url_effective。
用途：200 个美国 IP 批量核查站点可达性、防封/风控一致性、地域与 CDN 命中；视觉问题再交给支柱②截图确认。

## 三支柱分工

| 问题 | 用哪个 |
|---|---|
| 「真机上长什么样、交互是否正常」 | ① Device Farm（一次性基准） |
| 「每次改动后自动回归截图」 | ② GitHub Actions（长期免费） |
| 「200 个出口 IP 下 HTTP 层是否都通/一致」 | ③ sweep（秒级批量） |