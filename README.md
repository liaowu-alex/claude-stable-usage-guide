# Claude 稳定使用指南

**[打开图文版](https://liaowu-alex.github.io/claude-stable-usage-guide/) · [已付款却用不了](#billing) · [网关报错](#gateway) · [账号已停用](#appeal) · [八种方案横评](#comparison)**

人在中国大陆，买了海外 VPS、连上 VPN、付了订阅费，能保证 Claude 账号一直可用吗？**不能。** 网络连通、付款成功和账号使用资格是三个独立问题。先确认哪一关出了问题，再决定还要不要花钱。

[Alex](https://alex-build.top/) · 2026 年 12 月 25 日更新 · 适用 Claude 网页版、Claude Code 和团队 API

[01 地区与账号](#access) · [02 付款与续费](#billing) · [03 VPS 与 VPN](#network) · [04 环境隔离](#isolation) · [05 网关配置](#gateway) · [06 断线排查](#help) · [07 申诉与备份](#appeal) · [08 方案横评](#comparison)

<a id="access"></a>

## 01　先判断账号能不能用

**我人在中国大陆，怎样做才不会被封？** 截至本次核对，Anthropic 没有把中国大陆列入支持地区。你所在的地点、所属组织是否符合条件，都要单独看。把服务器放到海外、换一张卡或隔离浏览器，都不能让官方承诺保留账号。

### 第一步　查实际使用地点

1. 打开 [Anthropic 支持地区政策](https://www.anthropic.com/legal/supported-regions)，核对页面的生效日期，再向下查找所在地。名单按英文排序，可以按 `⌘F` 或 `Ctrl+F` 搜索。
2. 个人按**操作时人在哪里**判断。出差期间即使保留原来的订阅，也要重新核对。公司用户还需核对机构的注册地、总部、控股及控制关系。政策也覆盖通过云平台和授权经销商提供的 Claude 模型。
3. 如果不符合条件，先别新购订阅或远程主机。已经付款的读者可以直接看[核对订单、停续费和退款](#billing)。已有重要资料，优先看[导出与申诉](#appeal)。

![Anthropic 地区政策页面左下显示生效日期，右侧有历史版本](docs/assets/regions.png)

*图 01　[地区政策原页](https://www.anthropic.com/legal/supported-regions) · 页面这里显示生效日期。支持名单在正文中，不能只看银行或云主机所在地区。*

### 第二步　认清你看到的提示

| 你遇到的现象 | 现在就做 | 先别做 |
| --- | --- | --- |
| 打不开、转圈、请求超时 | 查[实时服务状态](https://status.claude.com/)和[网络排查](#help) | 直接认定账号已封 |
| 网页正常，终端却报 401 或 403 | 核对[请求地址和认证来源](#gateway) | 直接删光本地配置 |
| 钱扣了，页面仍是 Free | 查[收据、登录邮箱和原购买渠道](#billing) | 在另一个渠道再买一次 |
| 提示验证码或身份核验 | 直接从[官方入口](https://claude.ai/)查看核验要求，异常时联系[支持团队](https://support.claude.com/en/articles/9015913-how-to-get-support) | 交给陌生人代验或转交登录码 |
| 明确提示账号被停用或组织被暂停 | 保存通知，查[账号和组织的不同复核入口](#appeal) | 继续花钱换设备、换线路 |

### 第三步　降低自己能控制的风险

- **保留自己控制的登录方式。** 个人账号只由本人使用。团队用独立席位，避免把账号、验证码或 API 密钥交给代充、合租和代登服务。见[个人服务条款](https://www.anthropic.com/legal/consumer-terms)。
- **按实际用途检查限制。** 有业务风险的场景，先让团队核对[使用政策](https://www.anthropic.com/legal/aup)和组织权限。不要用新账号试探旧账号收到的限制。
- **记住最后一次成功的条件。** 记录入口、组织、购买渠道、运行位置和时间。故障发生后一次只改一项，才能判断到底是什么恢复了。
- **别把个案当作规则。** 目前没有可以据此承诺安全的固定时区、住宅 IP 评分、支付卡段或「养号天数」。如果一份教程声称能保证永不封号，先让它给出官方依据。

**检查结果**　只有使用资格、付款和服务状态都分清了，才知道下一步该查哪一项。只用网页聊天的读者不需要搭 VPS、Docker 或模型网关。

<a id="billing"></a>

## 02　付款前怎么查，扣款后怎么处理

### 先认账单，再决定要不要付款

| 费用是谁收的 | 到哪里核对 | 它买到了什么 |
| --- | --- | --- |
| Claude 网页订阅 | [Settings → Billing](https://claude.ai/settings/billing) | 该账号的订阅权益和周期 |
| iPhone 或 Android 内购 | [Apple 订阅](https://support.apple.com/zh-cn/118428)或[Google Play 订阅](https://play.google.com/store/account/subscriptions) | 对应商店的订单与续费安排 |
| 开发者 API | [Claude Console](https://platform.claude.com/) 的 Usage、Billing | 当前组织的 API 额度和消耗 |
| 团队网关或云平台 | 公司分配的项目和云账单 | 公司采购的模型用量，费用归属由接入方式决定 |
| VPS 主机商 | 主机商的 Billing 页面 | 计算、磁盘、流量等资源，不包含 Claude 订阅 |

![官方计费页的个人、团队、API 标签及不同周期](docs/assets/plans.png)

*图 02　[Claude 定价页](https://claude.com/pricing) · 先看上面的计费类别，再看月付或年付。按月折算价格和今天一次扣多少钱可能不同。*

### 符合条件，第一次在网页订阅

1. 用自己的账户打开 [Billing](https://claude.ai/settings/billing)。核对左下角头像下的邮箱、当前组织和现有套餐。已有公司席位时先确认是否还需要个人订阅。
2. 按[订阅说明](https://support.claude.com/en/articles/8325609-how-do-i-sign-up-for-the-pro-plan)，在 **Settings → Billing → Upgrade plan** 选择套餐。以 Pro 为例，选 **Get Pro plan**，确认月付或年付、本次总价和下次续费时间。
3. 使用本人有权使用的信用卡或借记卡。按[官方付款要求](https://support.claude.com/en/articles/9402418-why-was-my-card-declined)核对发卡地和账单所在国家或地区，两者都应受支持且一致。按银行保存的真实账单地址填写，按需完成银行的 3DS 确认。
4. 提交一次后返回 **Billing → Invoices → View** 查看发票，同时检查套餐是否生效。记录收据邮箱、订单号和续费日期，别在公开截图里留下账单信息。

![Claude 官方帮助页标注从 Billing 进入 Upgrade plan 的位置](docs/assets/billing.png)

*图 03　[升级指引](https://support.claude.com/en/articles/8325609-how-do-i-sign-up-for-the-pro-plan) · 这是官方帮助页中的菜单路径。实际结账页涉及个人信息，未展示私人账单。*

### 已经付款，却没有拿到预期权益

| 发生了什么 | 按这个顺序查 |
| --- | --- |
| `Card declined` | 核对卡片和账单资料 → 查看银行验证和余额 → 向发卡行询问失败原因。付款拒绝本身不能确定账号状态 |
| 银行显示扣款，网页仍是 Free | 分清预授权与已入账 → 收据邮箱对照当前账号 → 到原购买渠道查订单。已入账却无权益，带订单号找[客服](https://support.claude.com/en/articles/9015913-how-to-get-support) |
| 网页已订阅，终端又产生 API 费用 | 在终端会话输入 `/status`，核对认证来源和组织，再对照 [Console](https://platform.claude.com/) 的用量。具体见[网关检查](#gateway) |
| 续费失败 | 网页购买在 **Billing** 找到默认付款方式旁的 **Update**。内购回原商店处理，见[账单问答](https://support.claude.com/en/articles/8325618-paid-plan-billing-faqs) |

### 暂时用不了，怎么停续费、申请退款

**停续费**　网页购买走 [Billing → Cancel](https://support.claude.com/en/articles/8325617-cancel-your-pro-max-or-ultra-subscription)，按提示完成并核对结束日期。移动端购买回原商店管理订阅。尽量在下一次扣款至少 24 小时前完成。

**退已付的钱**　按[退款流程](https://support.claude.com/en/articles/12386328-request-a-refund-for-a-paid-claude-plan)，网页端左下角头像 → Help → Get help → Send us a message → Accept → Claude Refund Request。选择真实原因，核对可退金额再确认。iOS 订单到 [Apple 退款入口](https://reportaproblem.apple.com/) 核对。无法登录时使用[帮助中心](https://support.claude.com/en/articles/9015913-how-to-get-support)。取消续费和退回既有款项需要分别确认。

**检查结果**　能找到唯一对应的订单、实际付款渠道、权益状态与下一次续费日期。发现异常时先暂停重复购买。

<a id="network"></a>

## 03　VPS 和 VPN 各管哪一段

**先决定是否需要这一步。** VPS 是租用的远程电脑。VPN 可以把你的电脑与获准访问的远端设备连接成私网。模型网关则决定应用把模型请求发给谁。这三项可以独立使用。

| 使用情形 | 需要什么 |
| --- | --- |
| 浏览器在本人电脑上使用 Claude | 资格和网络都正常时，不必购买 VPS |
| 公司代码在远程 Linux，需要断网后继续构建 | VPS 或已有服务器，加一条获准访问它的连接 |
| 同事要从不同设备访问同一开发机 | 用组织批准的私网 VPN 管理设备和访问权限 |
| 公司要求统一模型权限和成本 | 去看[模型网关](#gateway)，单独购买 VPN 解决不了计费问题 |

### 第一步　建一台有明确用途的远程工作机

以下以 DigitalOcean 和 Ubuntu 为例，用于在获授权的主机上运行自己的远程项目。**已有机器从第二步开始。** 如果唯一目的是获得地区使用资格，停在这里，不要买主机。

1. 对照[创建主机图解](https://docs.digitalocean.com/products/droplets/how-to/create/)，进入项目 → **Create → Droplets**。按公司数据存放要求和团队位置选机房。选一套项目支持、仍在维护期的 Ubuntu LTS 镜像。
2. 按项目实际占用选 CPU、内存与磁盘。只跑命令行和跑大型构建的要求不同。先核对[系统要求](https://code.claude.com/docs/zh-CN/setup#system-requirements)，有容器和编译任务还要为它们留空间。
3. 在 **Authentication → SSH Keys** 选择已有公钥，或通过 **Add SSH Key** 添加自己的公钥。私钥留在本人设备上。检查备份、磁盘、流量、按小时计费和月度预算，再决定是否创建。
4. 创建后确认能从云控制台恢复访问。按[防火墙说明](https://docs.digitalocean.com/products/networking/firewalls/how-to/create/)把管理入口限定给可信来源。按 [SSH 连接说明](https://docs.digitalocean.com/products/droplets/how-to/connect-with-ssh/)核对主机身份并连接，日常工作使用普通用户。

![DigitalOcean 的 Choose an image 页面与 Ubuntu LTS 镜像](docs/assets/chooseos.png)

*图 04　[操作系统选择](https://docs.digitalocean.com/products/droplets/how-to/create/) · 选项目支持的系统版本。这里决定的是软件运行环境。*

![云主机的 CPU、内存与小时单价选择](docs/assets/vmtypes.png)

*图 05　[资源和计费示例](https://docs.digitalocean.com/products/droplets/details/pricing/) · 核对所选方案的完整费用。部分套餐关机后仍计费，不能把关机当成取消。*

### 第二步　用私网 VPN 连接自己的两台设备

下面用 Tailscale 举例，仅连接自己的设备。公司有指定 VPN 时，直接按管理员发放的客户端和配置加入，不要再叠加一套。

1. Mac 从 [Tailscale 下载页](https://tailscale.com/download/mac)安装客户端，登录你获准使用的网络。已有管理策略的设备按组织要求操作。
2. 在远端 Linux 的管理终端，按[官方 Linux 安装页](https://tailscale.com/docs/install/linux)选择当前系统并完成安装。首次连接时运行下方命令，按终端给出的登录提示完成授权。不要把登录链接转发给他人。

```bash
sudo tailscale up
```

3. 到[设备列表](https://login.tailscale.com/admin/machines)核对两台机器。如果显示等待审批，请管理员确认。只给需要的成员开放到开发机的访问权限。
4. 在远端执行下面两行，记下远端的私网地址。打开 Mac 客户端，确认能看到对应主机。这里使用设备互联功能，不需要让整台电脑的网页流量经过服务器。

```bash
tailscale status
tailscale ip -4
```

![Tailscale 下载页选择 macOS 或 Linux](docs/assets/tailscale.png)

*图 06　[客户端下载](https://tailscale.com/download/mac) · Mac 与 Linux 分别安装对应版本。登录后按[快速开始](https://tailscale.com/docs/how-to/quickstart)核对设备。*

### 第三步　验收连接，再启动长期任务

在 Mac 打开第二个终端，用远端普通用户名和刚才看到的私网地址替换下面的占位文字。如果已经安装 [Tailscale 命令行](https://tailscale.com/docs/reference/tailscale-cli)，也可以先做一次 `tailscale ping 主机名`，单独检查两台设备能否互通。

```text
ssh 远端用户名@远端私网地址
```

连接成功后逐行执行以下命令。`hostname` 应显示远端主机名，`whoami` 应是你的工作用户，`pwd` 应指向你预期的目录。也可在 VS Code 中选择 [Remote-SSH: Connect to Host](https://code.visualstudio.com/docs/remote/ssh)。

```bash
hostname
whoami
pwd
```

![VS Code Remote SSH 的服务器选择框](docs/assets/remote.png)

*图 07　[远程连接界面](https://code.visualstudio.com/docs/remote/ssh) · 输入自己的远端用户和私网主机。不要直接照抄示例地址。*

如果项目要跑两小时，别只开一个普通 SSH 窗口。远端已安装 [tmux](https://github.com/tmux/tmux/wiki/Getting-Started) 时，可以运行 `tmux new -s work`，在里面启动构建。先按 `Ctrl+B`，松开后按 `D` 离开会话，重新连接后运行 `tmux attach -t work`。这能保留远端进程，无法抵御服务器重启或上游模型断流。重要任务仍需定期保存结果。

**检查结果**　远端能登录、关掉本机连接后能找回任务，才能说明远程工作环境可用。保留原管理通道直到第二条连接确认成功。若只剩 Claude 请求失败，下一步看[请求实际经过的网关](#gateway)。

<a id="isolation"></a>

## 04　把个人、工作和项目环境分开

**先想清楚要隔离什么。** 个人聊天意外用上公司账号、终端沿用旧 API 配置、两个项目互相覆盖依赖，解决方法各不相同。隔离能降低串用账号、发错数据和误扣费的风险，不能改变服务资格。

### 只想分开网页登录，用浏览器用户场景

1. 在 Mac 打开 Safari，选 **Safari 浏览器 → 设置 → 用户场景**。首次使用点「开始使用用户场景」，已有场景则点左下角加号。参照 [Apple 官方图解](https://support.apple.com/zh-cn/105100)。
2. 给工作场景取一个容易识别的名称和颜色。用「文件 → 新建工作窗口」进入，再从[官方登录页](https://claude.ai/)登录自己的工作账号。
3. 先核对左下角的邮箱和组织，再打开项目。个人窗口保留原有用途。用户场景分开 Cookie、历史记录和网站数据，但密码等内容仍可能共享。

![Safari 用户场景设置窗口，左侧选择不同场景，右侧设置名称与颜色](docs/assets/safari.png)

*图 08　[Apple 官方界面](https://support.apple.com/zh-cn/105100) · 用不同的窗口颜色标识个人和工作空间。它不会单独隔离终端。*

### 终端和桌面应用也要分开，用独立系统用户

1. 按 [Apple 添加用户说明](https://support.apple.com/zh-cn/guide/mac-help/mchl3e281fc9/mac)进入「系统设置 → 用户与群组 → 添加用户」。工作环境通常选「标准」即可，公司设备先按 IT 规则办理。
2. 登录新用户，打开终端执行 `whoami` 和 `pwd`，核对系统身份和主目录。只取工作所需的仓库及团队批准的配置，不要整份迁移旧用户的登录目录或钥匙串。
3. 进入目标项目打开 Claude Code，输入 [`/status`](https://code.claude.com/docs/zh-CN/commands)，核对账号与请求地址。若仍出现旧网关，查项目级及管理员下发的[配置来源](https://code.claude.com/docs/zh-CN/settings)，不要直接清空整个目录。

### 只需要分开项目依赖，用开发容器

1. 按 [Dev Containers 教程](https://code.visualstudio.com/docs/devcontainers/tutorial)准备 Docker 和 VS Code 扩展，打开可信的项目目录。先检查 `.devcontainer/devcontainer.json` 里的挂载路径和启动命令。
2. 需要在容器内运行 Claude Code 时，将[官方开发容器配置](https://code.claude.com/docs/zh-CN/devcontainer)合并进项目配置。不要把个人主目录、全部密钥或不需要的宿主机管理权限带进去。
3. 按 `⌘⇧P`，选 **Dev Containers: Reopen in Container**。已在容器中改过配置就选 **Rebuild Container**。新终端里运行 `pwd`、`claude --version` 和项目自己的测试命令。

![VS Code 远程开发命令菜单，可以选择在容器内打开文件夹](docs/assets/container.png)

*图 09　[容器菜单](https://code.visualstudio.com/docs/devcontainers/tutorial) · 已经有项目时用 Open Folder in Container 或 Reopen in Container。图中高亮的是新建容器。*

**检查结果**　工作窗口的组织正确，终端显示预期身份，项目测试在预期机器上运行。容器内对已挂载文件的修改仍会落到宿主机，重要文件要单独备份。

<a id="gateway"></a>

## 05　先查请求发到哪，再修网关

最常见的例子是，浏览器里聊天正常，终端却一直报错，或者已经买了 Pro，API 账单还在涨。网页和终端可能根本没用同一种认证。

### 第一步　在出错的窗口里看实际配置

在真正运行任务的那台机器、那个项目里启动 Claude Code，输入 `/status`。本机、远程 SSH 和容器里的终端要分别看。对照[网关连接说明](https://code.claude.com/docs/zh-CN/llm-gateway-connect)核对以下字段。

| 看到的字段 | 需要确认什么 |
| --- | --- |
| `Login method` | 是个人订阅还是预期的团队登录？ |
| `Anthropic base URL` | 是否出现自己不认识的地址？直接使用默认服务时通常不显示这行。云平台原生接入检查相应平台字段 |
| `Auth token`、`API key` 或 `apiKeyHelper` | 实际采用哪种认证来源？核对名称即可，不要复制密钥 |
| `Gateway sign-in` | 公司网关要求 SSO 时是否已登录？若显示未登录，按管理员的登录说明处理 |
| `Proxy` | 这里显示的是网络代理，和上面接收模型请求的网关要分别查 |

### 第二步　查有没有忘掉的配置

下面这段适用于 **Mac 的 zsh 或 Linux 的 bash**。在普通终端里运行，只列出已导出的变量名称，不输出任何值。不要把完整的环境变量、配置文件或令牌发到群里。

```bash
env | cut -d= -f1 | grep -Ei '^(ANTHROPIC_(BASE_URL|API_KEY|AUTH_TOKEN)|HTTPS?_PROXY|NO_PROXY|NODE_EXTRA_CA_CERTS|CLAUDE_CODE_USE_(BEDROCK|VERTEX|FOUNDRY))$'
```

- **看到地址或认证变量**　先弄清是个人配置、项目脚本还是组织统一管理。检查 `~/.zshrc`、`~/.bashrc` 和[Claude Code 各级设置](https://code.claude.com/docs/zh-CN/settings)里的 `env`。如果是自己早已停用的配置，先备份对应文件，只撤掉确认过期的那一项，重开终端和会话，再查 `/status`。
- **没输出，应用却仍显示网关**　继续查 IDE 启动环境、远端配置、项目设置和管理员下发项。空结果只说明这个终端没导出列出的变量。
- **出现不认识的第三方地址**　先暂停发送项目内容。向管理员核对地址归属、请求去向和日志保留方式。曾把真实密钥交给未知服务时，到签发方控制台撤销并更换该密钥。

### 第三步　公司要求接网关时，先用临时配置核对

只用个人官方订阅、且没有组织网关的读者跳过这一步。公司已经下发配置时也不要重复填写。

1. 向管理员确认网关基础地址、允许使用的模型、认证方式和用量所属的项目。打开[协议兼容表](https://code.claude.com/docs/zh-CN/llm-gateway-protocol)，确认对方能接收 Anthropic Messages。仅支持 OpenAI Chat Completions 的地址不能直接当作这一入口。
2. 管理员已配置凭据助手、只需要你提供地址时，在新终端中用实际的、已核准的基础地址替换下方示例。只对本次进程生效。若没有网关凭据，先完成[团队登录或凭据配置](https://code.claude.com/docs/zh-CN/llm-gateway-connect)，不要把私人账号凭据发送给未知地址。

```bash
ANTHROPIC_BASE_URL="https://gateway.example.com" claude
```

3. 重新打开 `/status`，确认显示的地址和凭据来源都正确。Claude Code 的 Messages 入口会追加 `/v1/messages`，一般不用把整段接口路径重复填到基础地址里。
4. 发一条不含业务数据的短消息，例如「只回复 OK」。记下时间，去团队用量记录核对模型、项目和实际计费方。只改基础地址不能证明已经切换账单。见[网关计费说明](https://code.claude.com/docs/zh-CN/llm-gateway)。

![官方表格列出网关令牌、API 密钥和凭据助手的不同用途](docs/assets/gateway.png)

*图 10　[认证方式对照](https://code.claude.com/docs/zh-CN/llm-gateway-connect) · 认准团队指定的一种方式。不要把真实值放进 README、聊天记录或共享脚本。*

### 第四步　按症状修，不要一次换三样

| 症状 | 先检查 |
| --- | --- |
| 200 却返回一整页 HTML | 可能进了网页登录页或网关首页。核对基础地址、登录状态和反向代理路由 |
| 401 | 核对凭据来源、有效期和认证头类型。确认请求到底被网关还是上游拒绝 |
| 403 | 查组织授权、模型白名单和使用资格。保留错误正文，不能仅凭数字判断账号已封 |
| 404 | 检查接口路径是否重复、模型别名是否存在、项目能否访问该模型 |
| 429 | 看错误正文和重试时间，区分瞬时速率、使用额度、组织月度预算和网关自设的限制 |
| 502、504，或短答成功而长答半途停止 | 对照同一时间的网关与上游日志，检查流式响应缓冲、空闲超时和连接中断 |
| TLS 证书错误 | 让 IT 核对企业证书链，按[企业网络配置](https://code.claude.com/docs/zh-CN/network-config)加载批准的 CA。不要关闭证书验证 |

**检查结果**　短请求能返回、正常长度的回答能结束、账单记在正确项目，三项都要核对。仍有问题就带请求编号找网关管理员，参照[官方 API 错误表](https://platform.claude.com/docs/en/api/errors)。

<a id="help"></a>

## 06　突然不能用，先判断哪里断了

### 一分钟内先做三件事

1. **记下错误。** 保留时间、时区、入口、完整报错、请求编号。截图时遮住账号、密钥、支付资料和客户内容。先保存已经生成的结果，别连续重发可能收费的长任务。
2. **看服务状态。** 打开 [Claude Status](https://status.claude.com/)，找发生问题的产品和时段。网页、API 和不同模型可能只有一项出故障。发生大范围故障时，先等官方更新。
3. **只对照一个变量。** 在有权使用的前提下，网页正常而终端失败，先查[认证与网关](#gateway)。仅远端失败，先查[远程连接](#network)。所有入口都出现明确停用通知，去看[复核流程](#appeal)。

![Claude Status 页面显示服务总状态与不同模型的可用性历史](docs/assets/service.png)

*图 11　[实时状态页](https://status.claude.com/) · 绿色表示截图当时的总体状态，不能证明某个账号或企业网关没有故障。*

### 区分没额度、过载和停用

- **看到使用上限或重置时间**　网页登录后看[用量页](https://claude.ai/settings/usage)，终端会话输入 `/usage`。先核对重置时间，再决定要不要调整套餐。API 账户去 [Console](https://platform.claude.com/) 核对预算。
- **看到 529 或上游 5xx**　查看[服务端错误说明](https://code.claude.com/docs/zh-CN/errors#server-errors)。先确认服务恢复，再试一条短请求。若只有公司的网关失败，请管理员对照两边的请求记录。
- **客户端启动或登录循环**　在会话里输入 [`/doctor`](https://code.claude.com/docs/zh-CN/commands)，先看诊断建议再选择修复。应用无法启动时走[安装与登录排错](https://code.claude.com/docs/zh-CN/troubleshoot-install)。不要先删除全部会话和本地配置。
- **看到明确的停用邮件或页面**　不要从陌生邮件里的付款或代解封链接登录。自己打开官网检查提示，按下一节办理。

![官方用量示例中展示 Estimated cost 和模型消耗](docs/assets/usage.png)

*图 12　[用量说明](https://code.claude.com/docs/zh-CN/costs#track-your-costs) · Estimated cost 是会话成本估算。判断实际扣款请看发票或调用方账单。*

**检查结果**　能够说清受影响的是整项服务、某个组织、某条网关、某台设备，还是单个模型。原因仍不明时保留原始信息，不要猜测是哪一个设备特征触发了封禁。

<a id="appeal"></a>

## 07　账号已停用，怎么申诉和保留资料

### 第一步　找对入口

- **个人账户**　从 [Claude 官方申诉说明](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)进入，登录受影响的账号，点击 **Submit an appeal**。描述实际使用地点、真实用途和你看到的提示。若提示与你的情况不符，说明具体哪一点需要复核。
- **组织被暂停**　在受影响的组织旁找 **Request a review**。普通成员看不到这一项时，让组织负责人核对通知和权限。
- **无法登录或根本找不到通知**　打开[帮助中心](https://support.claude.com/en/articles/9015913-how-to-get-support)，按无法访问账户的情况联系支持。普通登录故障和账号复核有不同处理队列。

![申诉页的 Submit an appeal 和需要登录的提示](docs/assets/appeals.png)

*图 13　[官方账号复核入口](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals) · 只有明确的限制通知才走申诉，单次超时先查服务。*

### 第二步　整理一次完整的说明

以下内容只提交给官方支持。没有的信息可以留空，不要猜测或编造。

```text
发生时间和时区
受影响的入口和组织
使用时的实际所在地
当时的真实用途和操作
收到的提示原文及请求编号
已核查的服务状态、权限和账单
希望复核的具体问题
```

保留工单编号，有补充就在同一个工单里回复。不要附密码、验证码、登录链接、密钥或完整卡号。服务方决定复核结果。还在自动续费的账号，单独处理[取消与退款](#billing)，提交申诉不会自动完成这两项操作。

### 第三步　把允许导出的资料保存下来

1. 在能访问账户设置时，用网页或桌面版进入 **Settings → Privacy → Export data**。按[数据导出说明](https://support.claude.com/en/articles/9450526-export-your-claude-data)提交请求。团队成员可能需要组织管理员先开启权限。
2. 等通知邮件，用同一账号在链接生成后 24 小时内下载。若先拿到 `manifest.json`，按其中链接逐项获取文件。下载后打开检查，不要只保存临时链接。
3. 原始上传文件要另存。Artifacts 在导出记录里可能只有链接，重要正文要另外保存。账户被停用后，实际可导出的内容可能受限，按[受限账户数据说明](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)办理。

![官方帮助页中 Settings、Privacy、Export data 的位置](docs/assets/export.png)

*图 14　[数据导出路径](https://support.claude.com/en/articles/9450526-export-your-claude-data) · 建议平时就保存重要结果，避免到停用时才第一次导出。*

### 在中国大陆，手上的工作怎么继续

如果你需要今天交付，先从已经取得且有权使用的本地材料恢复。把最终文稿、源文件和待办清单留在可控的目录里。代码保存在授权仓库，团队文档放在允许使用的工作区。选择当地可用且团队批准的服务，或符合项目条件的本地工具，先用一份不含客户数据的样例对照输出，再决定是否迁移。不要把整份对话导出包直接交给另一家服务。

**检查结果**　知道复核工单在哪里、订阅是否还会续费、哪些内容已经实际下载。即使暂时无法登录，也能从最近一个已保存的版本继续工作。

<a id="comparison"></a>

## 08　八种方案最后怎么选

把选择标准放在能验证的事情上。比如项目能否持续运行、谁能读取数据、钱记在哪个账户，以及出现问题后能否恢复。官网没有发布按机房、卡段或设备环境划分的可靠封号概率，这里不做「防封星级」。

| 方案 | 适合的实际需要 | 要付出的代价或仍需核对的事 |
| --- | --- | --- |
| [01 开发容器](#isolation) | 项目依赖经常冲突，需要可重建的环境 | 镜像、内存和挂载权限，容器仍可改动挂载文件 |
| [02 macOS 虚拟机](https://kb.parallels.com/en/125561) | 需要完整、独立的系统测试环境 | 系统兼容性、授权、磁盘和备份 |
| [03 本机使用](#access) | 在支持地区日常聊天、写作或开发 | 先确认资格、账号和套餐，无需额外主机 |
| [04 VPS 与私网 VPN](#network) | 远程构建、多人受控访问、长任务 | 主机与流量费用，需自己管理连接和备份 |
| [05 企业云平台](https://code.claude.com/docs/zh-CN/amazon-bedrock) | 团队已有云采购和预算管理 | 组织、地区、模型权限和云账单仍需核对 |
| [06 VS Code 与 Copilot](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_claude) | 希望在编辑器里统一模型入口 | 核对实际模型提供方、用量与组织许可 |
| [07 远程 Mac](https://support.apple.com/zh-cn/guide/mac-help/mh11848/mac) | 构建依赖 Xcode 或特定 macOS 版本 | 设备、电源、远程访问和维护 |
| [08 团队模型网关](#gateway) | 集中管理权限、预算与模型路由 | 认证、超时、日志权限及供应商管理 |

### 付钱前算一次总成本

**每月现金支出 = 订阅费 + 另计的模型调用费 + 主机费 + 存储、备份和流量费。** 订阅已经包含的用量不要重复计费。需要比较自建与托管时，再加上维护工时乘以自己的小时成本。

举个假设的例子，主机每月 15 美元，存储 3 美元，维护一小时折算 20 美元，合计多支出 38 美元。如果它能让团队夜间构建不中断，就有可核对的收益。如果只是为了避免地区限制，这笔支出买不到使用资格。

---

[回到第一步](#access) · [作者主页](https://alex-build.top/) · [反馈失效链接或界面变化](https://github.com/liaowu-alex/claude-stable-usage-guide/issues)

本指南独立编写。配图于 2026 年 12 月 25 日截取自图注所列的官方公开页面、帮助文档或其中的界面示例，仅保留操作相关区域。未展示私人账号和真实付款记录。具体资格、入口、价格与服务状态以使用当日的官方页面为准。
