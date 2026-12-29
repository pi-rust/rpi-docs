# -*- coding: utf-8 -*-
import os, subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
SLIDES = os.path.join(BASE, "slides-noqr")
PNGS = os.path.join(BASE, "png-noqr")
# Slides are opened from slides-noqr/, so assets resolve relative to the package
# and the generated HTML stays portable instead of embedding a local path.
ASSETS = "../assets"

INK = "#101113"
INK2 = "#2b2c2a"
PAPER = "#f4f1e9"
WHITE = "#fffdf8"
MUTED = "#6f706d"
ORANGE = "#ec6b38"
ORANGE_DEEP = "#a84422"
MINT = "#588b79"
BLUE = "#557f9e"
VIOLET = "#7a6aa2"
GOLD = "#9b7d3e"

REPO = "github.com/bigfish1913/pi-rust"

CSS = """
*{box-sizing:border-box;}
html,body{margin:0;padding:0;width:1080px;height:1440px;overflow:hidden;background:#f4f1e9;}
body{font-family:"Noto Sans CJK SC","Noto Sans","DejaVu Sans",sans-serif;color:#101113;-webkit-font-smoothing:antialiased;}
.slide{position:relative;width:1080px;height:1440px;padding:44px 60px 30px;overflow:hidden;background:#f4f1e9;display:flex;flex-direction:column;}
.slide:before{content:"";position:absolute;inset:0;pointer-events:none;opacity:.5;
  background-image:linear-gradient(rgba(16,17,19,.035) 1px, transparent 1px),linear-gradient(90deg, rgba(16,17,19,.035) 1px, transparent 1px);
  background-size:60px 60px;mask-image:linear-gradient(180deg, rgba(0,0,0,.7), transparent 72%);}
.content{position:relative;z-index:1;height:100%;display:flex;flex-direction:column;}
.top{display:flex;justify-content:space-between;align-items:center;height:58px;padding-bottom:14px;border-bottom:1px solid rgba(16,17,19,.14);margin-bottom:24px;flex:none;}
.brand{display:flex;align-items:center;gap:12px;}
.brand img{width:44px;height:44px;display:block;}
.brand .name{font-size:22px;font-weight:800;letter-spacing:-.03em;}
.brand .sep{width:1px;height:22px;background:rgba(16,17,19,.2);margin:0 4px;}
.brand .tag{font-family:"JetBrains Mono",monospace;font-size:14px;color:#6f706d;letter-spacing:.02em;}
.page{font-family:"JetBrains Mono",monospace;font-size:17px;color:#6f706d;letter-spacing:.04em;}
.kicker{font-family:"JetBrains Mono",monospace;font-size:17px;letter-spacing:.1em;color:#ec6b38;font-weight:600;flex:none;}
h1{font-size:88px;line-height:1.04;letter-spacing:-.06em;font-weight:900;margin:0;}
h2{font-size:62px;line-height:1.1;letter-spacing:-.05em;font-weight:900;margin:0;}
h2 em,h1 em{font-style:normal;color:#ec6b38;}
.sub{font-size:24px;color:#6f706d;line-height:1.45;margin-top:12px;}
.mono{font-family:"JetBrains Mono","Noto Sans CJK SC",monospace;}
.muted{color:#6f706d}
.orange{color:#ec6b38}
.card{background:#fffdf8;border:1px solid rgba(16,17,19,.14);border-radius:3px;}
.card.orange-l{border-left:5px solid #ec6b38;}
.card.ink-l{border-left:5px solid #101113;}
.card.mint-l{border-left:5px solid #588b79;}
.card.blue-l{border-left:5px solid #557f9e;}
.card.violet-l{border-left:5px solid #7a6aa2;}
.pill{display:inline-flex;align-items:center;gap:8px;border:1px solid rgba(16,17,19,.2);background:#fffdf8;color:#101113;border-radius:2px;padding:6px 12px;font-size:19px;font-weight:700;white-space:nowrap;}
.pill.orange{border-color:rgba(236,107,56,.5);background:rgba(236,107,56,.08);color:#a84422;}
.pill.dark{background:#101113;border-color:#101113;color:#fffdf8;}
.pill.violet{border-color:rgba(122,106,162,.45);background:rgba(122,106,162,.09);color:#5b4a82;}
.flowstep{border:1px solid rgba(16,17,19,.14);background:#fffdf8;padding:10px 12px;font-size:16px;color:#2b2c2a;line-height:1.4;border-radius:2px;}
.flowstep .n{display:block;font-family:"JetBrains Mono",monospace;font-size:13px;font-weight:700;color:#ec6b38;margin-bottom:3px;}
.small{font-size:20px;color:#6f706d;line-height:1.45;}
.footer{margin-top:auto;padding-top:12px;border-top:1px solid rgba(16,17,19,.14);display:flex;justify-content:space-between;align-items:center;gap:20px;font-size:15px;color:#6f706d;flex:none;}
.footer .src{font-family:"JetBrains Mono",monospace;font-size:13px;white-space:nowrap;}
.imgframe{background:#fffdf8;border:1px solid rgba(16,17,19,.16);padding:7px;border-radius:2px;overflow:hidden;}
.imgframe img{display:block;width:100%;height:100%;object-fit:contain;}
.cap{font-size:16px;color:#6f706d;margin-top:8px;line-height:1.35;display:flex;justify-content:space-between;gap:10px;}
.statnum{font-family:"JetBrains Mono",monospace;font-weight:800;letter-spacing:-.05em;line-height:1;}
.rule{height:1px;background:rgba(16,17,19,.12);}
"""

def page(content, num, total, footer_left, footer_right):
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>{CSS}</style></head>
<body><div class="slide"><div class="content">
<div class="top">
  <div class="brand">
    <img src="{ASSETS}/rpi-logo.png" alt="rpi logo">
    <span class="name">rpi</span><span class="sep"></span>
    <span class="tag">Rust-native coding-agent runtime · 2026-12 内存横评</span>
  </div>
  <div class="page">{num:02d} / {total:02d}</div>
</div>
{content}
<div class="footer"><span>{footer_left}</span><span class="src">{footer_right}</span></div>
</div></div></body></html>"""

slides = []

def add(content, footer_left="同一任务 shop_tdd · 3 轮中位 · cgroup v2 + 200ms 采样 · 数据 2026-12-25", footer_right="github.com/DavidHinton-xcpc/rpi-benchmarks"):
    slides.append((content, footer_left, footer_right))

# ================= 1 COVER =================
add(f"""
<div style="display:flex;flex-direction:column;flex:1;min-height:0;">
  <div class="kicker">rpi · WorkRPi 桌面端 · 2026-12 内存实测</div>
  <h1 style="margin-top:20px;font-size:84px;">同为 Rust 重写桌面端<br>真堆内存<em>差 2.7 倍</em></h1>
  <div class="sub" style="font-size:25px;margin-top:16px;white-space:nowrap;">WorkRPi 桌面 vs OpenCode Rune · 同一道修 Bug 任务 · 3 轮中位数</div>

  <div class="card" style="margin-top:28px;padding:24px 30px 20px;flex:1;display:flex;flex-direction:column;">
    <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px;">
      <span style="font-size:23px;font-weight:800;">峰值 RSS（MiB）</span>
      <span class="mono" style="font-size:16px;color:#6f706d;">同一任务 · 越低越轻</span>
    </div>
    <div style="display:grid;grid-template-columns:300px 1fr 140px 140px;gap:14px;align-items:center;flex:1;border-bottom:1px solid rgba(16,17,19,.09);">
      <div><div style="font-size:30px;font-weight:800;">WorkRPi 桌面</div><div class="small" style="font-size:17px;">Rust + GPUI 原生桌面</div></div>
      <div style="height:46px;background:#ece8dd;"><div style="width:65.76%;height:100%;background:#ec6b38;"></div></div>
      <div class="mono" style="font-size:42px;font-weight:800;text-align:right;color:#a84422;">414.0</div>
      <div style="text-align:right;"><div class="small" style="font-size:15px;">真堆 Anon</div><div class="mono" style="font-size:28px;font-weight:800;color:#ec6b38;">121.1</div></div>
    </div>
    <div style="display:grid;grid-template-columns:300px 1fr 140px 140px;gap:14px;align-items:center;flex:1;">
      <div><div style="font-size:30px;font-weight:800;">OpenCode Rune</div><div class="small" style="font-size:17px;">Rust/Rune 原生桌面</div></div>
      <div style="height:46px;background:#ece8dd;"><div style="width:100%;height:100%;background:#9185bb;"></div></div>
      <div class="mono" style="font-size:42px;font-weight:800;text-align:right;">629.6</div>
      <div style="text-align:right;"><div class="small" style="font-size:15px;">真堆 Anon</div><div class="mono" style="font-size:28px;font-weight:800;color:#5b4a82;">329.4</div></div>
    </div>
    <div style="display:flex;justify-content:space-between;align-items:center;padding-top:16px;margin-top:2px;">
      <div class="mono" style="font-size:17px;color:#6f706d;">同一任务 shop_tdd · 3 轮中位数</div>
      <div style="font-size:19px;font-weight:700;"><span class="mono" style="color:#a84422;">RSS −34%</span><span style="color:#6f706d;"> · </span><span class="mono" style="color:#a84422;">真堆 −63%</span><span style="color:#6f706d;font-weight:500;font-size:16.5px;">（Anon 是真正私有堆内存）</span></div>
    </div>
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:22px;">
    <div class="card orange-l" style="padding:20px 22px;">
      <div class="statnum" style="font-size:46px;color:#ec6b38;">121.1<span style="font-size:19px;"> MiB</span></div>
      <div class="small" style="margin-top:8px;font-size:18px;">WorkRPi 桌面真堆 Anon<br>Rune 为 329.4 MiB</div>
    </div>
    <div class="card ink-l" style="padding:20px 22px;">
      <div class="statnum" style="font-size:46px;">228.1<span style="font-size:19px;"> MiB</span></div>
      <div class="small" style="margin-top:8px;font-size:18px;">WorkRPi 桌面空载 RSS<br>Rune 为 707.8 MiB</div>
    </div>
    <div class="card violet-l" style="padding:20px 22px;">
      <div class="statnum" style="font-size:46px;color:#5b4a82;">5.3×</div>
      <div class="small" style="margin-top:8px;font-size:18px;">cgroup 峰值差距<br>WorkRPi 174.0 vs Rune 930.0</div>
    </div>
  </div>

  <div class="card" style="margin-top:20px;padding:18px 24px;background:#101113;color:#fffdf8;border-color:#101113;display:flex;justify-content:space-between;align-items:center;gap:20px;">
    <div>
      <div style="font-size:22px;font-weight:800;color:#ec6b38;">rpi · 更小、更快、更方便的 Rust 编程 Agent</div>
      <div style="font-size:17px;color:#c9cbc5;margin-top:4px;">单二进制 · 插件 ABI · 六个入口共用一个核心</div>
    </div>
    <div class="mono" style="font-size:15px;color:#fffdf8;background:#ec6b38;padding:9px 12px;font-weight:700;white-space:nowrap;"><a href="https://github.com/bigfish1913/pi-rust" style="color:inherit;text-decoration:none;">{REPO}</a></div>
  </div>
</div>
""")

# ================= 2 PROJECT INTRO =================
add(f"""
<div class="kicker">01 / 项目介绍</div>
<h2 style="margin-top:14px;">rpi：<em>Rust 原生</em>的<br>桌面 coding agent</h2>
<div class="sub">WorkRPi 是 rpi 生态的桌面端（Rust + GPUI）；同一套内核，也跑在终端、浏览器、手机和 SDK 里。</div>

<div style="display:grid;grid-template-columns:1.04fr 0.96fr;gap:22px;margin-top:20px;flex:1;min-height:0;">
  <div style="display:flex;flex-direction:column;gap:14px;">
    <div class="card orange-l" style="padding:22px 24px;flex:1;display:flex;flex-direction:column;justify-content:center;">
      <div style="display:flex;justify-content:space-between;align-items:baseline;"><span style="font-size:31px;font-weight:800;">Rust</span><span class="mono" style="font-size:15px;color:#6f706d;">single binary</span></div>
      <div style="font-size:21px;color:#2b2c2a;margin-top:6px;line-height:1.45;">单二进制；无 Node / Bun / Chromium。</div>
      <div class="mono" style="font-size:15px;color:#a84422;margin-top:8px;">rpi 1.4.0 冷启动 11.9 ms · 就绪 RSS 27.0 MiB</div>
    </div>
    <div class="card orange-l" style="padding:22px 24px;flex:1;display:flex;flex-direction:column;justify-content:center;">
      <div style="display:flex;justify-content:space-between;align-items:baseline;"><span style="font-size:31px;font-weight:800;">Rich</span><span class="mono" style="font-size:15px;color:#6f706d;">54 packages</span></div>
      <div style="font-size:21px;color:#2b2c2a;margin-top:6px;line-height:1.45;">插件 ABI：cdylib + C ABI；54 个包、46 个扩展。</div>
      <div class="mono" style="font-size:15px;color:#a84422;margin-top:8px;">46 extensions / 4 skills / 2 desktop plugins / 2 agent packages</div>
    </div>
    <div class="card orange-l" style="padding:22px 24px;flex:1;display:flex;flex-direction:column;justify-content:center;">
      <div style="display:flex;justify-content:space-between;align-items:baseline;"><span style="font-size:31px;font-weight:800;">Reusable</span><span class="mono" style="font-size:15px;color:#6f706d;">library-first</span></div>
      <div style="font-size:21px;color:#2b2c2a;margin-top:6px;line-height:1.45;">先是一套库，再是 CLI；也能嵌进你自己的进程。</div>
      <div class="mono" style="font-size:15px;color:#a84422;margin-top:8px;">11 crates · 同一版本号 · 六入口共用会话 / 工具 / 插件</div>
    </div>
    <div class="card" style="padding:18px 22px;background:#101113;color:#fffdf8;border-color:#101113;flex:none;">
      <div style="font-size:20px;font-weight:800;color:#ec6b38;">WorkRPi 桌面端是 rpi 生态的一员</div>
      <div style="font-size:16px;color:#c9cbc5;margin-top:4px;line-height:1.5;">同一套 Rust 内核：终端、浏览器、桌面、手机、SDK 互通。<br>ACP 可切换 Claude / Codex / OpenCode / Pi。</div>
    </div>
  </div>

  <div class="card" style="padding:24px 24px;display:flex;flex-direction:column;">
    <div style="font-size:25px;font-weight:800;">六个入口，一个核心</div>
    <div class="small" style="font-size:17px;margin-top:5px;">同一个 rpi 核心，六种形态；换壳不换内核。</div>
    <div style="flex:1;display:flex;flex-direction:column;justify-content:space-between;gap:16px;min-height:0;padding:14px 0 16px;">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;">
      <div class="pill" style="justify-content:center;font-size:21px;padding:19px 10px;">终端 TUI</div>
      <div class="pill orange" style="justify-content:center;font-size:21px;padding:19px 10px;">WorkRPi 桌面</div>
      <div class="pill" style="justify-content:center;font-size:21px;padding:19px 10px;">rpi-web</div>
      <div class="pill" style="justify-content:center;font-size:21px;padding:19px 10px;">远程 server/client</div>
      <div class="pill" style="justify-content:center;font-size:21px;padding:19px 10px;">MCP 服务器</div>
      <div class="pill" style="justify-content:center;font-size:21px;padding:19px 10px;">SDK</div>
    </div>
    <div style="padding:16px 18px;background:#f7f5ef;border:1px dashed rgba(16,17,19,.18);font-size:17.5px;color:#2b2c2a;line-height:1.55;">
      <b>为什么能共用：</b>会话、工具（read / bash / edit / write / docs / durable）、插件、模型路由都在宿主里；外面每个壳只负责显示与交互。
    </div>
    <div>
      <div style="font-size:16px;font-weight:800;color:#101113;margin-bottom:8px;">同一个核心，三种壳的峰值 RSS</div>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;">
        <div style="border-top:2px solid #101113;padding-top:8px;">
          <div class="mono" style="font-size:24px;font-weight:800;white-space:nowrap;">40.5<span style="font-size:12px;font-weight:600;"> MiB</span></div>
          <div class="small" style="font-size:14.5px;margin-top:1px;">rpi TUI</div>
        </div>
        <div style="border-top:2px solid #557f9e;padding-top:8px;">
          <div class="mono" style="font-size:24px;font-weight:800;white-space:nowrap;">101.2<span style="font-size:12px;font-weight:600;"> MiB</span></div>
          <div class="small" style="font-size:14.5px;margin-top:1px;">rpi-web</div>
        </div>
        <div style="border-top:2px solid #ec6b38;padding-top:8px;">
          <div class="mono" style="font-size:24px;font-weight:800;color:#a84422;white-space:nowrap;">414.0<span style="font-size:12px;font-weight:600;"> MiB</span></div>
          <div class="small" style="font-size:14.5px;margin-top:1px;">WorkRPi 桌面</div>
        </div>
      </div>
    </div>
    </div>
    <div style="padding-top:16px;border-top:1px solid rgba(16,17,19,.12);">
      <div style="display:inline-block;background:#101113;color:#fffdf8;padding:10px 16px;font-size:19px;font-weight:800;">同一个 rpi 核心</div>
      <div class="small" style="font-size:17px;margin-top:8px;">执行永远在 rpi 宿主；跑任务时不背第二套运行时。</div>
    </div>
  </div>
</div>

<div class="card mint-l" style="margin-top:16px;padding:18px 24px;display:flex;justify-content:space-between;align-items:center;gap:22px;">
  <div>
    <div style="font-size:22px;font-weight:800;">在线试玩三个官方界面</div>
    <div class="small" style="font-size:16.5px;margin-top:3px;">TUI · rpi-web · WorkRPi（1:1 复刻，脚本播放）</div>
  </div>
  <div class="mono" style="font-size:18.5px;font-weight:700;color:#101113;background:#f0ece1;border:1px solid rgba(16,17,19,.16);padding:12px 18px;white-space:nowrap;">davidhinton-xcpc.github.io/rpi-ui-demo</div>
</div>
""", footer_left="rpi · WorkRPi 桌面 · Rust-native coding-agent runtime")

# ================= 3 WORKRPI DESKTOP PHOTO =================
add(f"""
<div class="kicker">02 / 产品实拍 · WorkRPi 桌面</div>
<h2 style="margin-top:14px;">WorkRPi 桌面</h2>
<div class="sub">GPUI 原生渲染：项目树、对话、Git 差异，一个窗口完成。</div>

<div style="margin-top:18px;">
  <div class="imgframe" style="height:602px;"><img src="{ASSETS}/rpi-work-desktop.png" alt="WorkRPi desktop"></div>
  <div class="cap"><span>WorkRPi 桌面（v0.1.79，深色主题）：侧边栏 · 对话 · Diff</span><span class="mono">1440×900</span></div>
</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:16px;">
  <div class="card orange-l" style="padding:18px 22px;">
    <div class="small" style="font-size:16px;">任务峰值 RSS</div>
    <div class="statnum" style="font-size:50px;color:#a84422;margin-top:4px;">414.0<span style="font-size:19px;"> MiB</span></div>
    <div class="small" style="font-size:15px;margin-top:2px;">3 轮中位数 · 同一 shop_tdd</div>
  </div>
  <div class="card orange-l" style="padding:18px 22px;">
    <div class="small" style="font-size:16px;">峰值真堆 Anon</div>
    <div class="statnum" style="font-size:50px;color:#ec6b38;margin-top:4px;">121.1<span style="font-size:19px;"> MiB</span></div>
    <div class="small" style="font-size:15px;margin-top:2px;">Rune 为 329.4 MiB</div>
  </div>
  <div class="card ink-l" style="padding:18px 22px;">
    <div class="small" style="font-size:16px;">空载 RSS</div>
    <div class="statnum" style="font-size:50px;margin-top:4px;">228.1<span style="font-size:19px;"> MiB</span></div>
    <div class="small" style="font-size:15px;margin-top:2px;">Rune 为 707.8 MiB</div>
  </div>
</div>

<div class="card" style="margin-top:14px;padding:16px 22px 16px;flex:1;min-height:0;display:flex;flex-direction:column;justify-content:space-between;gap:12px;">
  <div style="display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid rgba(16,17,19,.09);padding-bottom:8px;flex:none;">
    <span style="font-size:16px;font-weight:800;">一个窗口里跑完整个 Agent 循环</span>
    <span class="mono" style="font-size:13px;color:#6f706d;">看 → 改 → 审 → 跑</span>
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:20px;align-items:center;flex:1;">
    <div><div style="font-size:19px;font-weight:800;">项目树 + 多会话</div><div class="small" style="font-size:16px;margin-top:3px;">左侧栏管项目 / 会话，本机节点与远端节点同列。</div></div>
    <div><div style="font-size:19px;font-weight:800;">对话即工具调用</div><div class="small" style="font-size:16px;margin-top:3px;">读文件、跑命令、改代码在会话里直接呈现，可中断。</div></div>
    <div><div style="font-size:19px;font-weight:800;">Diff 与运行审批</div><div class="small" style="font-size:16px;margin-top:3px;">右侧变更面板逐文件列出增删，命令执行前可审批。</div></div>
  </div>
  <div style="display:flex;gap:8px;flex:none;padding-top:10px;border-top:1px solid rgba(16,17,19,.08);">
    <span class="mono" style="font-size:13px;color:#6f706d;background:#f0ece1;padding:4px 9px;">Rust + GPUI</span>
    <span class="mono" style="font-size:13px;color:#6f706d;background:#f0ece1;padding:4px 9px;">无 Electron / Chromium</span>
    <span class="mono" style="font-size:13px;color:#6f706d;background:#f0ece1;padding:4px 9px;">进会话按需 fork rpi</span>
    <span class="mono" style="font-size:13px;color:#6f706d;background:#f0ece1;padding:4px 9px;">插件 .so</span>
  </div>
</div>
<div class="small" style="font-size:16px;margin-top:12px;text-align:center;">手机端配对绑定 / 跨网漫游 · 桌面端可用 ACP 切换 Claude / Codex / OpenCode / Pi</div>
""", footer_left="WorkRPi 桌面 · GPUI · 同一任务 shop_tdd 实测")

# ================= 4 RPI-WEB PHOTO =================
add(f"""
<div class="kicker">03 / 产品实拍 · rpi-web</div>
<h2 style="margin-top:14px;">rpi-web：浏览器工作区</h2>
<div class="sub">桌面 / 手机自适应；真正读写与执行仍在 rpi 服务端。</div>

<div style="margin-top:16px;">
  <div class="imgframe" style="height:500px;"><img src="{ASSETS}/rpi-web.png" alt="rpi-web desktop"></div>
  <div class="cap"><span>rpi-web：项目会话、工具过程、Diff 视图</span><span class="mono">1440×900</span></div>
</div>

<div style="display:grid;grid-template-columns:236px 1fr;gap:22px;align-items:stretch;margin-top:12px;flex:1;min-height:0;">
  <div style="display:flex;flex-direction:column;min-height:0;">
    <div class="imgframe" style="flex:1;min-height:0;"><img src="{ASSETS}/mobile-crop.png" style="object-fit:contain;object-position:top center;" alt="rpi-web mobile"></div>
    <div class="cap"><span>手机端</span><span class="mono">780×1150</span></div>
  </div>
  <div class="card blue-l" style="padding:22px 24px;display:flex;flex-direction:column;">
    <div style="font-size:23px;font-weight:800;">浏览器里的完整工作区</div>
    <div style="font-size:20px;color:#2b2c2a;line-height:1.7;margin-top:10px;">
      按项目管理会话<br>
      回复、工具卡片、文件与 Diff<br>
      手机触屏适配：键盘、可视高度、移动布局
    </div>
    <div class="rule" style="margin:16px 0;"></div>
    <div style="font-size:19px;color:#2b2c2a;line-height:1.55;"><b>同一 rpi 服务端：</b>读写文件、执行命令、调用模型都在服务端；浏览器只负责显示和交互。</div>
    <div class="rule" style="margin:14px 0;"></div>
    <div class="small" style="font-size:17px;line-height:1.55;">没有独立 Node 前端进程：额外开销主要是宿主里的 HTTP/SSE 服务与一个浏览器页面，会话仍走 <span class="mono" style="font-size:16px;">rpi --mode rpc</span>。</div>
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-top:auto;padding-top:14px;border-top:1px solid rgba(16,17,19,.12);">
      <div><div class="small" style="font-size:15px;">同一任务峰值 RSS</div><div class="mono" style="font-size:26px;font-weight:800;color:#557f9e;">101.2</div><div class="small" style="font-size:14.5px;">MiB</div></div>
      <div><div class="small" style="font-size:15px;">峰值真堆 Anon</div><div class="mono" style="font-size:26px;font-weight:800;">20.2</div><div class="small" style="font-size:14.5px;">MiB</div></div>
      <div><div class="small" style="font-size:15px;">就绪时间</div><div class="mono" style="font-size:26px;font-weight:800;">251.6</div><div class="small" style="font-size:14.5px;">ms</div></div>
    </div>
    <div class="small" style="font-size:15px;margin-top:10px;">另有 WebrPi 手机壳，可保存与切换多个远端 rpi-web 站点。</div>
  </div>
</div>
""", footer_left="rpi-web · 浏览器工作区 · 手机自适应")

# ================= 5 TUI PHOTO =================
add(f"""
<div class="kicker">04 / 产品实拍 · 终端 TUI</div>
<h2 style="margin-top:14px;">rpi TUI</h2>
<div class="sub">单进程终端界面；安装后终端里直接敲 <span class="mono" style="color:#101113;font-weight:700;">rpi</span>。</div>

<div style="margin-top:16px;background:#161817;border:1px solid #101113;padding:10px;border-radius:3px;">
  <img src="{ASSETS}/rpi-interactive.png" style="display:block;width:100%;height:auto;" alt="rpi TUI welcome">
</div>
<div class="cap"><span>rpi TUI 欢迎页：交互式终端前端（v0.24.4）</span><span class="mono">1324×700</span></div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:16px;">
  <div class="card ink-l" style="padding:20px 22px;">
    <div class="small" style="font-size:16px;">任务峰值 RSS</div>
    <div class="statnum" style="font-size:50px;margin-top:4px;">40.5<span style="font-size:20px;"> MiB</span></div>
    <div class="small" style="font-size:15px;margin-top:3px;">全场最轻 · 3 轮中位</div>
  </div>
  <div class="card ink-l" style="padding:20px 22px;">
    <div class="small" style="font-size:16px;">峰值真堆 Anon</div>
    <div class="statnum" style="font-size:50px;margin-top:4px;">6.0<span style="font-size:20px;"> MiB</span></div>
    <div class="small" style="font-size:15px;margin-top:3px;">cgroup 7.9 MiB</div>
  </div>
  <div class="card ink-l" style="padding:20px 22px;">
    <div class="small" style="font-size:16px;">空载 RSS</div>
    <div class="statnum" style="font-size:50px;margin-top:4px;">30.0<span style="font-size:20px;"> MiB</span></div>
    <div class="small" style="font-size:15px;margin-top:3px;">单进程 · 原生终端渲染</div>
  </div>
</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:16px;flex:1;min-height:0;">
  <div class="card ink-l" style="padding:20px 22px;display:flex;flex-direction:column;justify-content:center;">
    <div class="mono" style="font-size:14px;color:#6f706d;letter-spacing:.06em;">INSTALL</div>
    <div class="mono" style="font-size:22px;font-weight:800;margin-top:8px;">rpi install rpi-tui</div>
    <div class="small" style="font-size:17.5px;margin-top:8px;line-height:1.5;">独立终端前端扩展，作为原生 RPC 前端运行。</div>
  </div>
  <div class="card ink-l" style="padding:20px 22px;display:flex;flex-direction:column;justify-content:center;">
    <div class="mono" style="font-size:14px;color:#6f706d;letter-spacing:.06em;">TOOLS · 6</div>
    <div class="mono" style="font-size:22px;font-weight:800;margin-top:8px;">read / bash / edit</div>
    <div class="mono" style="font-size:22px;font-weight:800;">write / docs / durable</div>
    <div class="small" style="font-size:17.5px;margin-top:8px;line-height:1.5;">工具与桌面、rpi-web 完全同一套。</div>
  </div>
  <div class="card ink-l" style="padding:20px 22px;display:flex;flex-direction:column;justify-content:center;">
    <div class="mono" style="font-size:14px;color:#6f706d;letter-spacing:.06em;">SPEC</div>
    <div style="font-size:22px;font-weight:800;margin-top:8px;">与桌面同核</div>
    <div class="small" style="font-size:17.5px;margin-top:8px;line-height:1.5;">与 WorkRPi 桌面、rpi-web 共用 rpi 运行时。<br>单进程 · 原生终端渲染 · 开场即用。</div>
  </div>
</div>
""", footer_left="rpi TUI · 单进程原生终端界面")

# ================= 6 TASK =================
add(f"""
<div class="kicker">05 / 测试任务 · shop_tdd</div>
<h2 style="margin-top:14px;">这局修的是什么？</h2>
<div class="sub">一个真实可跑的小 Python 包，不是空跑或合成问答。</div>

<div style="display:grid;grid-template-columns:0.96fr 1.04fr;gap:22px;margin-top:18px;flex:1;min-height:0;">
  <div class="card orange-l" style="padding:24px 26px;display:flex;flex-direction:column;">
    <span class="pill orange" style="align-self:flex-start;">任务夹具</span>
    <div class="mono" style="font-size:23px;line-height:1.5;margin-top:14px;color:#2b2c2a;">
      shop/store.py<br>
      shop/cart.py<br>
      tests/test_shop_spec.py
    </div>
    <div class="rule" style="margin:16px 0 14px;"></div>
    <div style="font-size:21px;font-weight:800;">4 处已知 bug</div>
    <div style="font-size:19px;color:#2b2c2a;line-height:1.85;margin-top:6px;">
      <div><span class="mono orange" style="font-size:17px;">01</span>　折扣百分比未校验（负数会涨价）</div>
      <div><span class="mono orange" style="font-size:17px;">02</span>　add() 不校验库存 / 数量</div>
      <div><span class="mono orange" style="font-size:17px;">03</span>　checkout() 失败不原子（会改库存）</div>
      <div><span class="mono orange" style="font-size:17px;">04</span>　成功时未落盘 / 未清空购物车</div>
    </div>
    <div style="margin-top:16px;padding:14px 16px;background:#f7f5ef;border:1px dashed rgba(16,17,19,.18);font-size:17.5px;color:#2b2c2a;line-height:1.55;">
      <b>4 个 bug ↔ 5 个测试：</b>一个测试可以同时覆盖几个约束（如库存不足 + 数量非正 + 未知 SKU），失败路径也要求“原子性”——store 与 cart 都不能被改。
    </div>
    <div style="margin-top:18px;padding:14px 16px;background:#f7f5ef;border:1px dashed rgba(16,17,19,.18);font-size:17.5px;color:#2b2c2a;line-height:1.55;">
      <b>为什么这个夹具够真实：</b>同时要读代码、跑测试、改 Python、写磁盘状态；失败路径还卡“原子性”，必须真的调工具、看输出、再改一轮。
    </div>
    <div style="margin-top:24px;display:grid;grid-template-columns:1fr 1fr;gap:12px;">
      <div style="padding:12px 14px;border:1px solid rgba(16,17,19,.14);background:#fffdf8;font-size:17px;line-height:1.45;"><div class="mono" style="font-size:14px;color:#3d7a52;font-weight:700;">可以改</div><span class="mono" style="font-size:16px;font-weight:700;">shop/store.py</span><br><span class="mono" style="font-size:16px;font-weight:700;">shop/cart.py</span></div>
      <div style="padding:12px 14px;border:1px solid rgba(217,79,54,.35);background:rgba(217,79,54,.05);font-size:17px;line-height:1.45;"><div class="mono" style="font-size:14px;color:#b23a26;font-weight:700;">不能改</div><span class="mono" style="font-size:16px;font-weight:700;">tests/test_shop_spec.py</span></div>
    </div>
    <div style="margin-top:auto;padding:14px 16px;background:#f4f1e9;border:1px solid rgba(16,17,19,.12);font-size:18px;color:#2b2c2a;line-height:1.55;">
      <b>给模型的任务：</b>修好 <span class="mono" style="font-size:17px;">store.py</span> 与 <span class="mono" style="font-size:17px;">cart.py</span> 的全部 bug，让 5 个 pytest 全绿；<b>不得修改测试文件</b>。
    </div>
  </div>

  <div class="card ink-l" style="padding:24px 26px;display:flex;flex-direction:column;">
    <span class="pill dark" style="align-self:flex-start;">外部验收 · 5 个 pytest</span>
    <div class="mono" style="font-size:18px;line-height:1.8;margin-top:14px;color:#2b2c2a;">
      test_discount_rejects_negative<br>
      test_discount_range<br>
      test_cart_rejects_overstock_and_nonpositive<br>
      test_checkout_atomic_failure<br>
      test_checkout_success_and_persistence
    </div>
    <div style="margin-top:18px;padding:14px 16px;background:#f4f1e9;border:1px solid rgba(16,17,19,.12);border-radius:2px;">
      <div class="mono" style="font-size:15px;color:#6f706d;">验收命令</div>
      <div class="mono" style="font-size:18px;color:#101113;margin-top:3px;">python -m pytest -q tests/test_shop_spec.py</div>
      <div class="small" style="font-size:16px;margin-top:4px;">任务结束后在干净环境里跑；通过 = 5 passed。</div>
    </div>
    <div style="margin-top:16px;padding:14px 16px;background:#f7f5ef;border:1px dashed rgba(16,17,19,.18);font-size:17.5px;color:#2b2c2a;line-height:1.55;">
      <b>5 个测试覆盖：</b>折扣非法值、折扣边界、购物车库存/数量/未知 SKU、checkout 原子失败、checkout 成功落盘。
    </div>
    <div style="margin-top:18px;padding:12px 16px;background:#101113;color:#e8e4da;font-family:'JetBrains Mono',monospace;font-size:14.5px;line-height:1.6;border-radius:2px;white-space:pre;">def test_discount_rejects_negative():
    with pytest.raises(ValueError):
        apply_discount(100.0, -5)
    assert store.total() == 100.0  # 不被改</div>
    <div style="margin-top:16px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;">
      <div class="flowstep"><span class="n">01</span>5 passed<br>pytest 退出码 0</div>
      <div class="flowstep"><span class="n">02</span>tests/ 无改动<br>diff 核对哈希</div>
      <div class="flowstep"><span class="n">03</span>干净环境重跑<br>不吃会话缓存</div>
    </div>
    <div style="margin-top:auto;padding-top:16px;border-top:1px solid rgba(16,17,19,.12);">
      <div style="font-size:21px;font-weight:800;">全绿才算过 · 不依赖模型自述</div>
      <div class="small" style="font-size:17px;margin-top:4px;">所有入口跑同一夹具、同一提示词；diff 也会核对测试文件未被改动。</div>
    </div>
  </div>
</div>

<div class="card" style="margin-top:16px;padding:18px 24px;display:flex;align-items:center;gap:18px;border-top:3px solid #ec6b38;">
  <div style="font-size:21px;font-weight:800;white-space:nowrap;">为什么能代表真实负载？</div>
  <div class="small" style="font-size:18px;line-height:1.5;">读代码 → 跑 pytest → 改文件 → 重跑 → 全部通过；一次任务的完整 Agent 工具循环，内存峰值就在这个过程中量。</div>
</div>
""")

# ================= 7 METHOD =================
add(f"""
<div class="kicker">06 / 测试方法 · 口径</div>
<h2 style="margin-top:14px;">怎么量，才算公平？</h2>
<div class="sub">固定变量 + 整棵进程树 + 3 轮中位数。</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:18px;">
  <div class="card" style="padding:20px 22px;border-top:4px solid #101113;">
    <div style="font-size:25px;font-weight:800;">峰值 RSS</div>
    <div class="small" style="font-size:18px;margin-top:7px;line-height:1.5;">整棵进程树（入口 + 子进程 + 工具）；含共享库与文件页，桌面 GUI 会被放大。</div>
  </div>
  <div class="card" style="padding:20px 22px;border-top:4px solid #ec6b38;">
    <div style="font-size:25px;font-weight:800;">峰值 Anon</div>
    <div class="small" style="font-size:18px;margin-top:7px;line-height:1.5;">匿名私有内存，最能反映真正的堆占用；不受字体 / 纹理 / 共享库影响。</div>
  </div>
  <div class="card" style="padding:20px 22px;border-top:4px solid #557f9e;">
    <div style="font-size:25px;font-weight:800;">cgroup 峰值</div>
    <div class="small" style="font-size:18px;margin-top:7px;line-height:1.5;">内核 memory.peak，最严格不可漏采；含匿名内存 + 文件缓存。</div>
  </div>
</div>

<div class="card" style="margin-top:18px;padding:22px 26px;flex:1;display:flex;flex-direction:column;">
  <div style="font-size:25px;font-weight:800;">固定变量</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px 30px;margin-top:18px;font-size:23px;color:#2b2c2a;line-height:1.65;">
    <div><span class="muted">模型</span>　teleai/Xing4.1-Preview</div>
    <div><span class="muted">思考</span>　thinking = low · 1M 上下文</div>
    <div><span class="muted">隔离</span>　独立 agent 目录 + 项目副本 + cgroup 叶子</div>
    <div><span class="muted">显示</span>　Xvfb 在被测 cgroup 外</div>
    <div><span class="muted">采样</span>　cgroup v2 memory.peak + 200ms /proc</div>
    <div><span class="muted">轮次</span>　每入口 3 轮，报告取中位数</div>
  </div>
  <div style="margin-top:18px;padding:14px 18px;background:#f7f5ef;border:1px dashed rgba(16,17,19,.18);font-size:18px;color:#2b2c2a;line-height:1.55;">
    <b>为什么固定这些？</b>模型每次工具路径不同（是否 fork bash 子进程、读文件顺序不同），单轮会波动；3 轮中位数 + min–max 范围，才能把“模型波动”与“入口开销”分开。每个入口独立目录与 cgroup，互不串扰。
  </div>

  <div style="margin-top:22px;flex:1;display:flex;flex-direction:column;justify-content:center;">
    <div class="small" style="font-size:16px;font-weight:700;">每轮怎么跑</div>
    <div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:12px;margin-top:10px;">
      <div class="flowstep"><span class="n">01</span>独立目录 / 项目副本</div>
      <div class="flowstep"><span class="n">02</span>发同一提示词跑任务</div>
      <div class="flowstep"><span class="n">03</span>外部 pytest 验收</div>
      <div class="flowstep"><span class="n">04</span>200ms 采整棵进程树</div>
    </div>
  </div>

  <div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:14px;margin-top:auto;padding-top:22px;border-top:1px solid rgba(16,17,19,.12);">
    <div><div class="mono orange" style="font-size:38px;font-weight:800;">27</div><div class="small" style="font-size:16px;margin-top:2px;">次主表真实运行<br>9 入口 × 3 轮</div></div>
    <div><div class="mono orange" style="font-size:38px;font-weight:800;">200 ms</div><div class="small" style="font-size:16px;margin-top:2px;">进程树采样间隔<br>+内核 memory.peak</div></div>
    <div><div class="mono orange" style="font-size:38px;font-weight:800;">0 插件</div><div class="small" style="font-size:16px;margin-top:2px;">主表默认无插件<br>插件对照单独一组</div></div>
    <div><div class="mono orange" style="font-size:38px;font-weight:800;">3 轮</div><div class="small" style="font-size:16px;margin-top:2px;">取中位数<br>并统计 min–max 范围</div></div>
  </div>
  <div style="margin-top:18px;padding-top:14px;border-top:1px solid rgba(16,17,19,.12);display:flex;justify-content:space-between;align-items:center;">
    <div style="font-size:22px;font-weight:800;"><span class="mono orange">9 / 9</span> 入口 · 全部 3/3 通过</div>
    <div class="small" style="font-size:18px;">所有数字都是真实任务峰值，不是空跑。</div>
  </div>
</div>
""")

# ================= 8 DESKTOP HEAD-TO-HEAD =================
def cmp_block(title, sub, a_val, b_val, unit, ratio, highlight=False, note=""):
    amax = a_val / max(a_val, b_val) * 100
    bmax = b_val / max(a_val, b_val) * 100
    return f"""
<div class="card" style="padding:22px 26px;flex:1;display:flex;flex-direction:column;justify-content:center;">
  <div style="display:flex;justify-content:space-between;align-items:baseline;">
    <div><span style="font-size:24px;font-weight:800;">{title}</span><span class="small" style="font-size:16px;margin-left:10px;">{sub}</span></div>
    <div style="font-size:20px;font-weight:800;color:{'#ec6b38' if highlight else '#6f706d'};">{ratio}</div>
  </div>
  <div style="display:grid;grid-template-columns:186px 1fr 116px;gap:12px;align-items:center;height:58px;">
    <span style="font-size:21px;font-weight:700;">WorkRPi 桌面</span>
    <div style="height:26px;background:#ece8dd;"><div style="width:{amax:.1f}%;height:100%;background:#ec6b38;"></div></div>
    <span class="mono" style="font-size:31px;font-weight:800;text-align:right;color:#a84422;">{a_val:.1f}</span>
  </div>
  <div style="display:grid;grid-template-columns:186px 1fr 116px;gap:12px;align-items:center;height:58px;">
    <span style="font-size:21px;font-weight:700;color:#5b4a82;">OpenCode Rune</span>
    <div style="height:26px;background:#ece8dd;"><div style="width:{bmax:.1f}%;height:100%;background:#9185bb;"></div></div>
    <span class="mono" style="font-size:31px;font-weight:800;text-align:right;">{b_val:.1f}</span>
  </div>
  {f'<div class="small" style="font-size:16px;margin-top:2px;">{note}</div>' if note else ''}
</div>"""

add(f"""
<div class="kicker">07 / 测试结果 · 桌面正面对比</div>
<h2 style="margin-top:14px;">WorkRPi 桌面 <em>vs</em><br>OpenCode Rune</h2>
<div class="sub">同一道 shop_tdd · 同为 Rust 重写桌面端 · 3 轮中位数 · 单位 MiB</div>

<div style="display:flex;flex-direction:column;gap:14px;margin-top:20px;flex:1;min-height:0;">
  {cmp_block("峰值 RSS", "整棵进程树 · 含文件页映射", 414.0, 629.6, "MiB", "1.5×", False, "含共享库与文件页；桌面 GUI 的 RSS 会被文件映射放大。")}
  {cmp_block("峰值 Anon", "真正的私有堆内存", 121.1, 329.4, "MiB", "2.7×", True, "Rune 的 Anon 中，约 340–520 MiB 的 Bun 服务是底座；WorkRPi 的会话全在 Rust 宿主里。")}
  {cmp_block("cgroup 峰值", "内核口径 · 含文件缓存", 174.0, 930.0, "MiB", "5.3×", True, "cgroup 把 GPU / Vulkan / 字体 / 共享库文件页也计入，所以 Rune 的 930 与 629.6 RSS 差距明显。")}
</div>

<div class="card orange-l" style="margin-top:16px;padding:18px 24px;background:rgba(236,107,56,.07);display:flex;justify-content:space-between;align-items:center;gap:18px;">
  <div style="font-size:21px;font-weight:800;color:#a84422;">真堆差 2.7×：121.1 vs 329.4 MiB</div>
  <div class="small" style="font-size:17px;text-align:right;">同为 Rust 重写桌面端；差距在 Agent 运行时<br>WorkRPi 用 Rust 宿主，Rune 仍内置 Bun 服务。</div>
</div>
""")

# ================= 9 IDLE + READY =================
add(f"""
<div class="kicker">08 / 测试结果 · 空载与就绪</div>
<h2 style="margin-top:14px;">启动之后，谁更轻？</h2>
<div class="sub">空载 = 启动完成、什么都不做 · 就绪 = 从启动到可用</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:20px;">
  <div class="card orange-l" style="padding:24px 26px;display:flex;flex-direction:column;">
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <span class="pill orange">WorkRPi 桌面</span><span class="mono" style="font-size:15px;color:#6f706d;">2 个进程</span>
    </div>
    <div style="margin-top:22px;">
      <div class="small" style="font-size:19px;">空载 RSS</div>
      <div class="statnum" style="font-size:92px;color:#a84422;margin-top:4px;">228.1<span style="font-size:30px;"> MiB</span></div>
    </div>
    <div class="rule" style="margin:16px 0;"></div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px 16px;">
      <div><div class="small" style="font-size:18px;">空载 Anon</div><div class="mono" style="font-size:36px;font-weight:800;">51.2</div></div>
      <div><div class="small" style="font-size:18px;">空载 cgroup</div><div class="mono" style="font-size:36px;font-weight:800;">59.6</div></div>
      <div><div class="small" style="font-size:18px;">就绪</div><div class="mono" style="font-size:36px;font-weight:800;">500 ms</div></div>
      <div><div class="small" style="font-size:18px;">测试版本</div><div class="mono" style="font-size:24px;font-weight:800;margin-top:8px;">0.1.79</div></div>
    </div>
    <div style="margin-top:20px;padding:14px 16px;background:#f7f5ef;border:1px dashed rgba(16,17,19,.18);font-size:18px;color:#2b2c2a;line-height:1.6;">
      <b>空载时在跑什么：</b>GUI 壳（GPUI 渲染主进程）+ local-service（本地服务）。没有 Node / Bun 常驻，会话打开才拉起 rpi 本地 host。
    </div>
  </div>

  <div class="card violet-l" style="padding:24px 26px;display:flex;flex-direction:column;">
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <span class="pill violet">OpenCode Rune</span><span class="mono" style="font-size:15px;color:#6f706d;">2 个进程</span>
    </div>
    <div style="margin-top:22px;">
      <div class="small" style="font-size:19px;">空载 RSS</div>
      <div class="statnum" style="font-size:92px;margin-top:4px;">707.8<span style="font-size:30px;"> MiB</span></div>
    </div>
    <div class="rule" style="margin:16px 0;"></div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px 16px;">
      <div><div class="small" style="font-size:18px;">空载 Anon</div><div class="mono" style="font-size:36px;font-weight:800;">424.9</div></div>
      <div><div class="small" style="font-size:18px;">空载 cgroup</div><div class="mono" style="font-size:36px;font-weight:800;">1038.7</div></div>
      <div><div class="small" style="font-size:18px;">就绪</div><div class="mono" style="font-size:36px;font-weight:800;">1201 ms</div></div>
      <div><div class="small" style="font-size:18px;">测试版本</div><div class="mono" style="font-size:24px;font-weight:800;margin-top:8px;">dev-611</div></div>
    </div>
    <div style="margin-top:20px;padding:14px 16px;background:#f7f5ef;border:1px dashed rgba(16,17,19,.18);font-size:18px;color:#2b2c2a;line-height:1.6;">
      <b>空载时在跑什么：</b>Rune GUI 壳 + 内置 Bun <span class="mono" style="font-size:16px;">opencode-cli serve --service</span> 常驻，基线从启动就抬高。
    </div>
  </div>
</div>

<div class="card" style="margin-top:18px;padding:24px 28px;flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;">
  <div style="display:grid;grid-template-columns:1fr 1fr 270px;gap:32px;align-items:center;">
    <div>
      <div style="font-size:22px;font-weight:800;">空载 RSS</div>
      <div style="margin-top:16px;">
        <div style="font-size:16px;color:#6f706d;">WorkRPi 桌面</div>
        <div style="height:32px;background:#ece8dd;margin-top:5px;"><div style="width:32.2%;height:100%;background:#ec6b38;"></div></div>
        <div class="mono" style="font-size:21px;font-weight:800;color:#a84422;margin-top:3px;">228.1 MiB</div>
      </div>
      <div style="margin-top:18px;">
        <div style="font-size:16px;color:#6f706d;">OpenCode Rune</div>
        <div style="height:32px;background:#ece8dd;margin-top:5px;"><div style="width:100%;height:100%;background:#9185bb;"></div></div>
        <div class="mono" style="font-size:21px;font-weight:800;color:#5b4a82;margin-top:3px;">707.8 MiB</div>
      </div>
    </div>
    <div>
      <div style="font-size:22px;font-weight:800;">启动到就绪</div>
      <div style="margin-top:16px;">
        <div style="font-size:16px;color:#6f706d;">WorkRPi 桌面</div>
        <div style="height:32px;background:#ece8dd;margin-top:5px;"><div style="width:41.6%;height:100%;background:#c9cfd8;"></div></div>
        <div class="mono" style="font-size:21px;font-weight:800;color:#3d5266;margin-top:3px;">500 ms</div>
      </div>
      <div style="margin-top:18px;">
        <div style="font-size:16px;color:#6f706d;">OpenCode Rune</div>
        <div style="height:32px;background:#ece8dd;margin-top:5px;"><div style="width:100%;height:100%;background:#8f9aab;"></div></div>
        <div class="mono" style="font-size:21px;font-weight:800;color:#3d5266;margin-top:3px;">1201 ms</div>
      </div>
    </div>
    <div style="border-left:1px solid rgba(16,17,19,.12);padding-left:30px;">
      <div class="mono" style="font-size:62px;font-weight:800;color:#a84422;line-height:1;">3.1×</div>
      <div class="small" style="font-size:17px;margin-top:4px;">空载 RSS 差距</div>
      <div class="mono" style="font-size:44px;font-weight:800;margin-top:20px;line-height:1;">2.4×</div>
      <div class="small" style="font-size:17px;margin-top:4px;">就绪时间差距</div>
    </div>
  </div>
  <div class="small" style="font-size:16px;margin-top:22px;padding-top:14px;border-top:1px solid rgba(16,17,19,.12);line-height:1.5;">Rune 空载含内置的 <span class="mono" style="font-size:15px;">opencode-cli serve --service</span>（Bun）；WorkRPi 桌面空载 = GUI + local-service，会话打开才拉起 rpi 本地 host。</div>
</div>
""")

# ================= 10 MAIN BOARD =================
rows = [
    ("rpi TUI", "单进程原生 TUI", 40.5, 6.0, 7.9, INK, ""),
    ("rpi CLI -p", "一次性进程", 56.5, 14.7, 26.7, INK, ""),
    ("rpi RPC", "JSONL 协议", 73.0, 24.9, 27.1, INK, ""),
    ("WorkRPi 无头", "rpi-work serve", 99.5, 30.2, 33.0, "#9a9d98", ""),
    ("rpi web", "HTTP API", 101.2, 20.2, 39.2, INK, ""),
    ("pi 1.11", "Node 22 · RPC", 137.0, 69.6, 94.6, GOLD, ""),
    ("WorkRPi 桌面", "GPUI 原生桌面", 414.0, 121.1, 174.0, ORANGE, "主角"),
    ("opencode CLI", "Bun 单文件", 605.8, 509.2, 556.7, "#a79bcd", ""),
    ("OpenCode Rune", "Rust/Rune 桌面", 629.6, 329.4, 930.0, VIOLET, "竞品"),
]
barrows = []
for name, sub, rss, anon, cg, color, badge in rows:
    pct = rss / 650.0 * 100
    bcls = "orange" if badge == "主角" else ("violet" if badge == "竞品" else "")
    b = f'<span class="pill {bcls}" style="font-size:13px;padding:2px 9px;margin-left:8px;vertical-align:3px;">{badge}</span>' if badge else ''
    name_color = "#a84422" if badge == "主角" else ("#5b4a82" if badge == "竞品" else INK)
    barrows.append(f"""
    <div style="display:grid;grid-template-columns:252px 1fr 86px 76px 88px;gap:14px;align-items:center;flex:1;border-bottom:1px solid rgba(16,17,19,.09);">
      <div><div style="font-size:22px;font-weight:800;line-height:1.2;color:{name_color};">{name}{b}</div><div class="small" style="font-size:14px;margin-top:2px;">{sub}</div></div>
      <div style="height:34px;background:#ece8dd;"><div style="width:{pct:.2f}%;height:100%;background:{color};"></div></div>
      <div class="mono" style="text-align:right;font-size:26px;font-weight:800;color:{name_color};">{rss:.1f}</div>
      <div class="mono" style="text-align:right;font-size:18px;color:#6f706d;">{anon:.1f}</div>
      <div class="mono" style="text-align:right;font-size:18px;color:#6f706d;">{cg:.1f}</div>
    </div>""")

add(f"""
<div class="kicker">09 / 测试结果 · 9 入口主榜</div>
<h2 style="margin-top:14px;">9 个入口，<em>主角是它</em></h2>
<div class="sub">同一任务 shop_tdd · 峰值 RSS（MiB）· 3 轮中位数</div>

<div class="card" style="margin-top:16px;padding:10px 24px 4px;flex:1;display:flex;flex-direction:column;">
  <div style="display:grid;grid-template-columns:252px 1fr 86px 76px 88px;gap:14px;align-items:center;height:32px;flex:none;font-family:'JetBrains Mono',monospace;font-size:12px;color:#6f706d;border-bottom:1px solid rgba(16,17,19,.14);">
    <div>ENTRY</div><div></div><div style="text-align:right;">PEAK RSS</div><div style="text-align:right;">ANON</div><div style="text-align:right;">CGROUP</div>
  </div>
  {''.join(barrows)}
</div>
<div style="display:flex;gap:8px;margin-top:12px;">
  <span class="pill orange" style="font-size:16px;padding:8px 12px;flex:1;justify-content:center;">WorkRPi 桌面 414.0 MiB</span>
  <span class="pill violet" style="font-size:16px;padding:8px 12px;flex:1;justify-content:center;">OpenCode Rune 629.6 MiB</span>
  <span class="pill" style="font-size:16px;padding:8px 12px;flex:1;justify-content:center;">真堆 Anon 121.1 vs 329.4</span>
  <span class="pill" style="font-size:16px;padding:8px 12px;flex:1;justify-content:center;">无头 99.5 仅作对照</span>
</div>
""")

# ================= 11 TABLE =================
desk_rows = [
    ("WorkRPi 桌面", "GPUI 原生桌面", "26.3 s", "500.0 ms", "414.0", "121.1", "174.0", "228.1", ORANGE, True),
    ("OpenCode Rune", "Rust/Rune 桌面", "24.5 s", "1201.3 ms", "629.6", "329.4", "930.0", "707.8", VIOLET, False),
]
def deskrow(name, sub, wall, ready, rss, anon, cg, idle, color, lead):
    bg = "background:rgba(236,107,56,.08);" if lead else "background:rgba(122,106,162,.06);"
    return f"""<div style="display:grid;grid-template-columns:236px 96px 116px 104px 104px 104px 104px;gap:10px;align-items:center;height:100px;border-bottom:1px solid rgba(16,17,19,.09);{bg}padding:0 14px;">
      <div><div style="font-size:21px;font-weight:800;color:{'#a84422' if lead else '#5b4a82'};">{name}</div><div class="small" style="font-size:14px;">{sub}</div></div>
      <div class="mono" style="font-size:19px;">{wall}</div>
      <div class="mono" style="font-size:19px;">{ready}</div>
      <div class="mono" style="font-size:26px;font-weight:800;color:{'#a84422' if lead else '#5b4a82'};">{rss}</div>
      <div class="mono" style="font-size:22px;font-weight:700;">{anon}</div>
      <div class="mono" style="font-size:22px;">{cg}</div>
      <div class="mono" style="font-size:22px;">{idle}</div>
    </div>"""

others = [
    ("rpi TUI", 40.5, 6.0, 7.9, 30.0),
    ("rpi CLI -p", 56.5, 14.7, 26.7, None),
    ("rpi RPC", 73.0, 24.9, 27.1, 25.7),
    ("WorkRPi 无头", 99.5, 30.2, 33.0, 16.4),
    ("rpi web", 101.2, 20.2, 39.2, 33.8),
    ("pi 1.11", 137.0, 69.6, 94.6, 108.8),
    ("opencode CLI", 605.8, 509.2, 556.7, 228.6),
]
def orow(name, rss, anon, cg, idle):
    return f"""<div style="display:grid;grid-template-columns:1fr 116px 116px 116px 116px;align-items:center;flex:1;border-bottom:1px solid rgba(16,17,19,.07);padding:0 14px;font-size:18px;">
      <div style="font-weight:700;">{name}</div>
      <div class="mono" style="text-align:right;font-size:20px;font-weight:800;">{rss:.1f}</div>
      <div class="mono" style="text-align:right;color:#6f706d;">{anon:.1f}</div>
      <div class="mono" style="text-align:right;color:#6f706d;">{cg:.1f}</div>
      <div class="mono" style="text-align:right;color:#6f706d;">{('—' if idle is None else f'{idle:.1f}')}</div>
    </div>"""

add(f"""
<div class="kicker">10 / 测试结果 · 完整数据</div>
<h2 style="margin-top:14px;">数据表：桌面版重点</h2>
<div class="sub">单位 MiB · 3 轮中位数 · 峰值 RSS / Anon / cgroup / 空载 RSS</div>

<div class="card" style="margin-top:16px;padding:12px 8px 4px;flex:none;">
  <div style="display:grid;grid-template-columns:236px 96px 116px 104px 104px 104px 104px;gap:10px;align-items:center;height:38px;padding:0 14px;font-size:14px;color:#6f706d;font-weight:700;border-bottom:1px solid rgba(16,17,19,.14);">
    <div>入口</div><div>用时</div><div>就绪</div><div>峰值 RSS</div><div>峰值 Anon</div><div>cgroup</div><div>空载 RSS</div>
  </div>
  {''.join(deskrow(*r) for r in desk_rows)}
</div>

<div class="card" style="margin-top:16px;padding:12px 8px 4px;flex:1;display:flex;flex-direction:column;">
  <div style="display:flex;justify-content:space-between;align-items:center;padding:0 14px;height:34px;flex:none;">
    <span style="font-size:18px;font-weight:800;">其余入口（简表）</span>
    <span class="small" style="font-size:14px;">峰值 RSS / Anon / cgroup / 空载 RSS</span>
  </div>
  <div style="flex:1;min-height:0;display:flex;flex-direction:column;">
  {''.join(orow(*r) for r in others)}
  </div>
  <div class="small" style="font-size:14px;padding:10px 14px 4px;line-height:1.45;">* opencode CLI 空载取 opencode serve 的 228.6 MiB；opencode 两行为隔离复核中位（原主表高值已下调）。rpi CLI 为一次性进程，无空载态。桌面版两行的“用时 / 就绪”也分别为各自 3 轮中位。</div>
</div>
""")

# ================= 12 CONCURRENCY =================
def conc_block(name, sub, color, vals, cgs):
    maxv = 760.0
    lines = []
    for label, v, cg in zip(["1 会话", "2 会话", "4 会话"], vals, cgs):
        pct = v / maxv * 100
        last = label == "4 会话"
        lines.append(f"""
        <div style="display:grid;grid-template-columns:110px 1fr 90px;gap:14px;align-items:center;height:82px;">
          <span style="font-size:19px;font-weight:700;color:{'#101113' if not last else '#2b2c2a'};">{label}</span>
          <div style="height:28px;background:#ece8dd;"><div style="width:{pct:.1f}%;height:100%;background:{color};opacity:{1 if last else .55};"></div></div>
          <span class="mono" style="font-size:25px;font-weight:800;text-align:right;">{v:.1f}</span>
        </div>""")
    return f"""
  <div class="card" style="padding:18px 24px;flex:1;display:flex;flex-direction:column;">
    <div style="display:flex;justify-content:space-between;align-items:baseline;">
      <div><span style="font-size:26px;font-weight:800;color:{'#a84422' if color==ORANGE else '#5b4a82'};">{name}</span><span class="small" style="font-size:16px;margin-left:10px;">{sub}</span></div>
      <span class="small" style="font-size:15px;">峰值 RSS · MiB</span>
    </div>
    <div style="margin-top:8px;flex:1;display:flex;flex-direction:column;justify-content:space-around;">
      {''.join(lines)}
    </div>
    <div class="small" style="font-size:15px;margin-top:4px;">cgroup 峰值：{cgs[0]:.1f} → {cgs[1]:.1f} → {cgs[2]:.1f} MiB</div>
    <div style="margin-top:10px;padding-top:10px;border-top:1px solid rgba(16,17,19,.12);display:flex;gap:22px;font-size:16px;color:#2b2c2a;">
      <span>1→4 增量 <b class="mono">+{(vals[2]/vals[0]-1)*100:.0f}%</b></span>
      <span>每会话边际 <b class="mono">≈{(vals[2]-vals[0])/3:.0f} MiB</b></span>
      <span>4 会话峰值 <b class="mono">{vals[2]:.1f} MiB</b></span>
    </div>
  </div>"""

add(f"""
<div class="kicker">11 / 测试结果 · 并发</div>
<h2 style="margin-top:14px;">1 / 2 / 4 会话：<br>桌面端谁更稳？</h2>
<div class="sub">同一任务同时开多会话 · 每格为峰值 RSS（MiB）</div>

<div style="display:flex;flex-direction:column;gap:14px;margin-top:18px;flex:1;min-height:0;">
  {conc_block("WorkRPi 桌面", "GUI + 本地 host 驱动 N 会话", ORANGE, [362.5, 374.9, 421.6], [109.4, 106.6, 137.0])}
  {conc_block("OpenCode Rune", "Rune + 内置 v2 service", VIOLET, [641.5, 665.1, 715.9], [758.7, 724.9, 973.0])}
</div>

<div class="card orange-l" style="margin-top:14px;padding:14px 20px;display:flex;justify-content:space-between;align-items:center;gap:16px;">
  <div style="font-size:21px;font-weight:800;color:#a84422;white-space:nowrap;">4 并发：WorkRPi 桌面 421.6 MiB <span style="color:#6f706d;font-weight:600;">vs</span> Rune 715.9 MiB</div>
  <div class="small" style="font-size:16px;text-align:right;white-space:nowrap;">1→4：WorkRPi +16%、Rune +12%，都不爆炸<br>WorkRPi 起跑点更低</div>
</div>
<div class="small" style="font-size:15.5px;margin-top:8px;line-height:1.45;">注：桌面并发为同一 GUI + 内置 host 驱动 N 个会话；WorkRPi “1 会话”列与主表 414.0 MiB 的输入路径略有口径差异（362.5 为同口径并发基线）。</div>
""")

# ================= 13 VARIABLES =================
add(f"""
<div class="kicker">12 / 测试结果 · 内存变量</div>
<h2 style="margin-top:14px;">再加压：host、插件、<br>长上下文</h2>

<div style="display:flex;flex-direction:column;gap:14px;margin-top:16px;flex:1;min-height:0;">
  <div class="card orange-l" style="padding:22px 26px;display:grid;grid-template-columns:272px 1fr;gap:24px;align-items:center;flex:1;">
    <div>
      <span class="pill orange">共享 host 模式</span>
      <div style="font-size:23px;font-weight:800;margin-top:10px;line-height:1.3;">1 个常驻 host<br>N 个轻客户端</div>
      <div class="small" style="font-size:15.5px;margin-top:6px;line-height:1.5;">WorkRPi 会话层同款 host 机制<br>host 空载 29.2 MiB · 客户端约 11 MiB</div>
    </div>
    <div>
      <div style="display:flex;align-items:baseline;gap:12px;">
        <span class="mono" style="font-size:32px;font-weight:800;color:#6f706d;">188.0</span>
        <span style="font-size:23px;color:#6f706d;">→</span>
        <span class="mono" style="font-size:48px;font-weight:800;color:#a84422;">126.0 MiB</span>
        <span class="pill orange" style="font-size:17px;margin-left:6px;">4 会话 −33.0%</span>
      </div>
      <div style="font-size:18px;color:#2b2c2a;margin-top:8px;">2 会话 112.6→97.5（−13.4%）· 1 会话 72.7→82.3（+13.1%）</div>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:14px;">
        <div><div class="small" style="font-size:14px;">2 会话</div><div class="mono" style="font-size:20px;font-weight:800;">112.6 → 97.5</div><div style="height:10px;background:#ece8dd;margin-top:4px;display:flex;"><div style="width:44%;background:#101113;"></div><div style="width:38%;background:#ec6b38;"></div></div></div>
        <div><div class="small" style="font-size:14px;">4 会话</div><div class="mono" style="font-size:20px;font-weight:800;">188.0 → 126.0</div><div style="height:10px;background:#ece8dd;margin-top:4px;display:flex;"><div style="width:73%;background:#101113;"></div><div style="width:49%;background:#ec6b38;"></div></div></div>
        <div><div class="small" style="font-size:14px;">顺序复用就绪</div><div class="mono" style="font-size:20px;font-weight:800;">81 → 21–41 ms</div><div class="small" style="font-size:13.5px;">同一 host 连续 4 会话</div></div>
      </div>
    </div>
  </div>

  <div class="card ink-l" style="padding:22px 26px;display:grid;grid-template-columns:272px 1fr;gap:24px;align-items:center;flex:1;">
    <div>
      <span class="pill dark">加载 9 个插件</span>
      <div style="font-size:23px;font-weight:800;margin-top:10px;line-height:1.3;">峰值 RSS 增量<br>+3.4 ~ +48.7 MiB</div>
      <div class="small" style="font-size:15.5px;margin-top:6px;line-height:1.5;">量级不变，不是内存洪水</div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px 30px;font-size:19px;color:#2b2c2a;">
      <div><div style="display:flex;justify-content:space-between;"><b class="orange">WorkRPi 桌面</b><b class="mono" style="color:#a84422;">+3.4</b></div><div style="height:10px;background:#ece8dd;margin-top:3px;"><div style="width:7%;height:100%;background:#ec6b38;"></div></div></div>
      <div><div style="display:flex;justify-content:space-between;"><span>rpi TUI</span><b class="mono">+48.7</b></div><div style="height:10px;background:#ece8dd;margin-top:3px;"><div style="width:100%;height:100%;background:#101113;"></div></div></div>
      <div><div style="display:flex;justify-content:space-between;"><span>WorkRPi 无头</span><b class="mono">+8.2</b></div><div style="height:10px;background:#ece8dd;margin-top:3px;"><div style="width:17%;height:100%;background:#101113;"></div></div></div>
      <div><div style="display:flex;justify-content:space-between;"><span>rpi CLI</span><b class="mono">+19.6</b></div><div style="height:10px;background:#ece8dd;margin-top:3px;"><div style="width:40%;height:100%;background:#101113;"></div></div></div>
      <div><div style="display:flex;justify-content:space-between;"><span>rpi RPC</span><b class="mono">+5.2</b></div><div style="height:10px;background:#ece8dd;margin-top:3px;"><div style="width:11%;height:100%;background:#101113;"></div></div></div>
      <div><div style="display:flex;justify-content:space-between;"><span>rpi web</span><b class="mono">+29.5</b></div><div style="height:10px;background:#ece8dd;margin-top:3px;"><div style="width:60%;height:100%;background:#101113;"></div></div></div>
    </div>
  </div>

  <div class="card blue-l" style="padding:22px 26px;display:grid;grid-template-columns:272px 1fr;gap:24px;align-items:center;flex:1;">
    <div>
      <span class="pill">长上下文</span>
      <div style="font-size:23px;font-weight:800;margin-top:10px;line-height:1.3;">6 轮读 8 个<br>~400 KB bundle</div>
      <div class="small" style="font-size:15.5px;margin-top:6px;">rpi RPC · 上下文逐轮累积</div>
    </div>
    <div>
      <div style="display:flex;align-items:baseline;gap:14px;white-space:nowrap;">
        <span class="mono" style="font-size:44px;font-weight:800;color:#557f9e;">67.5 MiB</span>
        <span style="font-size:18px;color:#6f706d;">峰值 RSS</span>
      </div>
      <div style="font-size:18px;color:#2b2c2a;margin-top:7px;">Anon 35.8 · cgroup 40.6 · 8/8 标记全召回 · 用时 384.4 s · 未爆内存</div>
      <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:18px;margin-top:14px;">
        <div><div class="small" style="font-size:14px;">峰值 RSS</div><div class="mono" style="font-size:22px;font-weight:800;color:#557f9e;">67.5</div><div style="height:10px;background:#ece8dd;margin-top:4px;"><div style="width:100%;height:100%;background:#557f9e;"></div></div></div>
        <div><div class="small" style="font-size:14px;">峰值 Anon</div><div class="mono" style="font-size:22px;font-weight:800;">35.8</div><div style="height:10px;background:#ece8dd;margin-top:4px;"><div style="width:53%;height:100%;background:#101113;"></div></div></div>
        <div><div class="small" style="font-size:14px;">cgroup 峰值</div><div class="mono" style="font-size:22px;font-weight:800;">40.6</div><div style="height:10px;background:#ece8dd;margin-top:4px;"><div style="width:60%;height:100%;background:#101113;"></div></div></div>
      </div>
    </div>
  </div>
</div>
""")

# ================= 14 WORKRPI TECH A =================
tech_items = [
    ("01", "Rust + GPUI 原生界面", "单二进制；直接 GPU 绘制；不背 Electron / Chromium / DOM / JS 引擎。"),
    ("02", "桌面进程模型", "WorkRPi GUI + local-service + host-supervisor + rpi 本地 host；会话在 rpi 宿主执行，GUI 只负责显示与交互。"),
    ("03", "Host 复用多会话", "同一个常驻 host 服务 N 个会话；4 会话 188→126 MiB（−33%）；顺序复用就绪 81→21–41 ms。"),
    ("04", "插件是 .so 动态库", "cdylib + C ABI；9 个插件让 WorkRPi 桌面 RSS 仅 +3.4 MiB；不引入新的运行时。"),
    ("05", "会话按需 fork", "打开会话才拉起 rpi --mode rpc 子进程；轻客户端约 11 MiB，空闲时不占会话内存。"),
]
tech_tags = ["1 binary · 0 JS engine", "GUI / host 分离", "1 host : N sessions", "cdylib + C ABI", "lazy fork"]
items_html = ''.join(f"""
<div class="card" style="padding:18px 22px;display:grid;grid-template-columns:58px 1fr;gap:14px;align-items:center;flex:1;">
  <div class="mono" style="font-size:34px;font-weight:800;color:#ec6b38;">{i}</div>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px;"><div style="font-size:25px;font-weight:800;">{t}</div><div class="mono" style="font-size:14px;color:#9a9b96;white-space:nowrap;">{tag}</div></div>
    <div style="font-size:20px;color:#6f706d;line-height:1.45;margin-top:3px;">{d}</div>
  </div>
</div>""" for (i,t,d),tag in zip(tech_items, tech_tags))

add(f"""
<div class="kicker">13 / 技术实现 · WorkRPi 桌面</div>
<h2 style="margin-top:14px;">为什么 WorkRPi 桌面<br>能真的更省？</h2>
<div class="sub">不是少干活：把 GUI 和 Agent 运行时都做成 Rust 原生。</div>

<div style="display:flex;flex-direction:column;gap:10px;margin-top:16px;flex:1;min-height:0;">
{items_html}
</div>

<div class="card" style="margin-top:12px;padding:14px 20px;background:#101113;color:#fffdf8;border-color:#101113;display:flex;justify-content:space-between;align-items:center;">
  <span style="font-size:20px;font-weight:800;color:#ec6b38;">WorkRPi 桌面：峰值 RSS 414.0 · 真堆 Anon 121.1 · 空载 228.1 MiB</span>
  <span class="mono" style="font-size:14px;color:#c9cbc5;">v0.1.79 · rpi 1.5.0</span>
</div>
""", footer_left="rpi · WorkRPi 桌面 · 2026-12 入口内存横评")

# ================= 15 WORKRPI TECH B =================
add(f"""
<div class="kicker">14 / 技术实现 · 内存拆账</div>
<h2 style="margin-top:12px;">414 MiB 的 RSS，<br>真堆只有 121 MiB</h2>
<div class="sub">桌面 GUI 的 RSS 大头是文件页映射，不是堆内存。</div>

<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:16px;">
  <div class="card orange-l" style="padding:20px 24px;">
    <div class="small" style="font-size:18px;">峰值 RSS</div>
    <div class="statnum" style="font-size:60px;margin-top:6px;">414.0<span style="font-size:23px;"> MiB</span></div>
    <div class="small" style="font-size:16.5px;margin-top:6px;line-height:1.4;">含共享库、Vulkan / X11、字体等文件页映射。</div>
  </div>
  <div class="card orange-l" style="padding:20px 24px;background:rgba(236,107,56,.07);">
    <div class="small" style="font-size:18px;color:#a84422;">峰值 Anon · 真正的堆</div>
    <div class="statnum" style="font-size:60px;color:#ec6b38;margin-top:6px;">121.1<span style="font-size:23px;"> MiB</span></div>
    <div class="small" style="font-size:16.5px;margin-top:6px;line-height:1.4;">Rune 为 329.4 MiB；WorkRPi 只有它的 37%。</div>
  </div>
  <div class="card ink-l" style="padding:20px 24px;">
    <div class="small" style="font-size:18px;">空载 Anon</div>
    <div class="statnum" style="font-size:60px;margin-top:6px;">51.2<span style="font-size:23px;"> MiB</span></div>
    <div class="small" style="font-size:16.5px;margin-top:6px;line-height:1.4;">空载 RSS 228.1 MiB；启动后真正占用的堆很小。</div>
  </div>
</div>

<div class="card" style="margin-top:16px;padding:22px 26px;">
  <div style="display:flex;justify-content:space-between;align-items:baseline;">
    <div style="font-size:23px;font-weight:800;">峰值 RSS 拆开看：堆 vs 文件页映射 <span class="small" style="font-size:16px;font-weight:500;">（MiB，近似）</span></div>
    <div class="small" style="font-size:15px;"><span style="display:inline-block;width:12px;height:12px;background:#a84422;margin:0 5px 0 12px;"></span>Anon 真堆　<span style="display:inline-block;width:12px;height:12px;background:#d8d3c7;margin:0 5px 0 14px;"></span>文件页 / 共享映射</div>
  </div>
  <div style="display:grid;grid-template-columns:1fr 56px;gap:12px;align-items:center;margin-top:16px;">
    <div>
      <div style="display:flex;justify-content:space-between;align-items:baseline;"><span style="font-size:20px;font-weight:800;color:#a84422;">WorkRPi 桌面</span><span class="mono" style="font-size:17px;"><b style="font-size:21px;color:#a84422;">121.1</b> + 292.9 = 414.0</span></div>
      <div style="height:42px;display:flex;margin-top:5px;background:#ece8dd;"><div style="width:29.3%;background:#ec6b38;"></div><div style="width:70.7%;background:#d8d3c7;"></div></div>
    </div>
    <div class="mono" style="font-size:15px;color:#6f706d;text-align:right;">29%<br>堆</div>
  </div>
  <div style="display:grid;grid-template-columns:1fr 56px;gap:12px;align-items:center;margin-top:14px;">
    <div>
      <div style="display:flex;justify-content:space-between;align-items:baseline;"><span style="font-size:20px;font-weight:800;color:#5b4a82;">OpenCode Rune</span><span class="mono" style="font-size:17px;"><b style="font-size:21px;color:#5b4a82;">329.4</b> + 300.2 = 629.6</span></div>
      <div style="height:42px;display:flex;margin-top:5px;background:#ece8dd;"><div style="width:52.3%;background:#9185bb;"></div><div style="width:47.7%;background:#d8d3c7;"></div></div>
    </div>
    <div class="mono" style="font-size:15px;color:#6f706d;text-align:right;">52%<br>堆</div>
  </div>
  <div class="small" style="font-size:15px;margin-top:12px;">文件页来自共享库、字体、Vulkan / X11 映射；可被内核回收，不等于真实占用。Anon 是清理不掉的那部分。</div>
</div>

<div class="card" style="margin-top:16px;padding:20px 26px;flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;">
  <div style="font-size:26px;font-weight:800;">Host 把运行时摊薄 <span class="small" style="font-size:16.5px;font-weight:500;">官方基准 + 本次横评</span></div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:26px;margin-top:20px;">
    <div>
      <div class="small" style="font-size:17px;">1000 个 Agent 并发（macOS arm64）</div>
      <div class="mono" style="font-size:42px;font-weight:800;margin-top:6px;color:#a84422;white-space:nowrap;">3,985 → 410</div>
      <div class="small" style="font-size:16.5px;margin-top:6px;line-height:1.5;">MiB · 独立进程 → 4 Host 共享<br>节省 89.7%</div>
    </div>
    <div>
      <div class="small" style="font-size:17px;">1000 个空闲 Agent 共享 Host</div>
      <div class="mono" style="font-size:42px;font-weight:800;margin-top:6px;white-space:nowrap;">58.3–60.8</div>
      <div class="small" style="font-size:16.5px;margin-top:6px;line-height:1.5;">MiB · 同一类 Host 模式<br>无扩展、无请求的闲置状态</div>
    </div>
    <div>
      <div class="small" style="font-size:17px;">本次横评：4 会话 host 对比</div>
      <div class="mono" style="font-size:42px;font-weight:800;margin-top:6px;color:#ec6b38;white-space:nowrap;">188 → 126</div>
      <div class="small" style="font-size:16.5px;margin-top:6px;line-height:1.5;">MiB · −33.0%<br>1→4 会话 RSS 峰值</div>
    </div>
  </div>
  <div class="small" style="font-size:15px;margin-top:18px;padding-top:12px;border-top:1px solid rgba(16,17,19,.12);line-height:1.5;">官方运行时基准（rpi 1.4.0 vs pi 1.4.0 · Linux x86_64）：冷启动 11.9 vs 490.7 ms（41.3×）· 就绪 RSS 27.0 vs 110.6 MiB（4.1×）· 安装 59.0 vs 227+ MiB。<br>版本 / 平台与本次横评不同，仅看量级。</div>
</div>
""", footer_left="rpi · WorkRPi 桌面 · 2026-12 入口内存横评")

# ================= 16 RUNE TECH =================
rune_items = [
    ("01", "Rust + Rune 原生引擎", "Metal / DX12 / Vulkan / WebGPU；启动零 Electron、零 DOM、零 Chromium。"),
    ("02", "浏览器按需加载", "内置浏览器用 CEF sidecar，打开才拉起；Office 预览引擎也懒加载，不开就不付内存。"),
    ("03", "原生组件", "GPU 字形渲染、Ghostty-VT 终端、虚拟化代码 / Diff 视图、SQLite + mmap draft journal、63 语言 / RTL。"),
    ("04", "内存工程", "mimalloc + 小页 / MADV_NOHUGEPAGE 补丁；切 tab trim、30s sweep、5min maintenance、Linux purge。"),
    ("05", "进程模型", "GUI 本体约 225–238 MiB（2 进程）；Agent 侧由内置 Bun 服务承担：opencode-cli serve --service，约 340–522 MiB。"),
    ("06", "本次实测口径", "整棵进程树峰值 RSS 629.6 MiB、Anon 329.4 MiB、cgroup 930.0 MiB；空载 RSS 707.8 MiB，就绪 1201.3 ms。"),
]
rune_html = ''.join(f"""
<div class="card" style="padding:14px 18px;display:grid;grid-template-columns:48px 1fr;gap:10px;align-items:center;flex:1;">
  <div class="mono" style="font-size:25px;font-weight:800;color:#7a6aa2;">{i}</div>
  <div><div style="font-size:23px;font-weight:800;">{t}</div><div style="font-size:19px;color:#6f706d;line-height:1.4;margin-top:2px;">{d}</div></div>
</div>""" for i,t,d in rune_items)

add(f"""
<div class="kicker">15 / 技术实现 · OpenCode Rune</div>
<h2 style="margin-top:14px;">OpenCode Rune<br>是怎么做到的？</h2>
<div class="sub">Rust + Rune 从零重写的桌面端，零 Electron、零 Chromium。</div>

<div style="display:flex;flex-direction:column;gap:10px;margin-top:16px;flex:1;min-height:0;">
{rune_html}
</div>
""", footer_left="rpi · WorkRPi 桌面 · 2026-12 入口内存横评")

# ================= 17 SUMMARY =================
summary_rows = [
    ("峰值 RSS", "414.0", "629.6", "−34%"),
    ("峰值 Anon（真堆）", "121.1", "329.4", "−63%"),
    ("cgroup 峰值", "174.0", "930.0", "−81%"),
    ("空载 RSS", "228.1", "707.8", "−68%"),
]
def srow(label, a, b, d):
    return f"""<div style="display:grid;grid-template-columns:1fr 150px 150px 120px;align-items:center;height:64px;padding:0 18px;border-bottom:1px solid rgba(16,17,19,.09);">
      <div style="font-size:21px;font-weight:700;">{label}</div>
      <div class="mono" style="font-size:29px;font-weight:800;text-align:right;color:#a84422;">{a}</div>
      <div class="mono" style="font-size:29px;font-weight:800;text-align:right;color:#5b4a82;">{b}</div>
      <div class="mono" style="font-size:22px;font-weight:800;text-align:right;color:#ec6b38;">{d}</div>
    </div>"""

add(f"""
<div class="kicker">16 / 总结</div>
<h2 style="margin-top:12px;">同样修 5 个 Bug，<br>WorkRPi 桌面真堆<em>省 63%</em></h2>
<div class="sub" style="font-size:23px;margin-top:8px;">WorkRPi 桌面 vs OpenCode Rune · 同一任务 · 3 轮中位数</div>

<div class="card" style="margin-top:16px;padding:10px 6px 4px;">
  <div style="display:grid;grid-template-columns:1fr 150px 150px 120px;align-items:center;height:34px;padding:0 18px;font-size:14px;color:#6f706d;font-weight:700;border-bottom:1px solid rgba(16,17,19,.14);">
    <div>单位 MiB</div><div style="text-align:right;">WorkRPi 桌面</div><div style="text-align:right;">OpenCode Rune</div><div style="text-align:right;">差距</div>
  </div>
  {''.join(srow(*r) for r in summary_rows)}
</div>

<div class="card" style="margin-top:14px;padding:16px 22px;background:rgba(236,107,56,.07);border-color:rgba(236,107,56,.35);">
  <div style="font-size:21px;font-weight:800;color:#a84422;">差距不在 GUI，在 Agent 运行时</div>
  <div style="font-size:18px;color:#2b2c2a;line-height:1.5;margin-top:4px;">同为 Rust 重写桌面端：Rune 省掉了 Electron，但 Agent 仍跑在 Bun service 里；WorkRPi 把 GUI 和 Agent 运行时都做成 Rust 原生。</div>
</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px;flex:1;min-height:0;">
  <div class="card" style="padding:18px 22px;display:flex;flex-direction:column;justify-content:center;">
    <div style="display:flex;justify-content:space-between;align-items:baseline;"><span style="font-size:20px;font-weight:800;">官网</span><span class="mono" style="font-size:13px;color:#6f706d;">PROJECT</span></div>
    <div class="mono" style="font-size:20px;font-weight:700;margin-top:7px;">rpi.bigfisharc.cn</div>
    <div class="small" style="font-size:15.5px;margin-top:4px;">文档 · 扩展目录 · 下载入口</div>
  </div>
  <div class="card" style="padding:18px 22px;display:flex;flex-direction:column;justify-content:center;">
    <div style="display:flex;justify-content:space-between;align-items:baseline;"><span style="font-size:20px;font-weight:800;">GitHub</span><span class="mono" style="font-size:13px;color:#6f706d;">SOURCE</span></div>
    <div class="mono" style="font-size:18px;font-weight:700;margin-top:7px;">github.com/bigfish1913/<br>pi-rust</div>
    <div class="small" style="font-size:15.5px;margin-top:4px;">源码 · issue · release</div>
  </div>
  <div class="card" style="padding:18px 22px;display:flex;flex-direction:column;justify-content:center;">
    <div style="display:flex;justify-content:space-between;align-items:baseline;"><span style="font-size:20px;font-weight:800;">在线 Demo</span><span class="mono" style="font-size:13px;color:#6f706d;">PLAY</span></div>
    <div class="mono" style="font-size:18px;font-weight:700;margin-top:7px;">davidhinton-xcpc.github.io/<br>rpi-ui-demo</div>
    <div class="small" style="font-size:15.5px;margin-top:4px;">三个官方界面 1:1 复刻，脚本播放</div>
  </div>
  <div class="card" style="padding:18px 22px;display:flex;flex-direction:column;justify-content:center;">
    <div style="display:flex;justify-content:space-between;align-items:baseline;"><span style="font-size:20px;font-weight:800;">完整报告</span><span class="mono" style="font-size:13px;color:#6f706d;">BENCH</span></div>
    <div class="mono" style="font-size:18px;font-weight:700;margin-top:7px;">davidhinton-xcpc.github.io/<br>pi-rust/rpi-perf-2026-12</div>
    <div class="small" style="font-size:15.5px;margin-top:4px;">全量数据 · 图表 · 方法说明</div>
  </div>
</div>

<div class="card mint-l" style="margin-top:14px;padding:16px 22px;display:flex;justify-content:space-between;align-items:center;gap:20px;">
  <div style="font-size:20px;font-weight:800;white-space:nowrap;">数据怎么来的？</div>
  <div class="small" style="font-size:16.5px;line-height:1.5;">同一任务 shop_tdd · 每入口 3 轮取中位 · 每轮独立 agent 目录 / 项目副本 / cgroup v2 叶子<br>同时采 200ms /proc 进程树与内核 memory.peak；结果全量 JSON 与报告已公开。</div>
</div>

<div class="card" style="margin-top:14px;padding:18px 22px;background:#101113;color:#fffdf8;border-color:#101113;display:flex;justify-content:space-between;align-items:center;gap:18px;">
  <div>
    <div style="font-size:22px;font-weight:800;color:#ec6b38;">rpi · 更小、更快、更方便的 Rust 编程 Agent</div>
    <div style="font-size:17px;color:#c9cbc5;margin-top:4px;">WorkRPi 桌面 · 单二进制 · 插件 ABI · 六个入口共用一个核心</div>
  </div>
  <div class="mono" style="font-size:15px;color:#fffdf8;background:#ec6b38;padding:10px 13px;font-weight:700;white-space:nowrap;">{REPO}</div>
</div>
""")

def main():
    os.makedirs(SLIDES, exist_ok=True)
    os.makedirs(PNGS, exist_ok=True)
    total = len(slides)
    for i, (content, fl, fr) in enumerate(slides, 1):
        html_path = os.path.join(SLIDES, f"{i:02d}.html")
        png_path = os.path.join(PNGS, f"{i:02d}.png")
        with open(html_path, "w", encoding="utf-8") as fh:
            fh.write(page(content, i, total, fl, fr))
        cmd = [
            "google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
            "--hide-scrollbars", "--force-device-scale-factor=1",
            "--window-size=1080,1440", "--virtual-time-budget=3000",
            f"--screenshot={png_path}", f"file://{html_path}"
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print("wrote", png_path)

if __name__ == "__main__":
    main()
