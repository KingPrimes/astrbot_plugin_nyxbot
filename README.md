<div align="center">

<img src="logo.png" alt="NyxBot Logo" width="120"/>

# NyxBot

AstrBot 的 Warframe 助手插件，提供世界状态查询、市场交易、紫卡分析、订阅通知等功能。

[![AstrBot](https://img.shields.io/badge/AstrBot-%3E%3D4.30.2%2C%3C5-blue)](https://github.com/AstrBotDevs/AstrBot)
[![Python](https://img.shields.io/badge/Python-%3E%3D3.12-green)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

</div>

---

## 功能概览

| 模块 | 说明 |
|------|------|
| 🌍 **世界状态** | 查询警报、突击、裂隙、入侵、平原周期、虚空商人、仲裁、钢铁之路等实时数据 |
| 💰 **市场交易** | 对接 Warframe.Market API，查询物品订单、紫卡拍卖、赤毒/信条武器行情、金/银垃圾回收价 |
| 🔮 **紫卡分析** | OCR 识别紫卡截图 → 武器/词条解析 → wiki 常量表区间计算 → 伤害构成与紫卡加成估算 → 多卡片可视化渲染 |
| 📢 **订阅通知** | 群组任务订阅，定时推送世界状态变更通知（警报/突击/裂隙/入侵/奸商/仲裁等） |
| 🔍 **OCR 识别** | 基于 RapidOCR（PP-OCRv6 + onnxruntime）的文字识别，独立子进程运行，支持游戏截图解析 |
| 🌐 **中英翻译** | Warframe 物品/状态中英文名称互查，支持别名模糊匹配 |
| ⚙️ **数据管理** | Plugin Pages 管理后台：别名、翻译、紫卡词条等数据的可视化 CRUD，并可在页面内直接修改插件配置 |

---

## 指令列表

插件支持通过 `wf_command_prefix` 配置项自定义指令前缀：

- **前缀非空时**（如设为 `wf`）：指令以 `/wf help` 形式触发
- **前缀为空时**（默认）：指令以 `/help` 形式触发，无需前缀

### 世界状态

| 指令 | 别名 | 说明 |
|------|------|------|
| `警报` | — | 查看当前警报任务 |
| `突击` | — | 查看今日突击任务 |
| `仲裁` | — | 查看当前仲裁任务 |
| `仲裁表` | — | 查看有价值的未来仲裁（S/A/B 分级） |
| `更新仲裁` | — | 重拉仲裁时间表（管理员） |
| `更新分级` | — | 重拉仲裁节点分级（管理员） |
| `裂隙` | `裂缝` | 查看当前虚空裂隙 |
| `钢铁裂隙` | `钢铁裂缝` | 查看钢铁之路虚空裂隙 |
| `九重天裂隙` | `九重天` / `九重天裂缝` | 查看九重天虚空裂隙 |
| `入侵` | — | 查看当前入侵任务 |
| `奸商` | `虚空商人` | 查看虚空商人（Baro Ki'Teer） |
| `平原` | — | 查看平原周期（希图斯、金星、扎里曼） |
| `轮换` | `双衍王境` | 查看双衍王境轮换 |
| `钢铁` | — | 查看钢铁之路轮换与精华 |
| `电波` | — | 查看午夜电波任务与奖励 |
| `每日特惠` | — | 查看达尔沃每日特惠商品 |
| `1999` | `日历` | 查看 1999 日历赛季 |
| `执刑官猎杀` | `猎杀` / `执行官` / `执政官` / `执刑官` | 查看执刑官猎杀任务 |
| `遗物` | `核桃` | 查看虚空遗物掉落 |
| `希图斯` | `地球赏金` | 查看希图斯赏金任务 |
| `英择谛` | `火卫二赏金` | 查看英择谛赏金任务 |
| `索拉里斯` | `金星赏金` | 查看索拉里斯赏金任务 |

### 市场交易

| 指令 | 别名 | 说明 |
|------|------|------|
| `WM` | `市场` / `wm` / `market` | 查询 Warframe.Market 物品订单（买卖行情、玩家列表） |
| `WR` | `wr` | 查询 Warframe.Market 紫卡拍卖 |
| `RM` | `rm` | 紫卡市场估价（倾向+词条组合价格估算） |
| `CD` | `cd` / `赤毒` | 查询赤毒武器拍卖行情 |
| `XT` | `xt` / `信条` | 查询信条武器拍卖行情 |
| `金垃圾` | — | 查询可交易金装部件回收价格（Ducats 换算） |
| `银垃圾` | — | 查询可交易银装部件回收价格（Ducats 换算） |

### 紫卡分析

| 指令 | 别名 | 说明 |
|------|------|------|
| `紫卡分析` | `分析紫卡` / `Wfen` | 发送紫卡截图 → OCR 识别 → 多武器候选分析 → 趋势卡片渲染 |

### 帮助

| 指令 | 说明 |
|------|------|
| `wfhelp` | 显示 Warframe 助手完整指令帮助 |

### AstrBot 模型工具

重载 NyxBot 后，支持工具调用的聊天模型可以使用以 `llm_nyxbot_` 开头的工具，统一采用小写 snake_case 和「名称 + 对象」命名，例如 `llm_nyxbot_get_market_orders`、`llm_nyxbot_analyze_riven`。若当前人格指定了工具清单，请重新选择更名后的工具。可以直接问「本周火星集市卖什么？」或「查一下 Frost Prime 一套的 PC 卖价」。模型会收到可用于回答的文本、价格和日期。紫卡分析读取本条消息附带的截图，市场取句按会话及查询者匹配。

| 专项工具 | 可查询的内容 |
|---|---|
| `llm_nyxbot_get_news` | 游戏内新闻与社区公告，优先显示中文标题及原文链接 |
| `llm_nyxbot_get_event_announcements` | 新闻中带活动开始或结束时间的公告 |
| `llm_nyxbot_get_flash_sales` | 当前生效的游戏内商城价格、买赠及展示规则 |
| `llm_nyxbot_get_in_game_market` | 首页货架及商品。先列分区，再按分区标识查看商品 |

列表结果中的 `next_page` 指向下一页。公开指令各有对应工具，并沿用原指令的权限。紫卡拍卖使用 `llm_nyxbot_get_riven_auctions`（WR）；独立的 RM 指令目前仅提供功能状态。

工具在本轮最多等待 0.5 秒。慢查询返回 `pending` 后继续在后台运行，用户可以继续对话。任务结束后，NyxBot 通过公开的 `context.agent.run_turn()` 把原问题、参数和结果提交到原对话，由框架管理排队、模型、审核、发送与历史。切换对话后不补发旧结果。上游请求失败会返回 `error`，部分数据不可用会返回 `partial` 并附上已取得的数据。插件卸载或原轮次取消时会回收在途任务。

---

## 插件页面（Plugin Pages）

WebUI 里只有一个视图 `nyxbot-admin`（`views/nyxbot-admin/`），在 `metadata.yaml` 声明为 `plugin_page`。左侧是数据模型导航，底部「系统 → 插件设置」进入配置页。页面通过 `AstrBotPluginView.ready()` 等待宿主上下文，再用 Bridge 访问 `astrbot.api.web` 注册的接口。

本地开发请把插件复制到 AstrBot 的 `data/plugins/` 内。指向该目录外的符号链接或 Windows 目录联接会被视图路径校验拒绝；更新源码后需同步副本并重载插件。初始化失败时，指令和模型工具会暂停业务并提示查看日志、处理后重载。

- **数据管理**：Warframe 深色金属风格，跟随宿主主题；模型分组默认展开，快捷入口随访问更新。搜索会提示可检索字段，支持 `/` 聚焦搜索框。
- **数据表格**：默认展示最多 5 个重点字段，可切换显示列、恢复默认，以及选择每页 20 / 50 / 100 条。点击名称或「详情」查看完整字段，再进入编辑；新增 / 编辑 / 删除和数据源同步保留，删除需二次确认。
- **插件设置**：读取 `_conf_schema.json` 生成表单（文本框 / 数字 / 开关 / 单选 / 下拉），保存后写入插件配置文件并刷新内存配置。启动期读取的项（指令前缀、初始化模式、更新间隔、图片样式、数据库调试）标注「需重载」，重载插件后生效。
- **多语言**：页面文案由 `.astrbot-plugin/i18n/*.json` 提供，跟随 AstrBot 当前语言。AstrBot 设为韩语等没有对应文案文件的语言时，自动回退英文（目前提供 `zh-CN` / `en` / `ru`）。
- **后端接口**：`GET /astrbot_plugin_nyxbot/config`、`POST /astrbot_plugin_nyxbot/config/update`、`GET /astrbot_plugin_nyxbot/i18n`，与 `models`、`data/<model>` 一同注册。

---

## 架构

```
入口层
  main.py (NyxBotPlugin)  →  插件生命周期管理（初始化 / 终止）
  registry.py              →  指令注册 + __module__ 路径修补 + 配置驱动前缀

指令层 (src/commands/ — 23 个模块, 28+ 条指令)
  wf_alerts / wf_arbitration / wf_calendar_seasons / wf_cycle / wf_daily_deals
  wf_duviri / wf_fissures / wf_help / wf_invasions / wf_lite_sortie
  wf_market_dump / wf_market_liches / wf_market_orders / wf_market_riven
  wf_relics / wf_riven_analyse / wf_riven_market
  wf_season_info / wf_sorties / wf_steel_path / wf_syndicate / wf_void_trader

服务层 (src/service/ — 22 个服务模块)
  WorldStateService          ↔  世界状态缓存 + 自动刷新 + 翻译管道
  MarketService / Orders / Riven / Ducats / Sync  ↔  Warframe.Market 全链路
  RivenAnalyseService        ↔  紫卡 OCR 解析 + 武器匹配 + wiki 常量表区间与加成估算
  StateTranslationService    ↔  中英文名称翻译
  AliasService               ↔  别名模糊匹配
  SubscriptionService        ↔  群组任务订阅管理
  NotificationService        ↔  定时推送通知
  DataSyncService / DataAdminService  ↔  静态数据同步与管理
  NightWaveService / RelicsService / WeaponsService / WarframesService
  SentinelsService / UpgradesService / NodesService / RewardService / RivenService

数据层 (src/model/ — 60+ TortoiseORM 模型)
  model/                              →  核心模型（别名、翻译、订阅、通知、紫卡）
  model/world_state/                  →  世界状态模型（警报、突击、裂隙、入侵、周期…）
  model/market/                       →  市场模型（订单、紫卡拍卖、赤毒/信条、杜卡德）
  model/export/                       →  导出数据（战甲、武器、遗物、MOD、奖励…）
  SQLite 本地存储

渲染层 (src/render/ — 21 个卡片渲染器 + 引擎)
  CardRenderer (主引擎)  →  字体管理 / 派系图标 / 任务着色
  ImageCombiner (建造者) →  圆角矩形 / 双层边框 / 看板娘 / 文字排版
  standing.py (看板娘)   →  按本机季节自动换装（styles/1-5.png）
  card_*.py (各卡片)     →  警报 / 突击 / 裂隙 / 入侵 / 仲裁 / 平原 / 双衍
                          钢铁 / 奸商 / 电波 / 1999 / 执刑官 / 遗物 / 赏金 / 每日特惠
                          市场订单 / 紫卡拍卖 / 赤毒信条 / 杜卡德 / 紫卡分析

基础设施
  src/api/         →  Warframe.Market API / 世界状态 API / CDN 客户端
  src/ocr/         →  RapidOCR 文字识别服务（独立子进程）
  src/wenum/       →  枚举定义（派系 / 任务类型 / 裂隙类型 / 元素 / 极性 / 伤害）
  src/util/        →  工具函数（HTTP 重试 / 缓存 / 时间格式化 / 字符串 / 压缩）
  src/init/        →  初始化引擎（TortoiseORM 连接 / 导出文件下载）
  src/web_api/     →  Plugin Pages 管理后台 API
  views/           →  插件可视化视图前端（单一 View：数据管理 + 插件设置）
```

### 数据流

```
用户发送指令
  → registry.py 路由到对应 Handler
    → Service 层从缓存/API 获取数据
      → CardRenderer 渲染为 Pillow 图片
        → 返回图片消息给用户

世界状态同步
  → 后台 asyncio.Task 定时从 WF_API 拉取 JSON
    → 解析 → 翻译 → 写入 SQLite 缓存
      → 对比变更 → 触发订阅通知推送
```

### 看板娘换装

卡片右下角的看板娘立绘放在 `src/render/styles/`，按编号命名：

| 文件 | 用途 |
|------|------|
| `1.png` | 默认（常服）—— 季节图缺失时兜底 |
| `2.png` | 春季 |
| `3.png` | 夏季 |
| `4.png` | 秋季 |
| `5.png` | 冬季 |

`src/render/standing.py` 按本机当前日期（北半球：3-5 春 / 6-8 夏 / 9-11 秋 / 12-2 冬）自动选择立绘，
所有卡片统一跟随。想固定用某一张：

- 全部固定默认图：把 `SEASONAL_STANDING` 改为 `False`；
- 单张卡片固定：调用 `draw_standing(..., seasonal=False)` 或 `draw_standing_at(..., index=3)`。

例外：`/1999` 日历卡片不跟本机日期，而是按日历数据里的 `Season` 换装（春季/夏季/秋季/冬季，
兼容 `CST_SPRING` 这类枚举名）；数据里季节为空时回退默认 `1.png`。

替换立绘时保持 PNG 透明背景、正方形画布即可，渲染时会等比缩放到卡片预留区域。

---

## 安装

### 方式一：管理面板安装

在 AstrBot 管理面板的插件市场中搜索 `nyxbot` 安装。

### 方式二：手动安装

将此仓库克隆到 AstrBot 的 `data/plugins/` 目录下：

```bash
cd AstrBot/data/plugins
git clone https://github.com/KingPrimes/astrbot_plugin_nyxbot.git
```

安装依赖：

```bash
cd astrbot_plugin_nyxbot
uv sync
```

> **注意**：OCR 模型（PP-OCRv6 small，约 31MB）随 `rapidocr` wheel 一起安装，
> 首次运行不需要联网下载。推理在独立子进程中进行，原生层崩溃不会影响 bot 主进程。
>
> **从旧版本升级**：早期版本依赖 `paddleocr` / `paddlepaddle`，请先卸载，
> 否则会残留约 200MB 无用依赖：
>
> ```bash
> pip uninstall -y paddlepaddle paddleocr paddlex
> ```
>
> `paddlepaddle` 3.x 的 Linux wheel 编译期硬编码 AVX，在没有 AVX 的 CPU
> （如 Pentium G2030）上 `import` 即触发 SIGILL，会导致整个进程退出——
> 这是本项目改用 onnxruntime 的直接原因。

---

## 配置

插件安装后，在 AstrBot 管理面板的插件配置中可设置以下选项：

| 配置项 | 说明 | 类型 | 默认值 |
|--------|------|------|--------|
| `wf_data_init_mode` | 数据初始化模式：`auto` / `always` / `never` / `offline` | `string` | `auto` |
| `wf_update_interval` | 世界状态更新间隔（秒），建议不低于 60 | `int` | `600` |
| `wf_notification_retention_hours` | 通知历史保留时长（小时），超时自动清理 | `int` | `12` |
| `wf_data_source_cdn` | 数据源 CDN 地址（翻译/别名等静态数据） | `string` | `https://testingcf.jsdelivr.net/gh/KingPrimes/DataSource` |
| `wf_command_prefix` | 指令前缀，为空则无需前缀 | `string` | `""`（空） |
| `db_debug` | 数据库调试日志，开启后输出 SQL 查询日志 | `bool` | `false` |
| `qq_markdown_enabled` | 使用 Markdown 进行回复：帮助消息与市场订单查询（WM）以 Markdown 发送（链接菜单 / 表格 / 取句按钮依赖它），其余指令一律图片回复 | `bool` | `false` |
| `wf_help_buttons` | 帮助消息附带可点击按钮（点击直接查询；QQ 官方按钮为独立权限，被拒时关闭） | `bool` | `true` |
| `wf_help_logo_url` | 帮助消息顶部的项目图标（公网图片 URL，留空不显示） | `string` | 仓库 logo.png 的 jsDelivr 地址 |
| `wf_help_logo_size` | 顶部图标的显示尺寸「宽x高」，需与图片比例一致（否则被裁切；大小不设限） | `string` | `256x256` |
| `wf_help_inline_links` | 需要参数的指令以内联链接列在帮助正文（点击自动填入指令，补参数发送即可），无参数指令由按钮直接查询 | `bool` | `true` |

### 数据初始化模式

首次启动会把导出文件、CDN 静态数据和 Market API 数据导入 SQLite（约 3 万行），
之后启动默认**不会**重复导入。用一个开关就能控制：

| 模式 | 启动时数据导入 | OCR / 仲裁预热 / WorldState |
|------|----------------|---------------------------|
| `auto`（默认） | 核心表为空才导入，已导入过则跳过 | 正常启动 |
| `always` | 忽略非空判断，每次启动重跑全量导入 | 正常启动 |
| `never` | 跳过，直接使用现有数据库（反复调指令） | 正常启动 |
| `offline` | 跳过 | 一并跳过（离线 / CI，启动最快） |

判断依据是 `state_translation` / `nodes` / `weapons` / `relics` / `reward_pool` / `night_wave` /
`alias` / `orders_items` 等核心表是否全部非空 —— 只看这 10 张真实会被填充的表，
避免 `sentinels` / `upgrades` 这类尚未实现的空表把判断拉成"永远未初始化"。
`warframes` 已实现落库，但同样不参与该判断：非全量启动时会单独检查它是否为空，为空则补跑一次。

`auto` 模式下想刷新一次数据，把模式临时改成 `always` 重启，跑完再改回 `auto` 即可。
旧版本的 `wf_runtime_env` / `wf_data_force_sync` 仍会被识别并自动映射到新模式，无需手动迁移。



### 数据源 CDN 可选项

- `https://testingcf.jsdelivr.net/gh/KingPrimes/DataSource`
- `https://jsd.onmicrosoft.cn/gh/KingPrimes/DataSource`
- `https://cdn.jsdelivr.net/gh/KingPrimes/DataSource`
- `https://kingprimes.top`

---

## 项目结构

```
astrbot_plugin_nyxbot/
├── main.py                    # 插件入口（NyxBotPlugin 类）
├── registry.py                # 指令注册与模块路径修补
├── _conf_schema.json          # 插件配置 Schema
├── metadata.yaml              # 插件元数据
├── pyproject.toml             # 项目配置与依赖管理
├── requirements.txt           # Python 依赖
├── logo.png                   # 插件图标
├── LICENSE                    # 开源协议
├── views/                     # 插件可视化视图（每个一级目录 = 一个 View）
│   └── nyxbot-admin/          # 数据管理页：模型 CRUD + 插件设置
├── src/
│   ├── api/                   # 外部 API 封装
│   │   ├── api.py             #   WF 世界状态 / Market / Public Export 端点常量
│   │   ├── market.py          #   MarketClient + Platform 枚举（PC/Xbox/PS/Switch）
│   │   └── cdn_client.py      #   CDN 静态数据客户端（自动获取最新版本号）
│   ├── commands/              # 指令模块（23 个模块，28+ 条指令）
│   ├── config/                # 配置管理
│   ├── init/                  # 初始化引擎（TortoiseORM 连接、导出文件下载）
│   ├── model/                 # 数据模型（TortoiseORM，60+ 模型）
│   │   ├── export/            #   导出数据（战甲、武器、遗物、MOD、奖励、节点）
│   │   │   └── reward/        #     奖励池
│   │   ├── market/            #   市场模型（订单、紫卡拍卖、赤毒信条、杜卡德）
│   │   └── world_state/       #   世界状态模型（警报、突击、裂隙、入侵、周期…）
│   ├── ocr/                   # RapidOCR 文字识别服务（worker 子进程 + 代理）
│   ├── render/                # Pillow 卡片渲染引擎
│   │   ├── fonts/             #   字体文件
│   │   ├── styles/            #   看板娘立绘（1 默认 / 2 春 / 3 夏 / 4 秋 / 5 冬）
│   │   ├── card_renderer.py   #   主渲染引擎
│   │   ├── image_combiner.py  #   图像合成建造者
│   │   └── card_*.py          #   各卡片渲染器（21 个）
│   ├── service/               # 业务服务层（22 个服务模块）
│   ├── util/                  # 工具函数（缓存、HTTP 重试、时间、字符串、压缩）
│   ├── web_api/               # 数据管理后台 API（Plugin Pages 后端）
│   └── wenum/                 # 枚举定义（派系、裂隙类型、任务类型、元素、极性、伤害）
```

---

## 技术栈

| 类别 | 技术 | 说明 |
|------|------|------|
| 框架 | [AstrBot](https://github.com/AstrBotDevs/AstrBot) | 插件框架（`>=4.30.2,<5`） |
| 数据库 | TortoiseORM + SQLite | 异步 ORM，本地 SQLite 存储 |
| 渲染 | Pillow | 信息卡片直接绘制，无需浏览器 |
| OCR | RapidOCR + onnxruntime | PP-OCRv6 small 模型内置，子进程隔离，CPU 推理 |
| 调度 | asyncio | 原生异步定时任务 |
| 网络 | httpx | 异步 HTTP 客户端 |
| 序列化 | orjson / pydantic | 高性能 JSON 解析与数据校验 |
| 缓存 | cachetools | 内存缓存（TTL 策略） |

---

## 开发

### 代码风格

| 规则 | 说明 |
|------|------|
| **Python 版本** | `>=3.12` |
| **Linter** | `ruff>=0.9.0` |
| **测试** | `pytest>=8.0.0` + `pytest-asyncio>=0.25.0` |
| **类型注解** | 所有函数使用完整类型标注，文件头必须包含 `from __future__ import annotations` |
| **文档字符串** | 中英双语 docstring，描述模块/类/方法的功能 |
| **异步** | 所有 Handler 和服务方法均为 `async` |
| **导入** | 使用相对导入（如 `from ...registry import wf`） |
| **结果返回** | 使用 `yield event.plain_result()` 返回文本，`yield event.chain_result()` 返回图片 |

### 添加新指令

1. 在 [`src/commands/`](src/commands/) 目录下创建新的指令文件（如 `wf_plain.py`）
2. 使用 [`registry.py`](registry.py) 提供的 `wf` 装饰器注册指令：

```python
"""wf_plain - /平原 - 查看平原周期"""
from __future__ import annotations

from astrbot.api.event import AstrMessageEvent
import astrbot.api.message_components as Comp

from ...registry import wf
from ..service.world_state import WorldStateService
from ..render.card_renderer import CardRenderer


@wf.command("平原")
async def wf_plain(self, event: AstrMessageEvent):
    """查看平原周期"""
    data = await WorldStateService.get_cetus_cycle()

    if not data:
        yield event.plain_result("暂无数据")
        return

    renderer = CardRenderer()
    img = renderer.create_cycle_card(data)
    img_bytes = CardRenderer.render_to_bytes(img)

    yield event.chain_result([Comp.Image.fromBytes(img_bytes)])
```

3. 在 [`src/commands/__init__.py`](src/commands/__init__.py) 的 `register_all()` 中导入新模块：

```python
from . import wf_plain  # noqa: F401
```

> **注意**：[`registry.py`](registry.py) 会自动修补 Handler 的 `__module__`，确保 AstrBot 插件管理器能正确发现独立文件中定义的 Handler。

### 常用命令

```bash
uv run ruff check .     # 代码规格检查
uv run pytest            # 运行测试
uv run pytest tests/ -k "test_name"  # 运行单个测试
uv sync                  # 安装/更新依赖
```

---

## 许可证

详见 [LICENSE](LICENSE) 文件。
