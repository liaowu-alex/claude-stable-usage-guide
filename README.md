# Claude 稳定使用指南

**[打开图文教程](https://liaowu-alex.github.io/claude-stable-usage-guide/) · [下载练习文件](https://liaowu-alex.github.io/claude-stable-usage-guide/lab/reader.zip) · [直接看八种方案横评](#comparison)**

第一次用 Claude Code，要先买服务器吗？如果你在支持地区、有可用账号，手边的电脑通常就够了。先让它修好一个点了没反应的按钮，再决定是否要为云主机、第二台 Mac 或团队网关付钱。

这篇教程以 macOS 为例，提供 VS Code 和终端两条路径。遇到登录失败、额度用完或账号受限，可以直接去看[按现象排错](#help)。只想用网页聊天的读者，读完第一节就能开始。

作者 [Alex](https://alex-build.top/) · 2026 年 12 月 25 日更新 · 独立教程

[01 使用资格与账单](#access) · [02 准备练习](#lab) · [03 安装与登录](#setup) · [04 修改与验收](#fix) · [05 用量与备份](#keep) · [06 排错与申诉](#help) · [07 八种环境实操](#routes) · [08 方案横评](#comparison)

<a id="access"></a>

## 01　确认使用资格和账单

### 先看地区，再选服务

打开 [Anthropic 支持地区政策](https://www.anthropic.com/legal/supported-regions)。向下找到列表，按 `⌘F` 搜索所在地的英文名。团队还要核对公司的注册地、总部及控股或控制关系。个人出差时也要按实际所在地判断。

![在 Anthropic 支持地区政策页找到生效日期和版本记录](docs/assets/regions.png)

*图 01　[支持地区政策](https://www.anthropic.com/legal/supported-regions) · 左下看生效日期，右下看历史版本，地区名单在正文。*

截至本次核对，中国大陆未列在支持名单中。政策也覆盖通过云平台或授权经销商提供的 Claude 模型。换一台远程电脑不会改变使用资格。条件不符时，请停在注册或付费之前，仍可[下载本地练习](#lab)，用编辑器手动完成，不需要账号。

> **有关「不封号」的说法**　没有哪种部署能保证账号永不受限。原文中关于设备打分、指定时区、支付卡段和固定养号天数的说法缺乏可验证的依据。这一版把官方条件、实际可测试的步骤和个人选型建议分开。

### 把第一笔费用弄清楚

| 要完成的事 | 点哪里 | 开始前看什么 |
| --- | --- | --- |
| 在网页写作、问答 | [登录 Claude](https://claude.ai/) | 有可用的聊天权限就可以先试，不用安装开发工具 |
| 个人改代码、文档 | [个人套餐](https://claude.com/pricing) | 看套餐是否包含 Claude Code，核对付款周期与本次应付总额 |
| 由公司统一提供账号 | [团队登录说明](https://code.claude.com/docs/zh-CN/authentication#set-up-team-authentication) | 确认分配了席位和工具权限，选对组织 |
| 按调用量付款 | [开发者 Console](https://platform.claude.com/) | 确认组织、余额和预算。个人聊天订阅与 API 分开计费 |

![Claude 价格页面的 Individual、Team & Enterprise、API 标签和套餐周期](docs/assets/plans.png)

*图 02　[官方价格页](https://claude.com/pricing) · 先切换上方的计费类别。个人套餐里的按月折算价，可能对应一整年预付。价格以实际结账页为准。*

若有网页访问资格，先登录，再在[新对话](https://claude.ai/new)里输入「把『我们稍后会通知你』改成一句更具体的通知。时间未知，别编一个时间」。看到答复后，再检查它有没有捏造日期。这只验证聊天入口，不能证明你已开通 Claude Code。

**过关标准**　你能说清楚这次使用的是哪个账号、哪个组织，以及费用记在哪里。不确定就先查[账单常见问题](https://support.claude.com/en/articles/8325618-paid-plan-billing-faqs)。

<a id="lab"></a>

## 02　拿到一份能动手的练习

我们要修的是短篇试读页《雨停之前》。读者点「查看改写」，地址末尾变成了 `#rewrite`，页面却看不到第二段文字。这个问题不需要服务器、数据库或任何密钥。

1. [在线打开有问题的页面](https://liaowu-alex.github.io/claude-stable-usage-guide/lab/start/)，点一下「查看改写」。先记下你看到的现象。
2. [下载练习包](https://liaowu-alex.github.io/claude-stable-usage-guide/lab/reader.zip)，双击解压。打开 `reader` 文件夹，只会看到一个 `index.html`。想先读代码可以看[原始文件](docs/lab/start/index.html)。
3. 双击本地 `index.html`，确认地址以 `file:` 开头。之后都刷新这个本地页面。改动不会自动出现在前面的在线示例里。
4. 留好压缩包，想重来时解压到新目录。只给工具打开 `reader`，不用让它读取整个「下载」文件夹。

![修复前，短篇下方只有查看改写按钮](docs/assets/before.png)

*图 03　[练习页实拍](https://liaowu-alex.github.io/claude-stable-usage-guide/lab/start/#rewrite) · 正常复现故障时，点击后仍只有一段原文。*

**过关标准**　能在本地稳定复现，并且知道要改哪一个文件。已装好 Claude Code 可以[直接开始修复](#fix)，没有账号也可以走同一节的手动路线。

<a id="setup"></a>

## 03　选一个入口安装和登录

习惯鼠标和图形界面，选 A。习惯在终端里工作，选 B。**两条路线任选一条**，最后都打开刚才的 `reader` 文件夹。

### A　用 VS Code 看着它改

1. [下载 VS Code](https://code.visualstudio.com/download)，打开应用。按 `⌘⇧X` 搜索 `Claude Code`，或在 [官方扩展页](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code) 点 **Install**。确认发布者为 Anthropic。扩展可以独立使用，无须另装终端版。

![扩展商店的 Claude Code for VS Code、Anthropic 发布者和绿色 Install 按钮](docs/assets/marketplace.png)

*图 04　[扩展商店](https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code) · Free 指扩展可以免费安装，模型用量按所选账户计算。*

2. 在「文件 → 打开文件夹」选 `reader`。点开 `index.html`，再点编辑器右上角的橙色图标。没看到入口就按 `⌘⇧P` 搜索 `Claude Code`，参考[打开侧栏的几种方式](https://code.claude.com/docs/zh-CN/vs-code-guide#other-ways-to-open-claude-code)。
3. 按[登录说明](https://code.claude.com/docs/zh-CN/vs-code#sign-in-and-check-usage)选订阅、Console 或组织指定入口，在浏览器核对账号并授权，回到编辑器。若已登录，先核对当前组织。
4. 点输入框底部的模式名，选择 **Manual** 手动审批。组织可能限制了可选模式，按团队规则操作。现在去[修按钮](#fix)。

![官方示例中间为文件，右侧为 Claude Code 面板，下方是输入区和权限模式](docs/assets/workspace.png)

*图 05　[Claude Code 扩展示例](https://code.claude.com/docs/zh-CN/vs-code-guide) · 看右下角输入区，图中显示 Auto。本练习先手动切到 Manual。*

### B　从 Mac 终端开始

1. 对照[系统要求](https://code.claude.com/docs/zh-CN/setup#system-requirements)。按 `⌘空格` 搜索「终端」，打开后先运行下面这一行。有版本号就跳到第 3 步。第一次用命令行可读[终端入门](https://code.claude.com/docs/zh-CN/terminal-guide)。

```bash
claude --version
```

2. 若从未安装，先在[官方安装页](https://code.claude.com/docs/zh-CN/quickstart#step-1-install-claude-code)核对地址。下面是官方原生安装命令，会下载并执行安装脚本。安装结束后**新开一个终端窗口**，再运行 `claude --version`。已有其他安装方式时先查[安装冲突](https://code.claude.com/docs/zh-CN/troubleshoot-install#check-for-conflicting-installations)，不要叠装。

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

![官方安装说明的不同系统标签和 macOS 命令](docs/assets/install.png)

*图 06　[官方快速入门](https://code.claude.com/docs/zh-CN/quickstart#step-1-install-claude-code) · Mac 用 macOS 那一行。Windows 用户请按官方页面的 PowerShell 或 CMD 分支操作。*

3. 在终端输入 `cd` 加一个空格，把 Finder 里的 `reader` 文件夹直接拖进终端，回车。依次执行下列命令。第一条的结尾应是 `/reader`，第二条应该列出 `index.html`。

```bash
pwd
ls
```

4. 在这个目录启动[手动审批模式](https://code.claude.com/docs/zh-CN/permission-modes#available-modes)。它会在多数修改前询问，仍要核对当前目录和操作内容。

```bash
claude --permission-mode default
```

5. 跟随[首次登录](https://code.claude.com/docs/zh-CN/authentication#log-in-to-claude-code)在浏览器授权，看到成功提示后回终端按回车。已有有效登录时可能跳过这一步。若出现 API 密钥选择，先确认本次要使用哪张账单。
6. 在 **Claude 的输入框**里输入 `/status` 看模型和账号。以 `/` 开头的[会话命令](https://code.claude.com/docs/zh-CN/commands)要在 Claude 里输入。`pwd` 和 `ls` 才是在普通终端里运行的命令。

**过关标准**　打开的是练习文件夹，Claude 能收到下一节的第一条消息。没有账号或不方便授权，也可以直接走手动路线。

<a id="fix"></a>

## 04　只改一行，再亲手验收

### 第一次只让它找原因

在编辑器的 Claude 面板或终端会话里发这段话。先看它有没有找到两个具体的标识符。[官方首次提问示例](https://code.claude.com/docs/zh-CN/quickstart#step-3-ask-your-first-question)

```text
只读 index.html，不要改文件，也不要运行命令。
我点「查看改写」，地址变了，页面却没有多出文字。
请指出链接指向哪里，改写段落实际叫什么，解释两者如何关联。
```

预期会定位到 `href="#rewrite"` 和 `id="revision"`。浏览器用井号后面的文字找对应元素。这里名字没对上，显示改写段落的 [CSS :target 规则](https://developer.mozilla.org/zh-CN/docs/Web/CSS/Reference/Selectors/:target) 就不会生效。

### 第二次给出最小修改范围

```text
只改「查看改写」链接的 href，让它指向现有的改写段落。
保留段落 id、收起链接、原文和样式。不要新增文件、安装依赖或提交代码。
完成后列出唯一变化的一行，等我手动验收。
```

在[编辑确认窗口](https://code.claude.com/docs/zh-CN/vs-code-guide#review-and-undo-edits)看文件名和红绿两行。下面就是本题的完整差异。只接受这一次修改。如果它还想重写 CSS 或新增脚本，选择拒绝，说明只允许改链接。

```diff
-  <a href="#rewrite">查看改写 ↓</a>
+  <a href="#revision">查看改写 ↓</a>
```

![VS Code 差异预览和右下角 Yes、No 的单次审批提示](docs/assets/review.png)

*图 07　[官方审批界面示例](https://code.claude.com/docs/zh-CN/vs-code-guide#review-and-undo-edits) · 图中示范的是 Python。你的文件应为 index.html。选择前保持预览打开，不要提前保存。*

**手动路线**　没有 Claude 账号时，用 VS Code 打开 `index.html`，搜索 `href="#rewrite"`，把这一处改成 `href="#revision"` 并保存。不要把示例里的加减号复制进文件。

### 最后做一次来回测试

1. 返回本地页面，刷新后点「查看改写」。地址末尾变成 `#revision`，出现第二段，开头为「末班车拐过街角」。
2. 点「收起改写」，第二段隐藏。再展开一次，确认按钮仍然有效。
3. 原文和标题应该与最初一致。比对[修好后的页面](https://liaowu-alex.github.io/claude-stable-usage-guide/lab/answer/#revision)或[答案源码](docs/lab/answer/index.html)。如果你看到的始终是旧页面，检查地址是否仍是在线示例，或打开了另一份副本。

![修好后原文下方出现带橙色边线的改写段落，并可收起](docs/assets/after.png)

*图 08　[修复结果实拍](https://liaowu-alex.github.io/claude-stable-usage-guide/lab/answer/#revision) · 新段落出现、按钮改成「收起改写」，原文仍在。*

**过关标准**　展开、收起、再展开都成功。能说清是哪一行解决了问题，才把同样的工作方式带到自己的项目里。

<a id="keep"></a>

## 05　看懂用量，留好下一次的起点

### 找到这次练习的账单

刚才做了两轮对话。趁项目还小，看一次消耗，以后才知道长任务多用了多少。

1. 终端版在会话里输入 `/usage`。先看使用的模型，再看 Session 的用量或套餐使用进度。扩展用户从[账户和用量](https://code.claude.com/docs/zh-CN/vs-code#sign-in-and-check-usage)进入。界面随版本和接入方式变化。
2. 订阅用户登录后到[个人用量页](https://claude.ai/settings/usage)核对剩余额度和重置时间，检查是否开启另外收费的用量。API 用户在 [Console](https://platform.claude.com/) 核对当前组织的 Usage 和 Billing。使用公司云平台时以公司账单为准。
3. 一次只试一项调整。例如下次把「看看整个仓库」改成「只读 index.html，找出按钮目标」，用同一模型、相似任务比较[输入和输出用量](https://code.claude.com/docs/zh-CN/costs#reduce-token-usage)。

![官方会话用量示例显示估算费用、耗时和分模型用量](docs/assets/usage.png)

*图 09　[官方用量示例](https://code.claude.com/docs/zh-CN/costs#track-your-costs) · 图中金额是文档示例。Estimated cost 是估算值，不能直接当成月订阅之外的扣款。*

### 遇到中断，先确认文件状态

假设 Claude 已经开始改文件，你的电脑突然断网。恢复连接后不用立刻重发原来的要求。先在编辑器里搜一次 `href="#revision"`，然后按下面三种情况处理。

- **已经改好**　按[页面验收](#fix)再做一次展开与收起，避免让它重复编辑。
- **还没修改**　在同一项目目录运行 [`claude --continue`](https://code.claude.com/docs/zh-CN/cli-reference)，核对恢复的确实是刚才的任务，再继续。如果原会话不可用，把下面四行交给新会话。
- **改到一半**　先把当前文件另存到练习目录之外，再对照[答案源码](docs/lab/answer/index.html)找多改或漏改的行。只想撤销本次试验时，重新解压练习包，不要覆盖真实项目。

### 给下一次会话留一张交接单

把下面四行保存在自己的项目笔记里。新开会话，把它交给另一个人读，也应该能复现问题。

```text
目标　让试读页可以展开和收起改写。
限制　只改 index.html 的查看链接，原文与排版保留。
已做　链接目标已改为 #revision，和现有段落 id 一致。
验收　桌面端展开、收起、再展开通过。手机端还需验证。
```

换到真实项目时，把长期适用的测试方法和改动边界放进 [CLAUDE.md](https://code.claude.com/docs/zh-CN/memory)，临时进展写在任务记录里。如果项目已有 Git 仓库，先用 [git status](https://git-scm.com/docs/git-status) 看文件列表，再用 [git diff](https://git-scm.com/docs/git-diff) 对照未暂存的改动。新文件内容不会自动出现在这份差异里，也要单独打开检查。确认没有凭证和用户数据后，再按团队流程备份。

**过关标准**　即使关掉聊天窗口，你仍能找到修改过的文件、验收方法和用量记录。

<a id="help"></a>

## 06　按现象排错和申诉

遇到错误，先抄下原文和发生时间。版本、账户权限、服务故障和付款分别检查，每次只改一个条件。

### 先判断要不要等

打开 [Claude 服务状态](https://status.claude.com/)，展开与你使用的服务对应的项目，核对异常时间。如果正在处理故障，先把已完成的文件保存好，等恢复后再试一条小请求。状态页全绿时仍可能有个人账号或配置问题。

![Claude 服务状态页的总状态和各模型可用性历史](docs/assets/service.png)

*图 10　[服务状态页](https://status.claude.com/) · 这是截图时的状态，判断当前故障请打开实时页面。*

| 看到的提示 | 先做哪一步 | 怎么判断恢复 |
| --- | --- | --- |
| `command not found` | 新开终端运行 `claude --version`，再看[安装路径](https://code.claude.com/docs/zh-CN/troubleshoot-install#verify-your-path) | 能打印版本号 |
| 反复登录、401 | 核对授权的是哪个账户，按[登录排查](https://code.claude.com/docs/zh-CN/troubleshoot-install#login-and-authentication)重新授权 | `/status` 显示预期账号，短问答成功 |
| 403 或模型不可选 | 核对[地区资格](https://www.anthropic.com/legal/supported-regions)、团队席位与[模型权限](https://code.claude.com/docs/zh-CN/errors#authentication-errors) | 管理员确认对应授权，允许的模型能响应 |
| 429 或用量上限 | 读清提示里的恢复时间或请求速率，查[限制说明](https://code.claude.com/docs/zh-CN/errors#usage-limits) | 等待指定窗口后重试一次 |
| 529、5xx | 先查[服务事件](https://status.claude.com/)，看[服务端错误说明](https://code.claude.com/docs/zh-CN/errors#server-errors) | 事件结束后同一个简短请求能完成 |
| 被拒付或账单不符 | 先到原购买渠道确认订单是否存在，再查[拒付说明](https://support.claude.com/en/articles/9402418-why-was-my-card-declined)或[账单帮助](https://support.claude.com/en/articles/8325618-paid-plan-billing-faqs) | 核对订单、金额和订阅状态，避免重复付款 |

如果程序可以启动但设置异常，在会话里运行 [`/doctor`](https://code.claude.com/docs/zh-CN/commands) 查看诊断结果。先读清修复项再决定是否应用。不要一上来清空配置目录，里面可能有自己的规则和项目记录。

### 如果页面明确说账号或组织被停用

1. 打开[官方警告与申诉页](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)。个人账号用受影响的账号登录，选择 **Submit an appeal**。组织受限时，按页面提示查找对应组织的 **Request a review**。普通登录故障走[帮助中心](https://support.claude.com/en/articles/9015913-how-to-get-support)。
2. 写下发生时间和时区、使用入口、收到的原始提示、能否复现。只提交与你实际经历相符的内容。截图先遮住无关的个人信息、令牌、付款资料和客户内容。
3. 记录工单编号，有补充就在同一条工单回复。申诉结果由服务方决定。需要保留已有对话时，先查看申诉页里的数据导出说明。

![官方申诉页面的 Submit an appeal 按钮和登录提示](docs/assets/appeals.png)

*图 11　[申诉入口](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals) · 表单需要登录。只在官方页面填写账户信息。*

```text
发生时间和时区　[按真实情况填写]
使用入口和版本　[网页、扩展或终端版本]
出现问题前的操作　[具体做了什么]
原始提示　[去掉敏感信息后粘贴]
已做的检查　[状态页结果、账号或团队权限核对结果]
希望协助确认　[一个明确问题]
```

**过关标准**　你已经确定下一步由谁处理，是在本机修复、等服务恢复、找管理员，还是联系官方支持。

<a id="routes"></a>

## 07　八种环境的上手步骤

如果刚才的练习在 Mac 上跑通了，可以先用 **03 本机**。只有当你遇到具体问题，再换其中一环。比如代码放在 Linux 服务器上，用 VS Code 编辑，模型调用由公司网关统一结算，这就是 04、06 和 08 一起用。

### 01 Docker 开发容器

同一份代码在你和同事的电脑上跑出不同结果，先把依赖固定下来。

1. 按 [VS Code 容器教程](https://code.visualstudio.com/docs/devcontainers/tutorial) 装好 Docker 和 Dev Containers 扩展。打开可信项目，将 [Claude Code 官方配置](https://code.claude.com/docs/zh-CN/devcontainer) 中的 `features` 合并到 `.devcontainer/devcontainer.json`。没有这个文件时，复制完整示例。
2. 按 `⌘⇧P`，首次选择 `Dev Containers: Reopen in Container`，已在容器中则选 `Dev Containers: Rebuild Container`。

![VS Code 远程菜单中的容器操作列表](docs/assets/container.png)

*图 12　[Dev Containers 菜单示例](https://code.visualstudio.com/docs/devcontainers/tutorial) · 已有项目配置时选重新打开，图中的 New Dev Container 用来新建环境。*

**验收**　在新终端运行 `claude --version` 和项目的测试命令。容器能直接改动挂载的项目文件，检查差异后再提交，别把宿主机密钥目录一起挂进去。

### 02 macOS 虚拟机

想知道新用户第一次安装你的 Mac 应用会遇到什么，可以用一套干净的系统复现。

1. 在 Apple 芯片 Mac 上打开 [Parallels 控制中心](https://kb.parallels.com/en/125561)，点右上角加号，继续到「免费系统（Free Systems）」，选择下载 macOS。
2. 在虚拟机内新建用户，按 [快速入门](https://code.claude.com/docs/zh-CN/quickstart) 安装工具，只复制练习项目。

**验收**　在虚拟机里运行 `sw_vers`，记下系统版本，再完整走一次安装。自动下载通常匹配宿主系统，测旧版前要先核对兼容性。

### 03 原生 Mac 终端

只想改一篇文档或修一个小问题，先用本机。

1. 按 [官方安装步骤](https://code.claude.com/docs/zh-CN/quickstart) 完成安装，打开项目目录，执行 `pwd` 核对路径。
2. 运行 `claude`，发出「只读 index.html，解释展开与收起分别触发什么，不要修改文件。」

**验收**　对照原文检查回答。若项目已用 Git 管理，在另一个终端运行 `git status --short`，与操作前比较，应当没有新增改动。

### 04 远程 Linux

构建耗时长，或测试必须在 Linux 上执行，可以让远端承担编译和测试。

1. 按 [Remote - SSH 教程](https://code.visualstudio.com/docs/remote/ssh) 连接获授权的主机。在 VS Code 命令面板选 `Remote-SSH: Connect to Host...`，打开远端项目目录。
2. 在远端窗口的新终端运行 `hostname` 和 `pwd`，确认主机、目录都对，再按 [Linux 安装说明](https://code.claude.com/docs/zh-CN/quickstart) 启动 Claude Code。

![VS Code 的远程主机选择框](docs/assets/remote.png)

*图 13　[Remote SSH 示例](https://code.visualstudio.com/docs/remote/ssh) · 在这里选择管理员提供的主机。图中的用户名和地址是示例。*

**验收**　在远端跑一条测试，核对报告生成位置。长任务交给项目的持续集成服务，别依赖笔记本一直连着。

### 05 用云平台接入模型

公司已经在 AWS 管理模型权限和预算，可以让本机调用 Amazon Bedrock。

1. 请管理员进入 [Bedrock 控制台](https://console.aws.amazon.com/bedrock/)，打开「Model catalog」，确认模型访问权限、可用区域和用途登记。
2. 按 [Bedrock 登录向导](https://code.claude.com/docs/zh-CN/amazon-bedrock) 选择第三方平台和 Amazon Bedrock，使用公司批准的 AWS 身份。已登录其他方式时，先确认是否要更改当前用户配置。需要时在会话中完整输入 `/setup-bedrock` 打开向导。

**验收**　向导能列出批准的模型，并且简短问题能得到回复。模型调用计入云账户，构建仍在运行终端的机器上。

### 06 在 VS Code 里看改动

1. 用 [Anthropic 官方扩展](https://code.claude.com/docs/zh-CN/vs-code) 时，从命令面板打开 `Claude Code`，按提示登录，再打开一个练习文件。
2. 如果你已用 Copilot，先看 [VS Code 的会话和模型说明](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_claude)。在 Copilot 会话中选 Claude 模型，仍由 Copilot 管理会话。要使用 Claude Agent SDK，打开新聊天，在 Session Target 选择 Claude，再在模型列表里选 Copilot 提供的模型。入口可用性取决于版本和组织策略。查看模型所属的提供方，确认用量记在哪个账户。

**验收**　让它只改一行标题，打开差异视图。确认文件名、旧标题和新标题，练习一次接受或拒绝。

### 07 远程 Mac

需要在另一台 Mac 上跑 Xcode 构建时，可以从笔记本连过去。

1. 在同一可信网络的目标 Mac 上，按 [Apple 的共享说明](https://support.apple.com/zh-cn/guide/mac-help/mh11848/mac) 打开「系统设置 → 通用 → 共享 → 屏幕共享」，只允许指定用户。
2. 在笔记本打开「屏幕共享」，点 [新建连接](https://support.apple.com/zh-cn/guide/mac-help/mh14066/mac)，输入目标主机名。连上后，在远程桌面打开项目。

**验收**　在远端终端运行 `hostname` 和 `xcodebuild -version`，确认构建机和工具链。先跑一个测试，检查产物保存在远端哪个目录。

### 08 团队统一网关

团队需要按项目控制预算、限制可用模型时，先询问管理员是否已下发配置。

1. 按 [网关接入说明](https://code.claude.com/docs/zh-CN/llm-gateway-connect) 启动 `claude`，若出现组织登录页，使用公司账户登录。
2. 输入 `/status`，核对 `Anthropic base URL` 和认证方式。若仍显示个人登录，先找管理员确认，暂不发送公司资料。

**验收**　发一句「只回复 OK」，确认收到回复，再请管理员核对这次调用是否记到了正确项目。不要把凭证写进仓库。

<a id="comparison"></a>

## 08　八种方案横评

| 场景 | 优先解决的问题 | 额外代价 |
| --- | --- | --- |
| 01 容器 | 多人依赖不一致 | 构建镜像、维护配置 |
| 02 虚拟机 | 复现全新 macOS 安装 | 授权、内存和磁盘 |
| 03 本机 | 快速上手 | 自己管理依赖 |
| 04 远程 Linux | 构建占满本机 | 主机、网络和运维 |
| 05 云平台 | 统一模型权限和账单 | 云用量与权限审批 |
| 06 编辑器 | 逐行审阅差异 | 核对模型入口和额度 |
| 07 远程 Mac | 使用指定苹果工具链 | 硬件、维护和在线时间 |
| 08 网关 | 按团队管理调用 | 网关维护与用量核对 |

**两个例子**　两个人改同一个网站，只有一台机器测试失败，优先试 01，把运行时版本写进项目配置。做 iOS 应用，手边的笔记本装不了目标版本的 Xcode，优先找一台兼容的 Mac 用 07，租 Linux 服务器解决不了这个问题。

### 把环境成本算进来

先记一周真实数据。月现金支出包括订阅、另计的模型费用、主机、存储和流量。首年一次性购置的设备还要单独记录。比较方案时，把每月维护小时数乘以自己的小时成本，再加到现金支出上。订阅已包含的用量不要重复计费。

举个假设的例子。两条路线的模型费用相同。一台远程主机每月 15 美元，另有 3 美元存储和 1 小时维护。你的时间按每小时 20 美元计，这条路线每月多花的综合成本是 38 美元。每月能省下两小时等待才值得进一步试。先用同一份任务做对比，重试时间也要算进去。

**建议从一个小改动开始。** 能在本机把「查看改写」修好、说明原因、核对费用并保留结果，就有了一条可以继续用的工作流程。等具体瓶颈出现，再换对应的那一环。

---

截图采集于 2026 年 12 月 25 日。图 03、08 来自本教程自带的练习。其余图片截自图注所链的公开网页或官方界面示例，保留了操作相关区域。不同版本的界面、价格与可用服务可能变化。文中的示例账单与审批画面不代表个人实测消费。

[回到第一步](#access) · [作者主页](https://alex-build.top/) · [报告错误或补充步骤](https://github.com/liaowu-alex/claude-stable-usage-guide/issues)
