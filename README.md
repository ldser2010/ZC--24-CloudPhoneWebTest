# ZC--24-CloudPhoneWebTest — 国外网址测试（云手机 + 出口IP池）

用「国外免费云手机 + 200 个美国出口 IP」测试网址（网站/落地页）在海外安卓环境与多出口 IP 下的表现。

## 三支柱

1. **AWS Device Farm**（一次性）：Remote Access 真机会话，用掉账户限时赠送的 **1,000 免费设备分钟**做一轮可视化基准。
2. **GitHub Actions + Android emulator**（长期）：`android-url-check` workflow 在免费 runner 上起模拟器、打开网址、截图并归档 logcat。公共仓库分钟数不限。
3. **200 出口 IP 池 sweep**（秒级）：`192.168.0.254` SOCKS5 池（us001–us200 → 端口 51010–53000，步长 10），逐出口测 HTTP 状态/TTFB/重定向/体积。

## 快速开始

```powershell
# 出口IP池探活（全量或抽样）
python scripts/proxy_sweep.py probe --sample 8

# 用全部 200 出口测一个网址（脚本内置跟随跳转）
python scripts/proxy_sweep.py sweep --url https://your-site.com

# GitHub：推仓库后 Actions → android-url-check → Run workflow → 填 URL
```

详细步骤、预算与分工见 [docs/how-to.md](docs/how-to.md)。