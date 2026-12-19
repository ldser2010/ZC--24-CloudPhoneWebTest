---
id: task-4
title: 演示②：他机模拟器 + 局域网 adb/scrcpy 调试 + WhatsApp 拉起测试
status: To Do
assignee: []
created_date: '2026-12-18 23:09'
updated_date: '2026-12-19 12:31'
labels: []
dependencies: []
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
187.201 装 cmdline-tools/emulator/API34 镜像起模拟器；186 经局域网 adb connect 连过去调试（chrome://inspect / scrcpy）；装 WhatsApp + Chrome，开 yunpot.com 点按钮拉起 WhatsApp，screencap 取证。
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 186 上 adb connect 187.201 模拟器成功
- [ ] #2 yunpot.com 按钮点击后 ResumedActivity 为 WhatsApp 包名
- [ ] #3 截图证据落 out/ 并展示
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-19 09:2x demo② 主链打通: VM(android-34 google_apis r13 + cmdline-tools 17093898 + JRE21 脱根修复 + swiftshader_indirect) emulator boot 57.9s; LAN 路径 186 adb connect 10.117.187.201:5556 (VM python3 fwd 5556->5555); WhatsApp 176MB universal APK 安装 Success + monkey 拉起 ResumedActivity=com.whatsapp/.registration.app.EULA; Chrome(google_apis 自带) 加载 yunpot.com 成功(顶栏 No internet 仅 connectivity 探针误报, 主帧正常); 站点 HTML 无 whatsapp 字符串(首页/海林均无 WA 按钮, WA 拉起=app 本体); 可视化: scrcpy v5.1 自 186 镜像+反控, 窗口 ZC24-EMU (PID 55160). 证据 out/demo2_*.png. 余: demo① Device Farm Remote Access; WA onboarding 交互可选.

09:40 WA onboarding 全链: EULA Alert(OK) -> Agree and continue(540,1998) -> NotifPermissionPrimer(Continue 540,2186) -> GrantPermissionsActivity Allow-Notifications(Allow) -> SCREEN5/RES5 见后续屏。坑: uiautomator dump 在 WA 屏 NPE 需 --compressed+重试; TapNode 正则须精确 text=X (含 | 或 [^"]* 会截掉 bounds); pwsh 双引号串内 \" 不转义会 ParserError, notes 用单引号。VM 31G/20G 可用; WA RSS 288MB; scrcpy ZC24-EMU 同步可见可手动。

2026-12-19 09:50-10:20 抗卡路线 redroid 落地: ① VM docker 29.7.2 + binder 模块/binderfs 齐 + /dev/dri(card0/renderD128) 在; ② 坑: dockerd 掉-in drop-in 里挂死 SOCKS socks5://192.168.0.128:2000 (curl 直连 401/0.18s vs daemon TLS timeout) → sudo sed 注释 Environment + systemctl restart docker 修好; ③ 1ms.run 镜像 blob 通道卡死(0 字节增长), docker.io 直连与 daocloud 均通; ④ redroid/redroid:14.0.0-latest 拉取+容器 --privileged -p 5557:5555 (5555 被模拟器 adbd 环回占) → adb connect 即通, Android 14 redroid14_x86_64, boot_completed=1 约 30s; ⑤ WA 安装+monkey 拉起 A/B 对比见 demo2_15/16; scrcpy 窗口 ZC24-REDROID 与 ZC24-EMU 并排。star 矩阵: redroid(remote-android/redroid-doc 7342, GPU enabled Android in Cloud)/budtmo docker-android 16317(12-18 活跃)/waydroid 12711/cuttlefish 772/damru 396(redroid+Playwright CDP AI 抓取)/ika 186。

2026-12-19 20:30 资源实测对比（用户问图1卡/图2还行+资源账）: 图1=AVD demo 全虚拟化: **两个 qemu 进程并存**(pid 250850 -gpu host 僵尸 RSS 257MB + pid 253387 -gpu swiftshader_indirect RSS 4.62GB/CPU 27.9%), hw.cpu.ncore=4, 无 hw.RamSize(默认), AVD 目录 1.5G, 虚拟 data 分区 10G, 启动 57.9s, scrcpy 1.1fps; 图2=redroid 容器: MEM 1.216GiB(3.88%)/CPU 192.6%(活动期)/镜像 2.98GB/BlockIO 读632M 写31M, boot≈30s, scrcpy 10.5fps, tap→屏 117-147ms; 差异根因: QEMU 板级仿真+嵌套KVM+swiftshader 软件GPU vs 容器共享 VM 内核+binderfs 原生 CPU; 僵尸 qemu 待杀; redroid 待加 --restart unless-stopped + gpu.mode=host(VM 有 /dev/dri renderD128) + Mem/Cpu 限额 + ws-scrcpy/LAN/MTU 修视频通道; 模拟器保留位=GMS/Play/ARM翻译/相机传感器/快照。VM 8C/31G(可用18G)/load 4.2。
<!-- SECTION:NOTES:END -->
