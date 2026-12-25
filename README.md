# Claude 稳定使用指南 · 八种方案逐步图解

**[打开完整网页版](https://liaowu-alex.github.io/claude-stable-usage-guide/) · [订阅与付款](#billing) · [网关排错与申诉](#help) · [八种方案横评](#comparison)**

本机开着 Docker，为什么桌面能打开，Claude 却连不上？Mac 合上盖子，远端任务到底还在不在跑？下面八条路线各自独立。选一条，从第一步做到「检查结果」即可。

[01 GoldCage](#goldcage) · [02 Parallels](#parallels) · [03 本机与静态 IP](#native) · [04 VPS + Orca](#orca)

[05 ZenMux](#zenmux) · [06 VS Code + Copilot](#copilot) · [07 Mac mini + KVM](#macmini) · [08 自建网关与家宽](#hybrid)

> 在中国大陆阅读时，先看 [Anthropic 支持地区](https://www.anthropic.com/legal/supported-regions)。中国大陆不在名单内，远程主机、网络出口和付款地点不能改变使用资格。操作以本人获授权的设备、网络和服务为前提。截图来自公开项目和厂商文档，图下附原页。

[Alex](https://alex-build.top/) · 2026 年 12 月 25 日更新 · 以 Mac 为例 · [延伸阅读，SagaSu 的选型文章](https://x.com/sujingshen/status/2127646690446569646)

<a id="goldcage"></a>

## 01　GoldCage 双容器，按需调用 Mac 算力

**你想把 Claude 的工作桌面和日常 Mac 分开，又想用 Mac 编译项目。** 先搭出独立桌面。能在里面工作，就可以停在第四步。只有需要调用 Mac 工具时才开 SSH。

浏览器 → 本机 `127.0.0.1:3000` → `desktop` 容器里的 Linux 桌面。它和 `net` 共用网络，后者用 sing-box 接到你已有的代理。两个容器各管一件事，排错时也要分开看。

### 第一步　在 Mac 上准备 Docker 和项目文件

1. 从 [Docker Desktop for Mac](https://docs.docker.com/desktop/setup/install/mac-install/) 下载适合自己芯片的版本。打开 Docker，等引擎进入运行状态。项目建议主机有 16 GB 内存、15 GB 可用磁盘，先给 Docker 留出约 8 GB 内存。
2. 打开 [GoldCage 项目](https://github.com/jidouqie/goldcage)，先看[许可](https://github.com/jidouqie/goldcage/blob/main/LICENSE)和[容器定义](https://github.com/jidouqie/goldcage/blob/main/compose.yaml)。这是第三方 Linux 桌面，使用非商业许可。需要商业使用时先确认授权。
3. 在 **Mac 终端**运行下面几行。已有配置的读者不要覆盖自己的文件。本文对照的是 [8afb9f0 版](https://github.com/jidouqie/goldcage/tree/8afb9f0be5236e43caec82423930ef809fff234c)。

```bash
git clone https://github.com/jidouqie/goldcage.git
cd goldcage
cp -n .env.example .env
cp -n proxy/sing-box.json.example proxy/sing-box.json
ls -a
```

![GoldCage 的项目树，根目录是 Compose 和环境文件，proxy 子目录是网络配置](docs/assets/gold-files.png)

*图 1.1　[项目文件清单](https://github.com/jidouqie/goldcage#目录结构) · 先找到 compose.yaml 和 proxy 两处。Finder 默认隐藏点号开头的文件，可以按 Command + Shift + 句号。*

### 第二步　把构建端口和桌面端口填对

打开已有网络客户端的端口设置，找 **HTTP** 和 **SOCKS5**。如果显示 Mixed Port，两个地方就用同一个端口。没有可用代理时先停在这里，GoldCage 不提供上游网络服务。

1. 在 Mac 的文本编辑器里打开 [proxy/sing-box.json](https://github.com/jidouqie/goldcage/blob/main/proxy/sing-box.json.example)。在 `outbounds` 第一项，把 `server_port` 改成 **SOCKS5** 端口，填数字。客户端在这台 Mac 上时，保留 `host.docker.internal`。
2. 打开根目录的 [.env](https://github.com/jidouqie/goldcage/blob/main/.env.example)。修改已有的 `PROXY_URL` 和 `BOX_HOSTNAME` 两行。下面假设 HTTP 端口是 7890。机器名称用你能认出的项目名。
3. 如需共享代码，先在 Mac 建好项目文件夹，只填写 `CODE_DIR` 的绝对路径。其他目录留空。容器可以改写挂载的文件，请先提交或备份项目。

```text
PROXY_URL=http://host.docker.internal:7890
BOX_HOSTNAME=studio-dev
```

![网络模板中代理服务器地址和 server_port 的位置](docs/assets/gold-port.png)

*图 1.2　[GoldCage 代理配置](https://github.com/jidouqie/goldcage#2-配置代理必做) · 图中 7890 只是示例。若 HTTP 为 7890、SOCKS5 为 7891，这张图填 7891，.env 里填 7890。*

### 第三步　检查配置，再构建并启动两个容器

留在 Mac 的 `goldcage` 目录。先做 [Compose 配置检查](https://docs.docker.com/reference/cli/docker/compose/config/)，这一步不会启动桌面。

```bash
docker compose config -q && docker compose config --services
```

看到 `net` 和 `desktop` 两个服务名再继续。下方卷名与默认 `DATA_VOLUME=desktop_config` 配套。如果你改过卷名，创建时也要改成相同的值。

```bash
docker volume create desktop_config
docker compose build && docker compose up -d
docker compose ps
```

![上游手动部署使用的建卷、构建、后台启动三条命令](docs/assets/gold-build.png)

*图 1.3　[手动部署顺序](https://github.com/jidouqie/goldcage#3-构建并启动) · 第一次会下载镜像。构建阶段下载失败，检查 Docker 自身的网络与 HTTP 代理。用默认模板和上面的主机名在 Docker Compose v2.37.1 检查，服务名为 net 和 desktop。启动情况以你机器上的 ps 为准。*

### 第四步　打开桌面，再从里面检查网络

1. 在这台 Mac 的 Chrome 或 Edge 地址栏输入 `http://127.0.0.1:3000`。如果改过 `DESKTOP_PORT`，用新端口。看到 Linux 桌面后，在**桌面内的终端**执行 `box-check`。
2. 在桌面内打开浏览器和 [Claude 服务状态页](https://status.claude.com/)。若页面打不开，回到 Mac 运行下面的命令，先看 `net` 的日志，再查 SOCKS5 端口。若连桌面都没有，先看 `docker compose ps` 及 `desktop` 的日志。
3. 确认应用来源、权限和账号资格后再登录。在桌面里新建一个无敏感信息的文件，在 Mac 上执行 `docker compose restart desktop`，重开后核对文件是否保留。不要把含有登录数据的卷发给别人。

```bash
docker compose logs --tail=50 net
docker compose logs --tail=50 desktop
```

![项目指定从本机浏览器打开回环地址的说明](docs/assets/gold-open.png)

*图 1.4　[浏览器入口](https://github.com/jidouqie/goldcage#3-构建并启动) · 在本机打开这个地址，无需对公网开放 3000。只想隔开桌面的读者到这里就完成了。*

### 第五步　可选，把编译交回 Mac

**开通前先决定权限。** 容器获得 SSH 后，可以用所授权的 Mac 用户执行命令。建议用单独的普通用户，一开始不接钥匙串。上游脚本还会配置 shell、工具与全局规则，先读 [box-hostrun-setup 脚本](https://github.com/jidouqie/goldcage/blob/main/desktop/root/usr/local/bin/box-hostrun-setup)。

1. 在 Mac 打开[系统设置 → 通用 → 共享 → 远程登录](https://support.apple.com/zh-cn/guide/mac-help/mchlp1066/mac)，只允许指定用户。先核对第二步共享的项目路径及该用户的读写权限。
2. 回到**容器桌面的终端**，把下面的 `macuser` 换成宿主机的短用户名。第一次会显示 SSH 公钥。核对后，只把这一条公钥加到 Mac 目标用户的 `~/.ssh/authorized_keys`，再运行同一条命令。

```bash
box-hostrun-setup --host-user macuser --keychain off
```

3. 仍在容器里执行以下命令。如果 `CODE_DIR` 未设置，先补上真实路径，在 Mac 重新运行 `docker compose up -d` 并检查挂载。

```bash
cd /workspace/code
hostrun pwd
hostrun uname -s
```

![容器内配置 hostrun 时宿主机用户名参数的位置](docs/assets/gold-hostrun.png)

*图 1.5　[可选的 SSH 对接](https://github.com/jidouqie/goldcage#可选进阶对接宿主机满血性能hostrun) · 先用只读命令验证目录和操作系统，再运行实际构建。*

**检查结果**　桌面能重开，文件仍在。启用 hostrun 后，`pwd` 应对应 Mac 上的项目目录，`uname -s` 应返回 `Darwin`。结束使用可在 Mac 执行 `docker compose stop`。不再需要宿主执行时，单独撤销对应公钥。

<a id="parallels"></a>

## 02　Parallels 里用 macOS，hostrun 把任务送回真机

**如果需要 macOS 应用，又不想在虚拟机里装两份编译环境，选这一条。** 下面以 Apple 芯片 Mac 为例。项目文件在真机，虚拟机读写共享目录，编译由真机完成。共享文件与 SSH 都会缩小隔离范围。

### 第一步　新建一台能正常关机、开机的 macOS 虚拟机

安装 [Parallels Desktop](https://www.parallels.com/products/desktop/)。点菜单栏图标 → Control Center → 右上角 **+** → Continue。在 Free Systems 一行选 **Download macOS**，点 Download。完成安装，建立虚拟机自己的用户。在里面打开「关于本机」，确认需要的软件和系统版本兼容。不同版本的快照支持有差异，先做好独立的代码备份。

![Parallels 新建窗口，下方 Free Systems 中选 Download macOS](docs/assets/pd-new.png)

*图 2.1　[Parallels 安装说明](https://kb.parallels.com/en/125561) · 看窗口下方的苹果图标。自动安装通常下载和宿主机相同的 macOS 版本。*

### 第二步　让两个系统指向同一份代码

1. 以下用 `macuser` 表示真机普通用户。用这个用户在**真机**运行下方命令。若项目已在其他位置，用真实路径替换后面的示例。
2. 在 Parallels 的虚拟机配置里检查 Sharing 和 Network。使用共享网络。优先只共享 `code` 文件夹，在虚拟机 Finder 里确认挂载名。若系统只支持主目录共享，先评估暴露范围，建议改用专门的开发用户。
3. 在真机按 [Apple 远程登录说明](https://support.apple.com/zh-cn/guide/mac-help/mchlp1066/mac) 开启远程登录，只允许该用户。

```bash
mkdir -p "$HOME/code"
cd "$HOME/code"
git clone https://github.com/jidouqie/claude-vm-hostrun.git
pwd
```

![上游项目的虚拟机与物理机共享路径示意图](docs/assets/vm-share.png)

*图 2.2　[共享原理](https://github.com/jidouqie/claude-vm-hostrun) · 图中 Home 表示共享整个主目录。下面改用只共享 code 的示例。两个系统看到的路径不同，但改到的是同一个文件。*

### 第三步　在虚拟机完成 SSH 授权

在**虚拟机终端**执行 `ls "/Volumes/My Shared Files"`。看到 `code` 才用下面这组路径。若显示 `Home`，把第一行改为 `SHARE="/Volumes/My Shared Files/Home/code"`。把两处 `macuser` 换成上一步确认的用户名。先读 [997986d 版配置脚本](https://github.com/jidouqie/claude-vm-hostrun/blob/997986de8b9deec9d7bc04dda677c96ba04ad41c/scripts/setup-vm.sh)，它会写入 SSH 配置和工具规则。

```bash
SHARE="/Volumes/My Shared Files/code"
REPO="$SHARE/claude-vm-hostrun"
bash "$REPO/scripts/setup-vm.sh" --vm-name studio-vm \
  --host-user macuser --share '' --map "$SHARE=/Users/macuser/code" \
  --keychain off
```

首次运行可能停在公钥授权。核对生成的公钥和目标用户，在真机按提示添加该公钥，再回到同一个虚拟机终端重跑这组命令。看到连接失败，先查共享网络与远程登录。若脚本提示目录权限不足，先核对共享目录的所有者和组权限，再参照[权限说明](https://github.com/jidouqie/claude-vm-hostrun#共享目录的文件权限)处理。

![上游快速开始中首次执行 setup-vm 后需要安装公钥并重跑](docs/assets/vm-setup.png)

*图 2.3　[项目快速开始](https://github.com/jidouqie/claude-vm-hostrun#快速开始新虚拟机) · 图里用的是共享主目录的默认路径。共享单个文件夹时保留正文里的 --map。*

### 第四步　查清楚命令到底在哪台机器上执行

仍在虚拟机里运行下面的命令。这里两边都是 macOS，用目录和主机名区分。`verify.sh` 会在共享区创建临时测试文件。确认目录映射无误后，才让 Claude 在这个项目里调用你已经检查过的构建命令。

```bash
cd "$SHARE"
pwd
hostname
hostrun pwd
hostrun hostname
bash "$REPO/scripts/verify.sh"
```

![hostrun 用法示例，前缀决定构建在哪台机器上执行](docs/assets/vm-task.png)

*图 2.4　[hostrun 用法](https://github.com/jidouqie/claude-vm-hostrun#hostrun-用法) · 项目本来用 npm 构建时，在已信任的项目目录里执行 hostrun npm run build。其他项目按自己的构建方式来。*

**检查结果**　第一条路径在 `/Volumes/` 下，第二条指向真机的 `/Users/…/code`。虚拟机更新或恢复后找不到文件，先检查挂载，再按[恢复说明](https://github.com/jidouqie/claude-vm-hostrun/blob/main/NEW-VM.md)重新检查。虚拟机回滚不会恢复真机上被修改的代码。

<a id="native"></a>

## 03　本机环境清理与独享静态 IP

**Mac 直接运行应用时，最常见的困惑是浏览器能用，终端却接了另一个网关。** 原文把这里叫作「精细养号」。能实际查证的是浏览器资料、网络路径、凭据来源和账单。没有可核验的固定等待天数或聊天次数。

### 第一步　分开浏览器资料，找出旧配置

在 Safari 中打开 **设置 → 描述文件**，新建工作描述文件，选一个和日常窗口不同的颜色。在该窗口核对当前账号。然后在 Mac 终端运行下面的命令，只显示已设置的变量名。在 Claude Code 输入 `/status`，核对当前组织和认证来源。

```bash
env | cut -d= -f1 | grep -Ei '^(all_proxy|https?_proxy|no_proxy|anthropic_base_url|anthropic_auth_token|anthropic_api_key)$'
```

如果看到意外的网关，先备份你自己的终端配置，查清哪条配置在启动时生效。暂时退出旧账号，用本人账号重新授权。不要整目录删除 `~/.claude` 或批量清空钥匙串。

![苹果官方示例中的 Safari 不同描述文件](docs/assets/safari.png)

*图 3.1　[Apple 浏览器描述文件](https://support.apple.com/zh-cn/105100) · 浏览器能分开 Cookie 和历史记录。终端还需单独查[环境变量](https://code.claude.com/docs/en/network-config)。*

### 第二步　判断是否真的需要额外买静态地址

有固定办公出口且符合业务要求时，跳过购买。需要为自己的系统配置固定来源地址时，在 [Webshare 静态产品页](https://www.webshare.io/static-residential-proxy)看 **Static Residential**，再核对共享级别。

- **Private** 仍可能和其他客户共用。只有 **Dedicated** 标为独享。静态 ISP 地址与放在民宅的实体机器也不同。
- 点开[独享套餐](https://www.webshare.io/dedicated-static-residential-proxy)，看最低购买数量、可用流量、自动换址和本期总额。每 IP 折算价乘以数量之后，才接近实际账单。确认有固定出口的需要再下单。

![Webshare 的 Private 和 Dedicated 两种共享范围](docs/assets/static-buy.png)

*图 3.2　[厂商对共享级别的定义](https://help.webshare.io/en/articles/8625115-what-types-of-static-residential-proxies-do-you-have) · 看两处 Sharing。需要单人独享时选 Dedicated。*

### 第三步　把自己的代理资料填到本地客户端

以 Mac 上已有的 Clash Party 配置为例。先导出当前配置作备份。从服务商的[控制台](https://dashboard.webshare.io/)进入 Proxy List，选择 HTTP，记下主机、端口和本人连接资料。打开 [one-exit 覆写模板](https://github.com/wquguru/one-exit/blob/main/clash-party/override.yaml)，先读它会改动哪些域名的路由，确认都适用再导入。

在客户端点「覆写」→ 导入，选择核对过的模板。在 `Residential` 项下改下面四个占位值。端口应是实际数字。只在本机保存，关联到正在使用的配置，重启内核。模板还依赖已有的上游分组，如果 `Dialer-Res` 是空的，恢复之前的配置并检查分组。重新从 URL 更新可能覆盖自己填的值。

![one-exit 模板中 server、port、username、password 四个字段](docs/assets/one-fields.png)

*图 3.3　[项目字段对照](https://github.com/wquguru/one-exit#住宅-http-代理) · 这里填服务商端口。下一步使用本地客户端监听端口，两者通常不同。*

### 第四步　分别检查浏览器和命令行

先查客户端的本地 HTTP 或混合端口。假设为 7890，在 Mac 运行下面第一行，再在工作浏览器里打开[同一地址](https://ipv4.webshare.io/)。对照你自己配置的路由预期，避免把检测结果发到公开群。如果工具需要 HTTP 代理，可以在已核对、没有旧代理变量冲突的终端中使用第二行，只影响本次进程。

```bash
curl -fsS --max-time 10 -x http://127.0.0.1:7890 https://ipv4.webshare.io/
HTTPS_PROXY=http://127.0.0.1:7890 claude
```

![one-exit 的检查命令与本地 HTTP 代理地址](docs/assets/one-test.png)

*图 3.4　[网络检查示例](https://github.com/wquguru/one-exit#核对) · 地址对应检测站这一条请求。再到客户端的连接记录确认具体应用适用了哪条规则。*

**检查结果**　能解释浏览器、终端各自走哪条网络，`/status` 显示预期的服务。Claude Code 读取代理变量有[优先顺序](https://code.claude.com/docs/en/network-config#proxy-configuration)，只支持 SOCKS 的端口不适合直接填进 HTTP 变量。访问异常就先关掉新增覆写，恢复备份。

<a id="orca"></a>

## 04　海外 VPS + Orca + Tailscale

**Mac 合上以后，谁在执行命令？** 把仓库和工具放在自己管理的 Linux VPS，Mac 只显示工作区。Tailscale 把两端连成私网，Orca 负责终端、文件和浏览器。远端工作区仍在测试阶段，先用非关键项目确认能断开重连。

![Orca 文档列出本机和服务端各自负责的操作](docs/assets/orca-topology.png)

*图 4.1　[Orca 运行位置](https://orca.dev/docs/remote-servers#what-runs-where) · 看服务器端的仓库和进程。远程打开的项目与本机目录相互独立。*

### 第一步　准备一台可登录的 Ubuntu 服务器

已有可用服务器就直接登录。新建时以 DigitalOcean 为例，打开[创建 Droplet 说明](https://docs.digitalocean.com/products/droplets/how-to/create/)，在项目里点 **Create → Droplets**，选 Ubuntu LTS。只用命令行和同时跑浏览器、编译的开销差别很大。原稿以 8 GB 内存估算浏览器工作区，具体看项目内存峰值。选 **Authentication → SSH Keys**，添加自己的公钥。按[防火墙说明](https://docs.digitalocean.com/products/networking/firewalls/how-to/create/)把管理入口限定给可信来源，并留好云控制台恢复通道。

![DigitalOcean 的操作系统选择](docs/assets/chooseos.png)

*图 4.2　[创建主机](https://docs.digitalocean.com/products/droplets/how-to/create/) · 下方命令按 Ubuntu 或 Debian 系列编写。*

![DigitalOcean 的主机规格与价格](docs/assets/vmtypes.png)

*图 4.3　[主机计费](https://docs.digitalocean.com/products/droplets/details/pricing/) · 比较同档内存、磁盘和包含的流量。*

核对主机、额外磁盘、备份和流量费用，再确认创建。关机后实例仍可能计费。按[OpenSSH 连接说明](https://docs.digitalocean.com/products/droplets/how-to/connect-with-ssh/openssh/)登录。以下命令用有 sudo 权限的普通开发用户运行，只在安装系统软件时使用 sudo。先执行以下命令，记下机器名和架构。

```bash
hostname
dpkg --print-architecture
sudo apt update
sudo apt install curl git xvfb
```

`amd64` 和 `arm64` 对应不同安装包。用普通用户运行 Orca，避免让开发进程获得整机管理员权限。

### 第二步　让两台设备加入同一个 Tailscale 私网

笔记本从 [macOS 安装指引](https://tailscale.com/docs/install/mac)安装并登录 Tailscale。回到 VPS，按 [Linux 官方安装说明](https://tailscale.com/docs/install/linux#mainstream-distributions)执行下面的命令。先用 `less` 查看下载的脚本，按 `q` 退出。确认内容再执行下一个命令块。`sudo tailscale up` 会给出登录地址，自己在浏览器完成授权，选与笔记本一致的 tailnet。已经安装过的设备可从 `sudo tailscale up` 开始。

```bash
curl -fsSL https://tailscale.com/install.sh -o tailscale-install.sh && less tailscale-install.sh
```

确认脚本无误，继续在 VPS 上运行。

```bash
sh tailscale-install.sh
sudo tailscale up
tailscale status
tailscale ip -4
```

最后一行显示 VPS 的 Tailscale IPv4 地址。在笔记本的 Tailscale 菜单里找这台主机，确认已连接。如果安装了命令行工具，在笔记本运行 `tailscale ping 服务器的私网地址`，把中文替换成刚才显示的地址。看到 `pong` 再继续。收不到回应时先查两台设备所在的 tailnet 和访问规则。参见 [Tailscale 连接排查](https://tailscale.com/docs/reference/tailscale-cli#ping)。

![Tailscale 下载页的 macOS 和 Linux 平台选项](docs/assets/tailscale.png)

*图 4.4　[客户端下载](https://tailscale.com/download/mac) · Mac 与 VPS 用同一私网。在设备列表中找第一步记下的机器名。*

### 第三步　在笔记本装客户端，在 VPS 装完整 Linux 包

笔记本打开 [Orca 下载页](https://orca.dev/docs/install#download)，按芯片选择对应版本。VPS 使用 [Linux 完整包](https://orca.dev/docs/install#linux)。有个容易选错的地方，如需后面的远程浏览器，就选 `.deb`。官方的 [server-only 压缩包](https://orca.dev/docs/remote-servers#install-only-the-server-on-linux)只提供运行服务所需的组件，缺少浏览器面板。

![在 Orca 官方安装页找到 Mac 和 Linux 两组下载入口](docs/assets/orca-install.png)

*图 4.5　[官方完整包](https://orca.dev/docs/install#download) · 需要串流浏览器时，VPS 选完整 Linux 安装包。*

在 [GitHub Releases](https://github.com/stablyai/orca/releases/latest) 展开 Assets，复制与第 1 步架构匹配的 `orca-ide_版本号_amd64.deb` 或 `orca-ide_版本号_arm64.deb` 的链接。回到 VPS 的 Bash 终端，先把下载地址暂存到文本编辑器，然后在 VPS 终端执行下面整段命令。出现提示后粘贴暂存的官方下载地址，核对后按回车。

```bash
(
  read -r -p '粘贴官方 .deb 下载地址并回车 ' ORCA_DEB
  case "$ORCA_DEB" in
    https://github.com/stablyai/orca/releases/download/*.deb) ;;
    *) echo '请核对下载链接'; exit 1 ;;
  esac
  curl -fL "$ORCA_DEB" -o orca-ide.deb &&
    sudo apt install ./orca-ide.deb &&
    command -v orca-ide
)
```

最后应看到 `/usr/bin/orca-ide`。Linux 上的 `orca` 可能指向 GNOME 屏幕阅读器，详见[命令名说明](https://orca.dev/docs/install#the-cli-command-is-orca-ide)。

### 第四步　在 VPS 上启动 Orca，限定监听地址

先运行 `tailscale ip -4`，确认输出与第二步相同。再按 [Orca 的 Linux 启动说明](https://orca.dev/docs/remote-servers#alternative-orca-serve)执行以下命令。在私网的访问规则中只允许自己的客户端连接这个端口。只用 VPS 的 Tailscale 地址，不必向公网开放 Orca 端口。

```bash
TS_IP="$(tailscale ip -4)" && test -n "$TS_IP" &&
  orca-ide serve --port 6768 --bind "$TS_IP" --pairing-address "$TS_IP" --refuse-public
```

`--bind` 限定监听接口，`--pairing-address` 决定客户端收到的地址，`--refuse-public` 拒绝公网来源。看到监听地址和配对链接后保持这个窗口运行。配对链接能授予访问权限，只粘贴到自己的客户端，别贴进群聊、截图或工单。参见[访问权限与网络](https://orca.dev/docs/remote-servers#access-and-security)。

![Orca 官方文档解释 Linux 命令名与监听地址，复制命令请用正文中的私网写法](docs/assets/orca-linux-serve.png)

*图 4.6　[Linux 监听设置](https://orca.dev/docs/remote-servers#alternative-orca-serve) · 图中是通用示例。按上文限制监听范围，单独设置配对地址不能限制监听。*

### 第五步　在笔记本配对，再验证工作区

打开笔记本上的 Orca，依次点 Settings → Remote Orca Servers → Add server。在 Access link 粘贴上一步的链接，Name 可填 `dev-vps`，再点 Add server。若显示 Disconnected，点 Connect，等状态变为 Connected。下图是[官方配对示例](https://orca.dev/docs/remote-servers#2-add-the-server-on-your-laptop)，旧版字段名为 Pairing code，图中已遮挡凭证。

![Orca 官方客户端配对示例，右上角填入链接后点 Add Server](docs/assets/remote-server-add-client.png)

*图 4.7　[官方配对图](https://orca.dev/docs/remote-servers#2-add-the-server-on-your-laptop) · 旧版 Pairing code 对应新版 Access link。不要公开你的配对链接。*

选中刚添加的服务器，再打开服务器上的项目。新建终端运行 `hostname` 和 `pwd`。机器名应该与第一步相同，目录应指向远端项目。如果仍是笔记本的机器名，回到项目列表选服务器上的项目。添加服务器不会自动迁移已经打开的本地项目。参见[远端工作区](https://orca.dev/docs/remote-servers#use-the-remote-server)。

要使用 Claude Code，按 [Claude Code 安装和首次登录](https://code.claude.com/docs/en/quickstart)在服务器的开发用户下安装并完成本人授权。先在远程终端确认 `claude --version` 有输出，再运行 `claude`。也可在[项目终端的 Agent 列表](https://orca.dev/docs/agents/claude-code)选择 Claude Code。客户端登录状态不会自动带到 VPS。

### 第六步　需要预览远端网页时，选择 Server (streamed)

在笔记本的 Orca 中打开 Settings → Browser → Remote server workspaces，选择 Server (streamed)。回到配对的工作区，启动项目自己的开发服务器，**新开**浏览器标签页，填入项目终端显示的本地预览地址。看到网页后，修改一处本地开发页面的文案，保存并刷新，确认新文案出现即可。

![Orca 官方文档中 Remote workspaces 的浏览器渲染选项](docs/assets/orca-rendering.png)

*图 4.8　[浏览器设置](https://orca.dev/docs/browser/overview#remote-workspaces) · 切换之后要新开标签页。*

默认的 This device 由笔记本绘制网页。Server (streamed) 改为服务器绘制，再把画面传回笔记本。两种模式均使用远端工作区的网络。设置只影响新开的页面，旧标签不会自动迁移。详见[远端浏览器渲染说明](https://orca.dev/docs/browser/overview#remote-workspaces)。

### 第七步　让任务在退出 SSH 后继续运行

前台启动的命令随 SSH 断开可能退出。希望长期运行时，先等手头的任务结束，用 Ctrl+C 退出第四步的前台服务。下面的命令在 VPS 的普通用户下运行。第一次只预览安装内容。核对 ExecStart 中的地址和端口，确认只监听这台机器的私网 IP。

```bash
TS_IP="$(tailscale ip -4)" && test -n "$TS_IP" &&
  orca-ide serve service install --port 6768 --bind "$TS_IP" \
    --pairing-address "$TS_IP" --refuse-public --dry-run
```

确认后执行安装。若系统提示用户登出时服务会停止，在管理员允许的前提下为该用户启用 `loginctl enable-linger`。不要同时运行两个实例。

```bash
TS_IP="$(tailscale ip -4)" && test -n "$TS_IP" &&
  orca-ide serve service install --port 6768 --bind "$TS_IP" \
    --pairing-address "$TS_IP" --refuse-public
orca-ide serve service status
```

![Orca 后台服务的安装与状态检查](docs/assets/orca-service.png)

*图 4.9　[后台服务](https://orca.dev/docs/remote-servers#orca-serve-as-a-service) · 官方例子用了通用命令名。Linux 上用 orca-ide。*

服务日志没有配对链接是正常的。要新增自己的客户端，可在 VPS 上运行 `orca-ide pair --address "$TS_IP"`。详见[服务参数](https://github.com/stablyai/orca/blob/main/src/cli/server/serve-service.ts#L258-L276)与[重新配对](https://orca.dev/docs/remote-servers#pair-without-restarting-the-server)。

**检查结果**　在远端项目终端运行 `date && sleep 60 && date`。断开笔记本客户端并退出 SSH，等一分钟后重新连接同一个工作区。看到两个相隔约一分钟的时间戳，再交给它真正的长任务。

<a id="zenmux"></a>

## 05　用 ZenMux 给 Claude Code 单独设一个预算

适合想在终端里使用 Claude Code、允许把项目上下文发给第三方网关，且已经确认自己有权使用目标模型的人。操作完成后，你能核对它连到了哪里、调用了哪个模型，以及这次从哪笔钱扣费。

ZenMux 会处理发给模型的内容。开始前先核对[服务协议](https://zenmux.ai/docs/terms-of-service)和上游模型适用条件。公司项目还要确认团队允许使用该网关。只用自己在 ZenMux 创建的密钥，切勿提交个人 Claude 凭据或项目机密。

### 第一步　先查想用的模型能否接入

打开已筛选 [Anthropic Messages 的模型列表](https://zenmux.ai/models?sort=newest&supported_protocol=messages)，在搜索框输入你要用的 Claude 型号。点开对应模型，在 Model Protocol Compatibility 下找 Anthropic API Compatible 的勾选标记，记下模型名、输入单价和输出单价。模型没列出或不支持该协议时，先别充值。

![模型详情中红框处应打勾](docs/assets/zm-protocol.png)

*图 5.1　[官方示例](https://zenmux.ai/docs/zh/best-practices/claude-code.html#支持的模型) · 模型详情中红框处应打勾。*

[ZenMux 的协议筛选示例](https://zenmux.ai/docs/zh/best-practices/claude-code.html#支持的模型)

### 第二步　选一种付款方式，先核对余额

**少量使用可以选按量付费。** 登录 [Pay As You Go](https://zenmux.ai/platform/pay-as-you-go)，确认所在工作区，查看 Total Balance。账户已有足够余额可跳过充值。需要充值时点右上角 Top Up，选择金额，核对币种和付款渠道后再确认。官方[充值说明](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#手动充值)列出的最低金额是 5 美元，实际金额和可用支付方式以收银台为准。付款后回到同一页，确认余额到账。第一次测试可以先不开自动充值。

![Pay As You Go 页面左上显示总余额，右上是 Top Up](docs/assets/zm-balance.png)

*图 5.2　[官方示例](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#第一步-登录控制台) · Pay As You Go 页面左上显示总余额，右上是 Top Up。*

**已有订阅或想按月使用，可以走另一条分支。** 打开[订阅定价页](https://zenmux.ai/pricing/subscription)，点套餐卡片的 View，搜索目标型号。Free 只支持 Studio Chat。Starter 标价每月 20 美元，部分型号会轮换。看到 PAYG Only 表示只能按量调用。确认可用再点 Get Starter 等按钮付款。进入[订阅管理](https://zenmux.ai/platform/subscription)，查看 5 小时窗口和每周剩余额度，在这里生成订阅专用 Key。检查 [Extra Usage](https://zenmux.ai/docs/zh/guide/subscription.html#extra-usage-超额自动切换)，如果只想花月费，保持关闭。拿到订阅 Key 后直接进入第四步。

![订阅卡片的 View 按钮可以查看实际支持的模型](docs/assets/zm-sub.png)

*图 5.3　[官方示例](https://zenmux.ai/docs/zh/guide/subscription.html#第-2-步-—-点击卡片中的-view-按钮) · 订阅卡片的 View 按钮可以查看实际支持的模型。*

[套餐及配额说明](https://zenmux.ai/docs/zh/guide/subscription.html#套餐总览)

### 第三步　为按量付费的 Key 设置独立上限

回到 [Pay As You Go](https://zenmux.ai/platform/pay-as-you-go)。在 API Keys 一栏点右侧 **+ Create API Key**，用能辨认的名字，例如 `claude-code-personal`。创建后把密钥保存到自己的密码管理器里。

![API Keys 列表右上角的创建按钮，右侧还有 Details](docs/assets/zm-keys.png)

*图 5.4　[官方示例](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#创建和管理-api-key) · API Keys 列表右上角的创建按钮，右侧还有 Details。*

在该行点编辑图标，打开 **Enable Limits**。在 Credit Limit 填入你愿意为这把 Key 花的总额度，按页面单位填写。在 Supported Models 确认第一步的型号可用，检查 Key Status 为 Enabled，再点 Save。图中的 No limit 表示仍未设上限。Credit Threshold 只负责提醒。

![Edit Key 弹窗里的 Enable Limits、Credit Limit 和 Save](docs/assets/zm-limit.png)

*图 5.5　[官方示例](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#limits-限制配置) · Edit Key 弹窗里的 Enable Limits、Credit Limit 和 Save。*

[各项限额的区别](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#limits-限制配置)

### 第四步　安装并确认命令可用

打开 [Claude Code 官方快速入门](https://code.claude.com/docs/zh-CN/quickstart)，在安装一节选择操作系统对应的命令。Mac 已装 Homebrew 可以用 `brew install --cask claude-code`，Windows 已装 WinGet 可以用 `winget install Anthropic.ClaudeCode`。选一种即可。已有可用版本可以省去安装。

![官方快速入门提供原生安装、Homebrew 和 WinGet](docs/assets/zm-install.png)

*图 5.6　[官方示例](https://code.claude.com/docs/zh-CN/quickstart) · 官方快速入门提供原生安装、Homebrew 和 WinGet。*

重开终端，执行 `claude --version`。显示版本号后再继续。找不到命令就先按快速入门检查 PATH。

![检查 claude 命令是否可用](docs/assets/zm-version.png)

*图 5.7　[官方示例](https://code.claude.com/docs/zh-CN/quickstart) · 检查 claude 命令是否可用。*

### 第五步　在临时会话里接入网关

先在一个不含敏感资料的文件夹中打开终端。核对 [ZenMux 的 Claude Code 配置](https://zenmux.ai/docs/zh/best-practices/claude-code.html#配置原理说明)和 [Claude Code 的凭据类型](https://code.claude.com/docs/zh-CN/llm-gateway-connect)。这里用 `ANTHROPIC_AUTH_TOKEN` 接收 ZenMux 的 Key，网关地址填 `https://zenmux.ai/api/anthropic`。如果设备已有公司托管的网关设置，应按管理员配置使用。

![Claude Code 网关凭据对照表，ZenMux 使用第一行](docs/assets/zm-auth.png)

*图 5.8　[官方示例](https://code.claude.com/docs/zh-CN/llm-gateway-connect) · Claude Code 网关凭据对照表，ZenMux 使用第一行。*

**macOS、Linux 或 WSL** 可在终端粘贴以下整段命令。出现提示时再粘贴 Key 并回车。输入时不显示字符是正常现象。退出这次 Claude 会话后，临时设置随之结束。

```bash
bash -c '
  read -r -s -p "ZenMux API Key > " ZM_KEY
  printf "\n"
  test -n "$ZM_KEY" || exit 1
  unset ANTHROPIC_API_KEY
  export ANTHROPIC_BASE_URL="https://zenmux.ai/api/anthropic"
  export ANTHROPIC_AUTH_TOKEN="$ZM_KEY"
  unset ZM_KEY
  exec claude
'
```

### 第六步　核对地址，发一条消息，再查扣费

在 Claude Code 里输入 `/status`，对照下面两行。Auth token 应显示 `ANTHROPIC_AUTH_TOKEN`，Anthropic base URL 应为 `https://zenmux.ai/api/anthropic`。如果仍显示个人账号登录或其他网关，先退出并检查启动窗口。不要把 Key 打印出来排查。

![ZenMux 官方文档中的两项状态检查](docs/assets/zm-status.png)

*图 5.9　[官方示例](https://zenmux.ai/docs/zh/best-practices/claude-code.html#步骤-3-验证连接状态) · ZenMux 官方文档中的两项状态检查。*

关闭状态页，输入 `/model` 选第一步核对过的型号。发一句“只回复数字 12，不调用工具，不读取或修改文件”。收到回复后，按量用户到 [API Keys](https://zenmux.ai/platform/pay-as-you-go) 点对应行的 Details，核对最新一条请求的时间、实际模型与费用。订阅用户到[订阅管理](https://zenmux.ai/platform/subscription)看用量变化。短请求也可能计费。

![订阅管理中分别查看当前 5 小时和本周用量](docs/assets/zm-windows.png)

*图 5.10　[官方示例](https://zenmux.ai/docs/zh/guide/subscription.html#第-3-步-管理订阅并获取-api-key) · 订阅管理中分别查看当前 5 小时和本周用量。*

只看到地址还不足以确认成功。若请求失败，身份错误先检查 Key 是否启用和计费类型，模型不可用先查套餐或 Key 的模型范围，额度不足则查窗口和余额。先查[连接验证方法](https://zenmux.ai/docs/zh/best-practices/claude-code.html#步骤-3-验证连接状态)，避免重复充值。

**检查结果**　发出一条请求后，模型、Key 和实际扣费记录能对上。

<a id="copilot"></a>

## 06　在 VS Code 里使用 Claude Agent，由 Copilot 计费

适合已经有 GitHub Copilot 订阅、想在编辑器中使用 Anthropic Claude Agent SDK 的人。全程只需登录有相应权限的 GitHub 账号，可省去安装 Claude Code CLI、Anthropic 扩展和填写 API Key 的步骤。以下配图来自 VS Code 官方公开示例。

### 第一步　安装桌面版，登录有 Copilot 权限的账号

从 [VS Code 官网](https://code.visualstudio.com/download)下载当前稳定版。Mac 将应用移入“应用程序”，Windows 运行下载的安装程序。已有 VS Code 可以直接更新。[1.109 版](https://code.visualstudio.com/updates/v1_109#_claude-agent-preview)首次预览这个入口，旧截图中的功能名和位置可能不同。

打开 VS Code，点标题栏 **Sign In**。也可以点左侧 Accounts → Sign in to use GitHub Copilot。选择 GitHub，在浏览器核对自己的账号并完成授权。返回编辑器，确认底部 Copilot 图标已启用。

![标题栏红框中的 Sign In](docs/assets/vs-signin.png)

*图 6.1　[官方示例](https://code.visualstudio.com/docs/setup/copilot/#_set-up-github-copilot) · 标题栏红框中的 Sign In。*

[官方登录步骤](https://code.visualstudio.com/docs/setup/copilot/#_set-up-github-copilot)

### 第二步　先确认能否手选 Claude，还有多少额度

点底部状态栏的 Copilot 图标，查看已登录账号的套餐、已用额度和重置时间。图中的 **47% used** 表示已用 47%。如果已经有团队席位，先向管理员确认 Claude 模型及 Claude Agent 都已开放。

![Copilot 的月度额度面板，月份和用量为官方示例](docs/assets/vs-usage.png)

*图 6.2　[官方示例](https://code.visualstudio.com/docs/agents/guides/optimize-usage#_monitor-your-usage) · Copilot 的月度额度面板，月份和用量为官方示例。*

[个人计费页](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing)列出的 Free 和 Student 只提供 Auto 自动选模。需要点名使用 Claude 时，先对照[账号支持的模型](https://docs.github.com/en/copilot/reference/ai-models/supported-models)确认权限。个人 Pro 标价每月 10 美元，含 1,000 点基础额度，另有浮动额度。当前文档列出的浮动额度为 500 点，可能调整。实际消耗取决于[模型和处理的 token](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing)。只打算使用套餐内额度时，确认个人额外用量预算为 0。

### 第三步　新建一个会话

用 File → Open Folder 选择一个自己信任且可发给模型的项目。点标题栏 **Open in Agents**，或在命令面板搜索 `Chat: Open Agents window`。在新窗口点 New，选择目标项目文件夹，第一次发送前先停在输入框。

![VS Code 顶部 Open in Agents 按钮](docs/assets/vs-open.png)

*图 6.3　[官方示例](https://code.visualstudio.com/docs/agents/quickstart#_2-build-the-app) · VS Code 顶部 Open in Agents 按钮。*

如果习惯右侧聊天栏，也可以打开 Chat，点右上的 **+** 新建会话。下一步以独立窗口为例，侧栏的布局略有不同。

![在编辑器的 Chat 侧栏新建对话](docs/assets/vs-new.png)

*图 6.4　[官方示例](https://code.visualstudio.com/docs/agents/quickstart#_2-build-the-app) · 在编辑器的 Chat 侧栏新建对话。*

[查看两种界面的打开方式](https://code.visualstudio.com/docs/agents/quickstart#_2-build-the-app)

### 第四步　先选 Claude Agent，再选模型

在输入框附近找到 **Session Target**。它常显示为当前选项 Copilot。点开这个菜单，选择下拉列表中的 **Claude**。如果你已经发过消息，先新建会话再切换。

![红框是会话目标入口，展开后要点第二行 Claude](docs/assets/vs-claude.png)

*图 6.5　[官方示例](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_select-a-harness) · 红框是会话目标入口，展开后要点第二行 Claude。*

[确认当前会话](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_identify-your-current-harness)。在编辑器里看聊天标题前缀，在 Agents 独立窗口里看输入框的提示文字，或悬停在左侧会话上。这里应显示 Claude。若仍是 Copilot，即便下一步选择 Claude 模型，也会继续由 Copilot 的执行框架处理任务。

菜单里完全找不到 Claude 时，先升级 VS Code，检查设置里的 `chat.agentHost.claudeAgent.enabled`。受组织管理的设备可能需要管理员允许，详见 [Claude 会话的启用条件](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_claude)。

### 第五步　选择由 Copilot 提供的 Claude 型号

点输入框旁的模型名。若同时出现 Anthropic 和 Copilot 两组，展开 **Copilot**，选择你有权使用的 Claude 型号。若只有一组，请确认当前模型来源为 Copilot。图中只示意分组的位置，型号会随账号和时间变化。

![模型菜单顶部标明 Copilot，下方列出可选的 Claude 型号](docs/assets/vs-group.png)

*图 6.6　[官方示例](https://code.visualstudio.com/docs/agent-customization/language-models#_change-the-model-for-chat) · 模型菜单顶部标明 Copilot，下方列出可选的 Claude 型号。*

如果已有自备 API Key，选择 Anthropic 组会使用对应的凭据和账单。每次切换模型提供方时都应重新核对，详见[官方计费说明](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_claude)和[模型选择器说明](https://code.visualstudio.com/docs/agent-customization/language-models#_change-the-model-for-chat)。

### 第六步　用一条只读问题核对本次消耗

在有公开 README 的项目里输入“只读 README.md，列出文档里写明的第一条启动命令并附小节名。没有就说未找到。不要执行命令或修改文件。”如需确认权限，仅允许本次读取这个文件。对照原文检查回答，并确认项目没有新增改动。

把鼠标停在回复上看这一轮的消耗，点输入框旁的上下文指示器可以查看会话累计用量。图中的 8% 指上下文占用，Session Cost 才是本次会话的费用。图中的 8% 指上下文占用，Session Cost 才是本次会话的费用。月度用量回到第二步的状态栏面板查看。短请求可能不足以让月度百分比产生明显变化。

![查看会话 token 和消耗的上下文入口](docs/assets/vs-context.png)

*图 6.7　[官方示例](https://code.visualstudio.com/docs/agents/guides/optimize-usage#_monitor-your-usage) · 查看会话 token 和消耗的上下文入口。*

[按单次回复、会话及整月核对额度](https://code.visualstudio.com/docs/agents/guides/optimize-usage#_monitor-your-usage)

**检查结果**　会话目标是 Claude，模型来源是 Copilot，能在同一账号看到会话和用量。

<a id="macmini"></a>

## 07　北美家宽里的 Mac mini，接入硬件 KVM

**重启后 Mac 停在登录界面，远程桌面软件没有启动，这时怎么进去？** KVM 通过 HDMI 看画面，通过 USB 操作键盘和鼠标。即使 Mac 的远程桌面没运行，也有机会看到开机画面。最好先在身边完成接线和异地测试，再寄送。家中停电、断网或硬件卡死仍可能需要现场人员。

### 第一步　把视频线和控制线分别接上

按 [GL.iNet Comet Pro（GL-RM10）接线手册](https://docs.gl-inet.com/kvm/en/user_guide/gl-rm10/quick_setup_guide/#connect-devices)准备 Mac mini、KVM、HDMI 线、USB 数据线、网线和电源。先给 KVM 单独供电。

1. Mac mini 的 **HDMI 输出** → KVM 的 **HD IN**。若要保留现场显示器，再把 KVM 的 HD OUT 接显示器。
2. KVM 的 USB 控制口 → Mac 的 USB 口。选支持数据传输的线。Mac 和 KVM 接到同一路由器，优先有线。原稿中的 Flint 2 可以用，已有合适的路由器也可以。
3. 需要防短时断电时，把光猫、路由器、KVM 和 Mac 一起计入 UPS 负载。寄放前和现场人员约定断网时如何恢复。

![Comet Pro 官方硬件图，视频输出应接 HD IN](docs/assets/kvm-hd.png)

*图 7.1　[HDMI 接线图](https://docs.gl-inet.com/kvm/en/user_guide/gl-rm10/quick_setup_guide/#connect-devices) · 原厂以电脑机箱示意。换成 Mac mini 时同样从电脑的视频输出接入 KVM。*

![Comet Pro 官方 USB 数据线连接图](docs/assets/kvm-usb.png)

*图 7.2　[USB 接线图](https://docs.gl-inet.com/kvm/en/user_guide/gl-rm10/quick_setup_guide/#connect-devices) · 有画面却不能动鼠标，优先查这根线和对应端口。*

### 第二步　在家里的局域网完成首次登录

用同一局域网内的另一台电脑，在地址栏输入 `glkvm.local`。打不开就从 Comet Pro 屏幕读取局域网地址，输入该地址。按提示设置独立管理员密码，登录后移动鼠标，在空白文稿里打几个字，确认视频和键盘都正常。此时先别把机器寄走。

![GLKVM 初次配置后出现的管理员登录画面](docs/assets/kvm-login.png)

*图 7.3　[本地登录](https://docs.gl-inet.com/kvm/en/user_guide/gl-rm10/quick_setup_guide/#local-access) · 这里输入 KVM 的管理密码。看到 Mac 的登录画面后，才使用 Mac 的账号。*

### 第三步　用 Tailscale 连接 KVM 本身

进入 KVM 控制台的 **Apps Center → Tailscale**，打开开关，点 **Bind Device**。登录自己的 Tailscale，确认加入正确的私网。控制端笔记本也加入同一私网。只向需要的管理设备授权，路由器无需把 KVM 管理页面映射到公网。

![Comet Pro 的 Apps Center 中的 Tailscale 开关和绑定按钮](docs/assets/kvm-ts.png)

*图 7.4　[GL.iNet 绑定步骤](https://docs.gl-inet.com/kvm/en/faq/remote_access_via_tailscale/) · 在 KVM 的控制台操作。这样即使 Mac 上的应用还没有启动，KVM 也能单独在线。*

### 第四步　在离开现场之前模拟一次异地操作

1. 打开 [Tailscale 设备列表](https://login.tailscale.com/admin/machines)，看控制端和 KVM 是否都在线，记下 **KVM 自己的私网地址**。
2. 让笔记本改连手机热点，保持 Tailscale 在线。在浏览器打开上一步的私网地址，重新登录 KVM。打开 Mac 的浏览器或 Claude Code，确认实际工作环境在 Mac mini 上。
3. 保存工作后重启一次 Mac mini，验证能不能在远端看到登录或解锁画面、操作键盘并重新进入桌面。测试失败就先解决供电、视频或 USB 问题。没有现场保障时，避免远程试断电。

![Tailscale Machines 中两台设备的地址和在线状态](docs/assets/kvm-panel.png)

*图 7.5　[原厂异地访问示例](https://docs.gl-inet.com/kvm/en/faq/remote_access_via_tailscale/) · 对照设备名找 KVM，图中地址属于厂商示例。*

**检查结果**　换网络之后还能看到并操作 Mac，正常重启后也能重新进入。租用托管硬件时另问清设备归属、谁能接触硬盘、上门响应和退租擦除方式。

<a id="hybrid"></a>

## 08　本机 Harness + 美西 VPS + 自有家宽出口

**想留在本机编辑代码，又需要自己控制请求经过哪里、日志留下什么。** 原稿描述的定制程序没有附可验证的源码。下面用 Caddy 和 Tailscale 搭一条可检查的 API 链路。这里的「脱敏」只处理自管日志，保留真实认证与客户端信息。个人订阅不用于多人共享。

本机 Claude Code → SSH 转发 → VPS 上只监听本机的 Caddy → 获授权的家宽出口 → Anthropic API。文件和工具在本机执行，发送给模型的内容仍会经过 VPS。VPS 能读到转发内容和 API 凭据，必须由你信任的人管理。没有合适的授权 API、专用 VPS 或家宽设备，不建议走这条。

### 第一步　让 VPS 和家宽设备建立可撤销的路由

以两台自己管理的 Linux 机器为例。按照[方案四](#orca)前两步把 Mac、VPS 和家里的常开主机加入同一个 Tailscale 私网。**在家里这台 Linux 主机上**按照 [Tailscale 的 Linux 说明](https://tailscale.com/docs/features/exit-nodes/configure?tab=linux)启用 IPv4、IPv6 转发，先核对防火墙默认禁止未授权转发。在使用 sysctl.d 的专用 Linux 节点上，先检查 `sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding`。若尚未开启，在 `/etc/sysctl.d/99-tailscale.conf` 里将 `net.ipv4.ip_forward` 和 `net.ipv6.conf.all.forwarding` 设为 `1`，运行 `sudo sysctl -p /etc/sysctl.d/99-tailscale.conf` 使设置生效，保留原值以便恢复。确认两项都返回 1 后再运行下面的命令。

```bash
sudo tailscale set --advertise-exit-node
```

到 [Machines](https://login.tailscale.com/admin/machines) 找到家里的机器 → **… → Edit exit node → Allow exit node routing → Save**。访问策略只允许指定的 VPS 使用这个出口。先确认云控制台能登录，保留一条恢复连接。

![Tailscale 官方文档中管理员批准出口设备的位置](docs/assets/exit-ok.png)

*图 8.1　[批准出口设备](https://tailscale.com/docs/features/exit-nodes/configure) · 在家里的设备上声明，再由管理员批准，最后由 VPS 主动选择。*

在**专用 VPS** 上按[使用出口设备](https://tailscale.com/docs/features/exit-nodes/use?tab=linux)操作。把下面的 `100.64.0.10` 换成家中设备的 Tailscale 地址。该操作会改变整台 VPS 的默认互联网路由，包含更新下载等其他流量。勿在共用服务器上直接照做。

```bash
sudo tailscale set --exit-node=100.64.0.10
tailscale status
```

用 [IP 检查页](https://ipv4.webshare.io/) 对照 VPS 和家中设备当前的 IPv4 地址。若管理连接受影响，从云控制台运行 `sudo tailscale set --exit-node=` 恢复原路由，再检查访问规则。

### 第二步　让网关只接受本机转发，保留 API 路径

在 VPS 按 [Caddy 官方安装页](https://caddyserver.com/docs/install)安装 Caddy 2。用普通用户在独立目录新建 `Caddyfile` 文件，粘贴以下配置，或[查看完整配置文件](https://github.com/liaowu-alex/claude-stable-usage-guide/blob/main/examples/Caddyfile)。下例用于独立的测试进程，已有 Caddy 实例时不要覆盖原配置或争用管理端口。

```caddy
{
    admin off
    log default {
        format filter {
            wrap json
            fields {
                request>headers delete
                request>uri delete
                resp_headers delete
            }
        }
    }
}

http://127.0.0.1:8787 {
    bind 127.0.0.1
    log {
        format filter {
            wrap json
            fields {
                request>headers delete
                request>uri delete
                resp_headers delete
            }
        }
    }
    handle /v1/* {
        reverse_proxy https://api.anthropic.com {
            header_up Host {upstream_hostport}
        }
    }
    handle {
        respond 404
    }
}
```

![Caddy 反向代理的 streaming 相关配置项](docs/assets/caddy-serve.png)

*图 8.2　[流式转发说明](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy#streaming) · Caddy 会及时转发事件流。先保留默认值，避免给流式响应增加整段缓冲。*

这里显式 [bind 到回环地址](https://caddyserver.com/docs/caddyfile/directives/bind)，公网无需开放 8787。用 [handle](https://caddyserver.com/docs/caddyfile/directives/handle) 保留 `/v1/` 前缀。上游固定为一个域名，不能让来访者任意指定转发目标。

### 第三步　用假标记先查日志，暂时不带真实 Key

在 VPS 的该目录先运行[配置校验](https://caddyserver.com/docs/command-line#caddy-validate)，通过后再启动。保留这个窗口。

```bash
caddy validate --config ./Caddyfile --adapter caddyfile &&
  caddy run --config ./Caddyfile --adapter caddyfile
```

另开一个 VPS 终端，使用下方路径。它会在本机返回 404，不会进入模型服务。核对只有 `127.0.0.1:8787` 监听，回到第一个窗口查访问日志。应能看见状态码，不能出现下面两个假标记。仍能看到标记时，先停下检查日志过滤和其他日志收集程序。

```bash
ss -ltn | grep ':8787'
curl -i -H 'x-api-key: TEST-HEADER-ONLY' 'http://127.0.0.1:8787/check?sample=TEST-QUERY-ONLY'
```

![Caddy 默认遮盖的几个敏感 HTTP 头名称](docs/assets/caddy-log.png)

*图 8.3　[日志过滤说明](https://caddyserver.com/docs/caddyfile/directives/log#filter) · 默认遮盖列表没有包含所有自定义头。因此示例删除请求头、URI 和响应头日志字段。还要核对运行日志、错误追踪及外部日志采集。*

### 第四步　从 Mac 连回网关，确认由自己的 API 项目计费

在 **Mac 终端**把 `dev` 与示例地址换成自己的 VPS 登录用户和 Tailscale 地址。先按 [OpenSSH 指引](https://man.openbsd.org/ssh#L)核对主机身份。保持这个窗口运行。

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18787:127.0.0.1:8787 dev@100.64.0.20
```

在 Mac **另一个终端**先执行 `curl -i http://127.0.0.1:18787/check`，确认 VPS 日志出现相应的 404。只有测试通过、信任这台服务器并设好 [Console 预算](https://platform.claude.com/)后，才在无敏感资料的目录启动下面的临时会话。密钥只在本机隐藏输入提示里填写。

```bash
bash -c '
  read -r -s -p "Anthropic API Key > " key
  printf "\n"
  test -n "$key" || exit 1
  unset ANTHROPIC_AUTH_TOKEN
  export ANTHROPIC_BASE_URL="http://127.0.0.1:18787"
  export ANTHROPIC_API_KEY="$key"
  unset key
  exec claude
'
```

![Claude Code 说明中的 API Key 和网关令牌两类认证方式](docs/assets/gateway.png)

*图 8.4　[网关凭据说明](https://code.claude.com/docs/zh-CN/llm-gateway-connect) · 这个例子由 Anthropic API 项目计费，使用 API Key。方案五使用的 ZenMux Key 不能混用。*

**检查结果**　在 `/status` 中核对地址、凭据来源。先发一个短请求，再用一条较长的回答验证能逐步返回并正常结束。到 Console 核对时间、模型和用量。结束后退出 Claude、关闭 SSH 转发和测试进程，按第一步恢复 VPS 路由。正式长期运行前还要做服务托管、日志抽查及断线恢复测试。

<a id="billing"></a>

## A　付款、续费与退款

### 付款前先核对服务范围

[地区政策](https://www.anthropic.com/legal/supported-regions)同时考虑使用者的实际所在地和组织条件。中国大陆目前不在支持名单中。购买 VPS、静态地址或第三方套餐之前，先核对自己所在地区和服务商条款。若不满足条件，先保留代码与文档，选当地可用且团队允许的服务。

![Anthropic 支持地区政策页的生效日期](docs/assets/regions.png)

*图 A.1　[地区政策原页](https://www.anthropic.com/legal/supported-regions) · 先看生效时间，再看正文地区列表和适用对象。*

### 确认费用由谁收取

| 费用是谁收的 | 到哪里核对 | 它买到了什么 |
| --- | --- | --- |
| Claude 网页订阅 | [Settings → Billing](https://claude.ai/settings/billing) | 该账号的订阅权益和周期 |
| iPhone 或 Android 内购 | [Apple 订阅](https://support.apple.com/zh-cn/118428)或[Google Play 订阅](https://play.google.com/store/account/subscriptions) | 对应商店的订单与续费安排 |
| 开发者 API | [Claude Console](https://platform.claude.com/) 的 Usage、Billing | 当前组织的 API 额度和消耗 |
| 团队网关或云平台 | 公司分配的项目和云账单 | 公司采购的模型用量，费用归属由接入方式决定 |
| VPS 主机商 | 主机商的 Billing 页面 | 计算、磁盘、流量等资源，不包含 Claude 订阅 |

![官方计费页的个人、团队、API 标签及不同周期](docs/assets/plans.png)

*图 A.2　[Claude 定价页](https://claude.com/pricing) · 先看上面的计费类别，再看月付或年付。按月折算价格和今天一次扣多少钱可能不同。*

### 符合条件，第一次在网页订阅

1. 用自己的账户打开 [Billing](https://claude.ai/settings/billing)。核对左下角头像下的邮箱、当前组织和现有套餐。已有公司席位时先确认是否还需要个人订阅。
2. 按[订阅说明](https://support.claude.com/en/articles/8325609-how-do-i-sign-up-for-the-pro-plan)，在 **Settings → Billing → Upgrade plan** 选择套餐。以 Pro 为例，选 **Get Pro plan**，确认月付或年付、本次总价和下次续费时间。
3. 使用本人有权使用的信用卡或借记卡。按[官方付款要求](https://support.claude.com/en/articles/9402418-why-was-my-card-declined)核对发卡地和账单所在国家或地区，两者都应受支持且一致。按银行保存的真实账单地址填写，按需完成银行的 3DS 确认。
4. 提交一次后返回 **Billing → Invoices → View** 查看发票，同时检查套餐是否生效。记录收据邮箱、订单号和续费日期，别在公开截图里留下账单信息。

![Claude 官方帮助页标注从 Billing 进入 Upgrade plan 的位置](docs/assets/billing.png)

*图 A.3　[升级指引](https://support.claude.com/en/articles/8325609-how-do-i-sign-up-for-the-pro-plan) · 这是官方帮助页中的菜单路径。实际结账页涉及个人信息，未展示私人账单。*

**已经付款，却没有拿到预期权益**

| 发生了什么 | 按这个顺序查 |
| --- | --- |
| `Card declined` | 核对卡片和账单资料 → 查看银行验证和余额 → 向发卡行询问失败原因。付款拒绝本身不能确定账号状态 |
| 银行显示扣款，网页仍是 Free | 分清预授权与已入账 → 收据邮箱对照当前账号 → 到原购买渠道查订单。已入账却无权益，带订单号找[客服](https://support.claude.com/en/articles/9015913-how-to-get-support) |
| 网页已订阅，终端又产生 API 费用 | 在终端会话输入 `/status`，核对认证来源和组织，再对照 [Console](https://platform.claude.com/) 的用量。具体见[网关检查](#help) |
| 续费失败 | 网页购买在 **Billing** 找到默认付款方式旁的 **Update**。内购回原商店处理，见[账单问答](https://support.claude.com/en/articles/8325618-paid-plan-billing-faqs) |

**暂停续费和申请退款**

**停续费**　网页购买走 [Billing → Cancel](https://support.claude.com/en/articles/8325617-cancel-your-pro-max-or-ultra-subscription)，按提示完成并核对结束日期。移动端购买回原商店管理订阅。尽量在下一次扣款至少 24 小时前完成。

**退已付的钱**　按[退款流程](https://support.claude.com/en/articles/12386328-request-a-refund-for-a-paid-claude-plan)，网页端左下角头像 → Help → Get help → Send us a message → Accept → Claude Refund Request。选择真实原因，核对可退金额再确认。iOS 订单到 [Apple 退款入口](https://reportaproblem.apple.com/) 核对。无法登录时使用[帮助中心](https://support.claude.com/en/articles/9015913-how-to-get-support)。取消续费和退回既有款项需要分别确认。

**检查结果**　能找到唯一对应的订单、实际付款渠道、权益状态与下一次续费日期。发现异常时先暂停重复购买。

<a id="help"></a>

## B　断线、网关报错和账号申诉

### 一分钟内先做三件事

1. **记下错误。** 保留时间、时区、入口、完整报错、请求编号。截图时遮住账号、密钥、支付资料和客户内容。先保存已经生成的结果，别连续重发可能收费的长任务。
2. **看服务状态。** 打开 [Claude Status](https://status.claude.com/)，找发生问题的产品和时段。网页、API 和不同模型可能只有一项出故障。发生大范围故障时，先等官方更新。
3. **只对照一个变量。** 在有权使用的前提下，网页正常而终端失败，先查[认证与网关](#help)。仅远端失败，先查[远程连接](#orca)。所有入口都出现明确停用通知，去看[复核流程](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)。

![Claude Status 页面显示服务总状态与不同模型的可用性历史](docs/assets/service.png)

*图 B.1　[实时状态页](https://status.claude.com/) · 绿色表示截图当时的总体状态，不能证明某个账号或企业网关没有故障。*

<a name="gateway" id="gateway"></a>

### 网关有响应，为什么还是用不了

打开 [Claude Code 网络设置说明](https://code.claude.com/docs/zh-CN/network-config)，再到 `/status` 看当前会话的提供商、地址和认证来源。检查代理变量时只看名称。配置与预期一致再按[官方错误表](https://platform.claude.com/docs/en/api/errors)排查。

| 症状 | 先检查 |
| --- | --- |
| 200 却返回一整页 HTML | 可能进了网页登录页或网关首页。核对基础地址、登录状态和反向代理路由 |
| 401 | 核对凭据来源、有效期和认证头类型。确认请求到底被网关还是上游拒绝 |
| 403 | 查组织授权、模型白名单和使用资格。保留错误正文，不能仅凭数字判断账号已封 |
| 404 | 检查接口路径是否重复、模型别名是否存在、项目能否访问该模型 |
| 429 | 看错误正文和重试时间，区分瞬时速率、使用额度、组织月度预算和网关自设的限制 |
| 502、504，或短答成功而长答半途停止 | 对照同一时间的网关与上游日志，检查流式响应缓冲、空闲超时和连接中断 |
| TLS 证书错误 | 让 IT 核对企业证书链，按[企业网络配置](https://code.claude.com/docs/zh-CN/network-config)加载批准的 CA。不要关闭证书验证 |

**用量与状态**

- **看到使用上限或重置时间**　网页登录后看[用量页](https://claude.ai/settings/usage)，终端会话输入 `/usage`。先核对重置时间，再决定要不要调整套餐。API 账户去 [Console](https://platform.claude.com/) 核对预算。
- **看到 529 或上游 5xx**　查看[服务端错误说明](https://code.claude.com/docs/zh-CN/errors#server-errors)。先确认服务恢复，再试一条短请求。若只有公司的网关失败，请管理员对照两边的请求记录。
- **客户端启动或登录循环**　在会话里输入 [`/doctor`](https://code.claude.com/docs/zh-CN/commands)，先看诊断建议再选择修复。应用无法启动时走[安装与登录排错](https://code.claude.com/docs/zh-CN/troubleshoot-install)。不要先删除全部会话和本地配置。
- **看到明确的停用邮件或页面**　不要从陌生邮件里的付款或代解封链接登录。自己打开官网检查提示，按下一节办理。

![官方用量示例中展示 Estimated cost 和模型消耗](docs/assets/usage.png)

*图 B.2　[用量说明](https://code.claude.com/docs/zh-CN/costs#track-your-costs) · Estimated cost 是会话成本估算。判断实际扣款请看发票或调用方账单。*

**检查结果**　能够说清受影响的是整项服务、某个组织、某条网关、某台设备，还是单个模型。原因仍不明时保留原始信息，不要猜测是哪一个设备特征触发了封禁。

<a name="appeal" id="appeal"></a>

### 已收到明确停用通知，怎么申请复核

- **个人账户**　从 [Claude 官方申诉说明](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)进入，登录受影响的账号，点击 **Submit an appeal**。描述实际使用地点、真实用途和你看到的提示。若提示与你的情况不符，说明具体哪一点需要复核。
- **组织被暂停**　在受影响的组织旁找 **Request a review**。普通成员看不到这一项时，让组织负责人核对通知和权限。
- **无法登录或根本找不到通知**　打开[帮助中心](https://support.claude.com/en/articles/9015913-how-to-get-support)，按无法访问账户的情况联系支持。普通登录故障和账号复核有不同处理队列。

![申诉页的 Submit an appeal 和需要登录的提示](docs/assets/appeals.png)

*图 B.3　[官方账号复核入口](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals) · 只有明确的限制通知才走申诉，单次超时先查服务。*

**可以按下列顺序准备工单**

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

### 趁还能访问账户时保存资料

1. 在能访问账户设置时，用网页或桌面版进入 **Settings → Privacy → Export data**。按[数据导出说明](https://support.claude.com/en/articles/9450526-export-your-claude-data)提交请求。团队成员可能需要组织管理员先开启权限。
2. 等通知邮件，用同一账号在链接生成后 24 小时内下载。若先拿到 `manifest.json`，按其中链接逐项获取文件。下载后打开检查，不要只保存临时链接。
3. 原始上传文件要另存。Artifacts 在导出记录里可能只有链接，重要正文要另外保存。账户被停用后，实际可导出的内容可能受限，按[受限账户数据说明](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)办理。

![官方帮助页中 Settings、Privacy、Export data 的位置](docs/assets/export.png)

*图 B.4　[数据导出路径](https://support.claude.com/en/articles/9450526-export-your-claude-data) · 建议平时就保存重要结果，避免到停用时才第一次导出。*

<a id="comparison"></a>

## 横评　同一份项目，八种方案怎么选

假设你有一个需要编译十分钟的项目，想用 Claude 读代码、改一处文案、再跑构建。决定体验的三个问题是 **代码放在哪台机器、电脑合盖后谁还在跑、月底账单找谁看**。下表按部署方式比较，未做八套环境的并行压测。费用只列主要增量，不含你已经持有的硬件和已有权益。

| 方案 | 项目与执行位置 | Mac 合盖之后 | 主要新增费用 | 最容易卡住的地方 |
| --- | --- | --- | --- | --- |
| [01 GoldCage](#goldcage) | 本机 Linux 桌面，可把编译交给宿主机 | 本机休眠会中断 | 本机内存、磁盘、已有网络服务 | 代理端口填反、共享目录过宽、非商业许可 |
| [02 Parallels](#parallels) | 虚拟 macOS，真机共享项目 | 真机休眠会中断 | Parallels 授权、双系统内存和存储 | 共享挂载、SSH 权限、虚拟机与真机路径 |
| [03 本机 + 静态 IP](#native) | 原来的 Mac | 本机休眠会中断 | 可选的独享地址及流量 | 静态地址不等于独享，终端和浏览器可能各走一条路 |
| [04 VPS + Orca](#orca) | 云端 Linux 主机 | 远端服务和任务可继续 | VPS、磁盘、备份与流量 | 误装精简包、进程随 SSH 退出、远端内存不足 |
| [05 ZenMux](#zenmux) | 本机执行工具，网关转发模型调用 | 本地任务仍受休眠影响 | 按量付费或订阅加超额用量 | 可选模型、独立 Key 限额、第三方数据处理 |
| [06 VS Code + Copilot](#copilot) | 本例是本地工作区 | 本地会话仍受休眠影响 | Copilot 席位、AI credits 与额外用量 | 会话目标和模型来源选错，或组织没有开放权限 |
| [07 Mac mini + KVM](#macmini) | 独立的实体 Mac | 只要远端供电、联网且不休眠，就能继续 | 主机、KVM、托管、宽带和现场维护 | 断电、断网以及重启后的解锁 |
| [08 本机 + VPS + 家宽](#hybrid) | 本机执行工具，VPS 管转发 | 网关在线，本地任务仍受休眠影响 | API、VPS、家宽节点和维护时间 | 路由影响整机、日志泄露、流式连接中断 |

**四个容易选错的地方**

- **01 和 04**　都能把工作区分开。若你每天要带着笔记本离开，最关键的是任务在你离开后还要不要运行。要继续，就优先看 04。
- **01 和 02**　如果构建只要走 Mac，01 可以借用宿主工具。要在工作区里直接打开原生 Mac 应用，再考虑 02。
- **03 和 01**　只需要分开网页登录、检查网络路径，先从 03 的第一步开始。要有独立 Linux 桌面和依赖环境，再考虑 01。
- **05 和 06**　已有 Copilot 席位，先在 06 核对 Claude 会话与用量。需要分项目单独设 API 预算，再看 05。两条路线都要核对模型可用性和项目数据权限。

**把成本算到同一张账上**

月度总成本 = 订阅与席位 + 未包含的模型调用费 + 主机、存储和流量 + 网络和托管费 + 硬件净购置成本 ÷ 预计使用月数 + 每月维护工时 × 每小时成本。

举个算账例子。假设每月云主机 12 美元，备份 3 美元，模型调用 20 美元，每月现金支出就是 35 美元。若每月另花两小时维护，每小时按 15 美元算，总成本就到了 65 美元。这些数字用于演示算法，实际报价看[主机计费](https://docs.digitalocean.com/products/droplets/details/pricing/)、[Claude 套餐](https://claude.com/pricing)、[ZenMux 订阅](https://zenmux.ai/pricing/subscription)和 [Copilot 计费](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing)。

**一个实用的选择顺序**　先试你已经有的工具。一定要合盖后继续运行，选 04。远端必须用实体 macOS，再看 07。只有确实要自行控制网关审计和家宽路由，并能维护三台设备时，才值得搭 08。

[回到第一条路线](#goldcage) · [参考文章](https://x.com/sujingshen/status/2127646690446569646) · [作者主页](https://alex-build.top/) · [反馈失效链接或界面变化](https://github.com/liaowu-alex/claude-stable-usage-guide/issues)
