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
## demo② 云手机会话（VM 187.201 + 186 局域网）

### 起链路（人手动 / 脚本皆可）
1. 186 桌面登录 Administrator → 计划任务 `VMware-AutoStart-All` 拉起 VM `10.117.187.201`
2. VM 内起模拟器（已装好，一次性）：
   `export ANDROID_HOME=$HOME/android-sdk JAVA_HOME=$HOME/jdk21x/usr/lib/jvm/java-21-openjdk-amd64`
   `nohup $ANDROID_HOME/emulator/emulator -avd demo -no-window -no-audio -no-boot-anim -gpu swiftshader_indirect -accel on -wipe-data > /tmp/emu.log 2>&1 &`
   `nohup python3 -c '<fwd: 0.0.0.0:5556 -> 127.0.0.1:5555>' > /tmp/fwd.log 2>&1 &`
3. 186：`adb connect 10.117.187.201:5556`；可视化+反控：`tools\scrcpy\scrcpy-win64-v5.1\scrcpy.exe -s 10.117.187.201:5556 --window-title ZC24-EMU`

### 自动化（Cursor / DSH 通用）
- 点击：`adb -s 10.117.187.201:5556 shell input tap X Y`（坐标取自 `uiautomator dump` bounds 中心）
- dump：`uiautomator dump --compressed` + pull；**WA 等屏上普通 dump 会 NPE（childNafCheck），必须 --compressed + 重试**
- TapNode 正则坑：模式里带 `|` 或 `[^"]*` 会把 bounds 截掉 → 空返回；用精确 `text="X"`
- 前台判定：`dumpsys activity activities | grep topResumedActivity`

### WhatsApp onboarding 链（2026-12-19 实测）
`monkey -p com.whatsapp -c android.intent.category.LAUNCHER 1` → EULA 上 Alert 点 `OK` → `Agree and continue` → `Continue`(通知 primer) → `Allow`(系统权限弹窗) → `RegisterPhone` 手机号输入屏。证据 out/demo2_10~14*.png。

### 架构路线（decision 见台账）
- demo 层：187.201 VM 模拟器 + scrcpy 会话（零注册，已打通）
- 常驻层：h2-104（WIN-SSHFSBOAKM3，WinRM 10.117.104.0:64605，闲置）评估常开安卓宿主（task-461）
- 真机营销层：AWS Device Farm Remote Access，需注册账号（task-460 可选）

## demo①（task-5）路线
AWS Device Farm Remote Access 浏览器流式真机会话（注册后做）；无注册替代 = 上面 scrcpy/adb 会话流即"云真机会话"。headed 浏览器验证可用 `headed-browser-testing` skill（Chrome DevTools MCP）。


## 抗卡路线：redroid（容器化安卓，2026-12-19 落地）

- 形态：Android 跑在 docker 容器里（host 内核 + binderfs），**无 QEMU 虚拟化层**；VM 实测 binder/binderfs ✅、/dev/dri renderD128 ✅
- 起法：`docker run -d --name redroid14 --privileged -p 5557:5555 redroid/redroid:14.0.0-latest`（5555 留给模拟器 adbd 环回做 A/B）
- 接入：`adb connect 10.117.187.201:5557`；scrcpy `-s 10.117.187.201:5557 --window-title ZC24-REDROID`
- 坑：① dockerd drop-in 挂死 SOCKS 代理 → 注释 `/etc/systemd/system/docker.service.d/*proxy.conf` 的 Environment 后 restart docker；② 1ms.run 镜像 blob 卡死，用 docker.io 直连或 docker.m.daocloud.io 前缀；③ zc sudo 口令同 SSH（honghu2016）
- 选型矩阵（GitHub stars / 活跃度 2026-12-19）：redroid(remote-android 7.3k, GPU-enabled Android-in-Cloud)｜budtmo/docker-android 16.3k(12-18 活跃, 带 Web UI/noVNC)｜waydroid 12.7k(宿主 GPU virgl, 偏桌面)｜cuttlefish 772(Google 参考 VDI)｜damru 396(redroid+Playwright CDP, AI 抓取)｜ika 186(Android 16 x86-64)
- 结论：headless+AI 自动化=redroid；要 Web 可视多设备=budtmo；桌面真 GPU=waydroid/h2-104


## 资源账与选型（2026-12-19 20:30 实测）

| 项 | 图1 AVD 模拟器（全虚拟化） | 图2 redroid 容器（共享内核） |
|---|---|---|
| 形态 | QEMU 板级仿真 + 嵌套 KVM（VMware guest 内） | docker 容器共享 VM 内核 + binderfs |
| 内存 | qemu RSS **4.62GB**（另僵尸进程 0.26GB） | **1.22GB**（3.9%） |
| CPU | hw.cpu.ncore=4，实测 27.9% 空闲/活动尖峰 | 实测 192.6%（≈2 核，活动期） |
| 存储 | AVD 目录 1.5G + 虚拟 data 10G + 系统镜像另计 | 镜像 2.98GB + 层增量小 |
| 启动 / scrcpy fps | 57.9s / **1.1** | ≈30s / **10.5** |
| 独有 | GMS/Play、ARM 翻译、相机/GPS/传感器、快照 | 多开便宜（一容器一机）、无 GMS |

**最优生产形态（redroid 路线）**：`--restart unless-stopped` + `redroid.gpu.mode=host`（挂 /dev/dri renderD128）+ Mem/Cpu 限额 + ws-scrcpy 网页多设备 + 视频通道修 LAN/MTU + VM 开机自启脱依赖桌面登录（或迁 h2-104 常开）。模拟器保留为 GMS/ARM/传感器回退位。


## 海外版模拟器路线（2026-12-19 22:50 定调）

- 「海外手机」= GMS+Play Store 镜像（`google_apis_playstore` / OpenGApps）+ Pixel 设备 profile + en-US + **ARM 翻译（libndk/libhoudini）** 跑海外 ARM-only 应用 + 海外 IP 出口；非独立产品线
- 候选：AVD playstore 镜像（Google 官方）｜Genymotion（free+SaaS，VBox 驱动免 Hyper-V）｜BlueStacks/LDPlayer/MEmu 海外版（消费级 GMS 预装）｜waydroid+opengapps+houdini（Linux）｜WSA+OpenGApps（需 Hyper-V）
- 宿主 h2-104 实测：63.9G RAM / Xeon E5-2682 v4 16C32T / **GTX 1060 6GB** / C: 38.6G free / Hyper-V Disabled（WHPX 不可用 → dism 启用+重启，或 Genymotion VBox）
- 海外出口：emulator `-http-proxy` 或宿主代理；可视化 scrcpy/ws-scrcpy 从 186 接


## ARM 翻译实测与清理记录（2026-12-19 23:10）

- AVD `google_apis` x86_64：abilist=`x86_64,arm64-v8a`，`/system/lib64` 翻译库命中 89 → **ARM64 翻译内置**；redroid abilist 含 arm 系
- 原生基线（同机同路径）：WA `am start -W` **TotalTime 999ms / WaitTime 1077ms**；微信 arm-only 启动耗时待 CDN 包补齐后量（weixin_80xx CDN 全 404、apkpure 403）
- h2-104：VT-x+SLAT 均 True、D: 198.9G free → **雷电9 海外版/LDPlayer 类免 Hyper-V 可行**（自带 VT-x 虚拟机管理器 + GMS 预装 + 多开器）
- 187.201 清理：AVD 栈 + redroid + prune 全删；坑记录：`pkill -f qemu-system` 自匹配 bash -c 自身 → 改 `pkill -x qemu-system-x86_64-headless`


## 雷电海外版商业应用蓝本（2026-12-19 23:30 联网搜索）

- **主形态 = 多开矩阵**：雷电多开器 + 多开同步（同步器）批量操作 N 个海外实例；场景：TikTok/Reels 矩阵号、WhatsApp 批量获客/客服、广告验证与本地化、电商上架（Shopee/Lazada/Amazon）、全球发行 QA、模拟器游戏
- **自动化骨架**：`ldconsole.exe`（list/create/remove/launch/runapp/adb 端口/reboot）；社区生态：AutoLDPlayer(145★)、cyandroemu(171★, Python 免 ADB 跨模拟器)、DiademMacro(63★ 宏)；可视化 scrcpy/ws-scrcpy
- **云化/扩容**：LDCloud 雷电云手机（浏览器托管 24/7）｜自托管 h2-104（16C32T+GTX1060 → 8-16 实例）+ 每实例住宅代理 IP 池 + 快照/克隆回滚｜对比：BlueStacks 多开、MEmu、Genymotion SaaS、AWS Device Farm、红手指/VMOS 海外
- **运营要点**：IP 池防关联、GMS 账号轮换、指纹随机化、fps/在线监控、成本模型（h2-104 摊销 vs LDCloud 月费/实例）
- **局限**：消费级血统（风控指纹、ldconsole 半官方、Windows-only、headless session0 坑、Houdini 翻译质量参差）
- **我们三 lane**：A 商业矩阵 = h2-104 雷电9海外×N + ldconsole + 代理池 + 快照；B CI 平权 = AVD playstore + adb/scrcpy；C 云 = LDCloud/Genymotion SaaS 按需


## 雷电海外版商业应用实锤与建议（2026-12-19 23:50 搜索）

- 官方功能实锤（ld-player.net/cn 词频）：**Multi 多开=11 / 同步 sync=4 / Google Play=5 / Cloud 云=2** → 商业面 = 多开矩阵 + 同步操作 + GMS + 云化四件套
- 自动化两路线：主机侧 `ldconsole` + AutoLDPlayer(145★, .NET 识图宏) + scrcpy 验收；guest 内代理 cyandroemu(171★, Python 多后端免 ADB, Termux in-guest)；**商业混合 = 主机 CLI 编排 + guest 内识图代理**
- 建议：三 lane 对冲（A 矩阵=雷电9海外 h2-104｜B CI=AVD playstore｜C 云=LDCloud/Genymotion SaaS）+ redroid Linux 回退已验证；h2-104 先两实例 PoC 测容量（fps≥15/实例、8-16 实例上限）；**IP 池+指纹随机+GMS 轮换先行于实例数**（矩阵死点是关联封禁不是性能）；成本规则：持续≥8 实例自托管胜、突发/免托管 LDCloud 胜、真机背书 AWS Device Farm(task-460)；KPI：每主机实例数 / fps / GMS 登录存活天数 / IP 封禁率 / 快照回滚秒
