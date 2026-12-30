# rpi Host / Web / TUI CPU 与内存物理极限优化

- 柱状图报告：`index.html`
- 原始数据：`data/{host,web,tui,fair-compare,blog-1000-repro}.json`
- 复现脚本：`bench.py`、`verify.py`、`blog_fixture.py`、`blog_host_1000_bench.py`、`README.md`

口径：原版 STDIO / 原版 Host / 优化版 Host 分别标注；本机 Linux `/proc` 统计，官网博客 macOS `phys_footprint` 绝对值不可直接相减。
