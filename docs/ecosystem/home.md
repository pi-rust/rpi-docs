# 行业方案与 Agent 市场（rpi-home）

`rpi-home` 是行业方案与 Agent 市场的网站和运营后台：面向客户按行业和任务选择 Agent、查看示例报告、试用并购买次数，也负责「博客写作助手」等商业产品的下载授权，以及账号、订单、报告和开发者中心。

[源码仓库](https://github.com/pi-rust/rpi-home) · [商业计划 v0.1](https://github.com/pi-rust/rpi-home/blob/main/docs/business-plan.md) · [博客写作助手文档](/packages/blog-writer)

## 主要入口

| 位置 | 作用 |
| --- | --- |
| `/`（网站） | Agent 市场、工作台、个人中心、价格方案、开发者中心 |
| `/admin` | 运营后台：管理员、分类与产品、订单与退款、模型网关、博客写作助手授权 |
| `docs/site.md` | 运行、模型、支付与测试配置 |
| `docs/operations.md` | 运营后台、管理员创建、开发者入驻与部署 |
| `docs/blog-writer.md` | 博客写作助手的独立版本与账号下载授权 |

## 本机启动

需要近期稳定版 Rust 和 PostgreSQL。共享内网可用时确认 `.env` 或环境变量已配置 `DATABASE_URL`（共享 NAS PostgreSQL 16 的专属 `rpi_home` 库，仅适合可信内网，不要暴露到公网）。

```sh
./scripts/setup-admin.command     # 首次：在 10 分钟内通过本机页面创建独立管理员
cargo run --locked                # http://127.0.0.1:8787/
```

- 需要使用本机 rpi 默认模型时，用 `./scripts/run-local-rpi.command` 启动，管理员可在研发协作助手中选择该引擎。
- 前端在 `web/`，直接由 Rust 嵌入，无需 Node 服务。`PORT=0 cargo run --locked` 可选空闲端口。
- 服务只绑定回环地址，`Ctrl+C` 结束前台进程。
- 外置构建缓存空间不足时，可把 `CARGO_TARGET_DIR` 指向系统临时目录并关闭 dev 调试信息。

网站默认使用本机模拟支付，注册后可领取 3 次试用。在市场搜索「退货分析师」，进入工作台即可用内置示例生成第一份报告；订单与报告在个人中心查看。

## 模型与支付环境

数据库按支付环境隔离到不同 PostgreSQL schema：

| 环境 | 配置 | schema |
| --- | --- | --- |
| 本机模拟 | 未设置 Stripe 变量 | `rpi_home_sandbox` |
| Stripe 测试 | `STRIPE_SECRET_KEY` 为测试密钥，并设置对应 `STRIPE_WEBHOOK_SECRET` | `rpi_home_test` |
| Stripe 正式 | 正式密钥、签名密钥和 `PUBLIC_ORIGIN` | `rpi_home_live` |

- `PUBLIC_ORIGIN` 为 `https://market.example.com` 形式的 HTTPS 源，无路径和末尾斜杠；反向代理需保留 Host、原样传递回调请求体和 `Stripe-Signature`。
- Stripe Checkout 事件目标为 `/api/stripe/webhook`，需订阅完成、异步成功/失败、过期、退款和争议等事件。
- 订单按分计价，示例为 29 元 30 次、79 元 100 次，可在后台「财务与套餐」修改；试用次数在 `src/account.rs` 的 `TRIAL`，修改后需重新编译。
- 服务端核对回调签名、时间、环境、订单、Checkout 会话、金额、币种与状态后，在同一事务内入账。
- 正式收款前先完成商户联调、争议处理、限流、隐私与报告留存策略；当前服务按单实例设计。

## 工作台与规则任务

18 个助手默认在 Rust 服务内按规则处理，无需登录即可在详情页查看示例输入和实际规则生成的示例报告。工作台可修改示例或粘贴自己的脱敏数据：

- 多列表格使用竖线或制表符分隔，最多 8000 个字符，规则任务最多 100 行。
- 成功保存报告扣 1 次；解析或模型失败不扣次数。
- 覆盖研发验收、审稿风险、排障步骤、财务对账、报价比较、退货率变化、抽检超限、备料缺口、合同条款变更、单证数量比对、外贸询盘、教案与引文整理等规则任务。
- 外部模型按账号授权（默认仅管理员）：配置 `MODEL_NAME` 和完整 Chat Completions 路径 `MODEL_URL`（可选 `MODEL_API_KEY`），获授权用户在工作台选择「文本模型」。原始输入会发给模型服务并可能产生费用；不会读取用户仓库、运行本机扩展或写入业务系统。
- 报告列表每页 20 份，可按助手、标题和正文搜索，支持下载、重命名和确认后永久删除；删除不退回已用次数。

## 管理后台与博客写作助手

- 模型网关（`/admin#gateway`）支持从 New API 获取模型、试跑并开放工作台调用。
- 个人中心提供付款与会员、次数与任务、开发者中心及团队售后；沙盒可完成模拟购买、试用、报告生成、团队分享、退款、版本审核和分成登记。
- 博客写作助手由运营人员按需启用，见 [docs/blog-writer.md](https://github.com/pi-rust/rpi-home/blob/main/docs/blog-writer.md)；产品安装与使用见 [博客写作助手](/packages/blog-writer)。

## 行业方案 V0.3 原型

仓库同时保留早期的 V0.3 Agent 工作台原型和验证记录，与新版网站分开运行、各自保存数据：

- 工作台预览：`artifacts/workbench.png`；验收跟进清单样例：`artifacts/followup.md`。
- 研发协作验收实测：`artifacts/acceptance.md`、`artifacts/review.png`；使用虚构订单导出记录，只核对判定标签，不代表真实项目通过率。
- 离线 HTML 与原型入口：`index.html`、`artifacts/rpi-market.html`；原型不连接客户数据、不调用模型、不安装包、不收款。
- 行业清单和首批方向（研发协作、内容传媒、电商零售等）见仓库 README 与 `docs/business-plan.md`；未实现的方案只展示样例与试点条件。
- 本机复核脚本：`python3 scripts/local.py`（仅监听回环地址，一次一组，按 Ctrl+C 正常停止会等待当前复核结束）。
- 试点单与离线市场：`catalog.js`、`app.js`、`trial.js`、`scripts/export.py` 生成离线版本。

## 维护与测试

```sh
cargo fmt --check
cargo clippy --all-targets --locked -- -D warnings
cargo test --locked
cargo build --locked
node scripts/export_catalog.cjs --check
node --test tests/site.cjs
node tests/market.cjs          # 需要 Playwright + Chromium
python3 -B -m unittest discover -s tests
```

- 更新 `catalog.js` 后运行 `node scripts/export_catalog.cjs` 并重新编译；数据库只在缺少条目时初始化内置目录，已有条目通过后台提交新版本并审核。
- 集成测试在临时目录启动私有 Unix 套接字的 PostgreSQL，默认使用本机模型替身与合成签名，不读取项目数据库，也不连接 Stripe 商户；仅测接口可设 `API_ONLY=1`。
- 访问共享 NAS PostgreSQL 的连接串与密钥只放环境变量或 `.env`，不要提交到仓库。

## 相关阅读

- [官网与扩展市场（rpi-portal）](./portal.md)：技术资源目录
- [如何收录](/ecosystem/submit)
- [博客写作助手](/packages/blog-writer)
- [运营指南](https://github.com/pi-rust/rpi-home/blob/main/docs/operations.md)
