# 为了稳定使用 Claude，我折腾了 8 种方案，最终选择了这一套

> <sub>想快速搭好环境？<a href="https://liaowu-alex.github.io/claude-stable-usage-guide/ai-setup/#download">下载 AI 搭建指南（.md）</a>，把文件发给你的 AI 助手，让它按这 7 步帮你配置。</sub>

![Claude Code 远程开发实战指南 · VPS + Orca + Tailscale](https://liaowu-alex.github.io/claude-stable-usage-guide/ai-setup/cover.png)

对于国内的 Claude 用户来说，最让人头疼的事情，恐怕就是封号了。

好不容易注册了账号，解决了支付问题，花了 [100 美元订 Max，甚至花 200 美元订 Ultra](https://claude.com/pricing)，结果用了没几天，突然收到一封账号停用的邮件。

尤其是当你已经习惯用 Claude Code 开发产品，手里还有几个正在进行的项目时，账号突然用不了，整个开发进度都会受到影响。这也是我开始研究如何稳定使用 Claude 的原因。

这段时间，我翻了大量国内外的教程，看了不少 X 上开发者分享的经验，也亲自尝试了各种各样的方案。从本地环境隔离、虚拟机，到海外 VPS、远程工作站，再到独立的模型网关，前后整理出了 **8 种不同的使用方案**。

有些方案成本很低，但维护起来比较麻烦。有些方案体验很好，但每个月的费用实在有点高。综合考虑使用体验、搭建成本、环境隔离和后期维护，我个人目前最推荐的是 **海外 VPS + Orca + Tailscale**。

[从头搭建](#step-one) · [支付](#claude-pay) · [连接与中转](#relay-check) · [下载 Orca](#orca-download) · [传文件](#file-upload) · [取回成品](#file-return) · [八种方案横评](#comparison) · [打开网页版](https://liaowu-alex.github.io/claude-stable-usage-guide/)

[Alex](https://alex-build.top/) · 2026 年 12 月 26 日更新 · 以 Mac 和 Ubuntu 为例

<a id="orca"></a>

## 01　我为什么选海外 VPS + Orca + Tailscale

我在研究这些方案时，发现大家经常把几个问题混在一起。比如昨天还能用，今天终端突然报了一个 `403`，我第一反应也会是「是不是又封号了？」可如果网页还能正常对话，出错的只有公司网关下的一个模型，我就会先去查这个项目有没有调用它的权限。

这两种情况，处理起来完全不同。**我希望能把账号、网络和项目分开管理。** 真出了问题，我知道先查哪里。即使暂时用不了 Claude，代码、测试和上次做的决定也还在手里。

- **VPS** 是我租的一台海外服务器。我把项目文件、开发工具和 Claude Code 装在这里。
- **[Orca](https://orca.dev/docs/remote-servers)** 是我在电脑上打开的工作台。选中服务器，就能看文件、用终端、预览网页。
- **[Tailscale](https://tailscale.com/docs/how-to/connect-to-devices)** 在我的电脑和服务器之间建一条加密的私网连接，Orca 的服务端口只在这张私网里使用。

![Mac 上的 Orca 客户端经 Tailscale 私网连接到海外 VPS，项目与 Claude Code 运行在服务器上](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/workspace-map.png)

*图 1.1　我这套工作区的连接方式。按 [Orca 的运行位置说明](https://orca.dev/docs/remote-servers#what-runs-where)绘制。项目在右边，操作它的窗口在左边。*

#### 这套方案最吸引我的五个地方

1. **开发环境独立。** 本机要装新版本的 Node.js，远端老项目仍能沿用它原来的依赖。
2. **成本相对可控。** 先租一个月，跑过自己的项目再决定要不要加内存。前期不用先买一台 Mac mini。
3. **换设备方便。** 换到另一台获准使用的电脑，装好客户端、重新配对，就能打开同一份项目。
4. **适合长任务。** 编译、跑测试和 Agent 任务都在服务器里执行。进度和日志可以留在项目旁边。
5. **备份和迁移更容易。** 代码进 Git，重要决策写进项目文档，未纳入版本管理的数据另做备份。换开发工具也能接着干。

> **买之前请先看这一条。** 中国大陆目前不在 [Anthropic 官方支持地区](https://www.anthropic.com/legal/supported-regions)内。海外服务器、VPN 和第三方网关都不能改变实际使用资格。我没有可靠的数据证明这套组合能降低封号概率。如果你已经收到停用通知，先走[官方复核](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)，别为了解封去买服务器。下文的 Claude 操作以本人及所在组织符合使用条件为前提。

#### 接下来，我会用七步带你搭好这套环境

我拿一件自己做产品时经常碰到的事来讲。**个人网站的首页在 Mac 上，我想让 Claude 改一句标题，先在浏览器里看效果，再把满意的版本拿回来。** 这一路有三个窗口，最容易出错的地方，就是在错误的窗口里执行了正确的命令。

| 窗口 | 我用它做什么 | 操作的是哪里的文件 |
| --- | --- | --- |
| Mac 自带的「终端」 | 连接服务器、上传、下载、对比版本 | 默认是 Mac 上的原稿 |
| 登录 VPS 后的 SSH 窗口 | 安装软件、启动 Orca 服务 | VPS 上的系统和服务 |
| Mac 上的 Orca 桌面版 | 打开远端项目、运行 Claude Code、预览 | 选中远端工作区后，操作 VPS 上的副本 |

**已经有服务器了？** 跳过购买，从[登录 VPS](#vps-login)开始。已用 Tailscale 连通两端、在 Mac 上执行 `ssh studio-vps` 也能登录，就直接[下载 Orca](#orca-download)。已经配对了，可以从[上传项目](#file-upload)开始。想先弄清楚费用，直接看[Claude 怎么付款](#claude-pay)。

<a id="step-one"></a>

### 第一步　先算清要付哪几笔钱，再选 VPS

我会先登录 [Claude 账单页](https://claude.ai/settings/billing)，看看自己有没有可用的订阅或团队席位。**主机和模型分开结账。** 服务器开通后可以安装 Orca、传文件、预览网站，使用 Claude Code 还需要相应的模型权限。

- **已经订了 Claude 或有团队席位。** 先确认包含 Claude Code、团队已开放权限。能用就直接登录，先别充值 API。
- **第一次用。** 先看[所在地、发卡地和商店账号的要求](#claude-pay)。如果手头只有中国大陆发行的银行卡，别把网页刷卡算作可用方案，也先别充礼品卡。以网页 [Pro 月付](https://claude.com/pricing)标价 20 美元为例，配下面两台机器中的一台，合计每月约 56.90 或 59.99 美元，另计可能的税费和加购。手机内购按商店显示的价格算。
- **Orca 和 Tailscale。** [Orca 桌面项目免费开源](https://github.com/stablyai/orca#license)。[Tailscale Personal](https://tailscale.com/pricing)适用于个人非商业使用。团队或商业项目需要把相应方案的费用算进去。

[搬瓦工选购与支付](#buy-bwh) · [DMIT 选购与支付](#buy-dmit) · [买完如何查账](#vps-pay) · [已有机器，直接登录](#vps-login)

我通常先看项目跑起来要多少内存。只编辑文件、跑小脚本，可以先比 4 GB 档。要同时开浏览器、跑前端构建和测试，我会先看 **8 GB 内存、160 GB SSD** 这一档。下面用两家服务商的洛杉矶机房举例，方便对照。两家选一家就够了。

| 同为 8 GB 内存 | CPU 与磁盘 | 流量标法 | 主机月费参考 |
| --- | --- | --- | --- |
| [搬瓦工 Basic](https://bandwagonhost.com/order/basic/Los%20Angeles/USCA_2) | 5 CPU，160 GB SSD | 每月 4 TB | 39.99 美元 |
| [DMIT 洛杉矶 G4C8G](https://www.dmit.io/pages/location/los-angeles) | 4 vCore，160 GB SSD | 8000 GB，入站与出站取大值 | 36.90 美元 |

**我怎么选？** 如果手里已经有搬瓦工的机器，优先复用。新买这两档的话，DMIT 每月少 3.09 美元，但我会先看自己常用网络到机房的延迟和丢包。远程敲字、拖动网页时，操作跟不跟手比端口标着多少 Gbps 更直观。别把机房所在城市、线路和账号资格当成一回事。

这两笔报价都只算主机。库存、续费、税费和加购项看最终结算页。下面的购买截图分别引自[瓦工中国](https://bwhchina.net/blog/tutorials/how-to-buy-bandwagonhost/)和 [DMIT 中文指南](https://dmitvps.github.io/buying-guide/)。两家结账页都有访问验证，所以这里用公开的历史实图标出按钮位置，图中的套餐与金额不代表本次报价。

<a id="buy-bwh"></a>

#### A　搬瓦工 BandwagonHost 怎么买

**1．选地区、机房和配置。** 打开[搬瓦工 Basic VPS](https://www.bandwagonhost.com/order/basic)，在 **Choose Location** 点 **Los Angeles**，再选 **USCA_2**。往下看 **VPS Configurations**，把 **Billing cycle** 切到 **1 Month**。在 8 GB 那一行核对金额和周期，再点 **Order**。如果只看到半年付或年付，先想清楚能否接受一次付这么多。

![搬瓦工 Basic VPS 页面中的 Los Angeles、USCA_2 和 Billing cycle](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/bwh-region.png)

*图 1.2　[瓦工中国，2026 年 10 月更新版](https://bwhchina.net/blog/tutorials/how-to-buy-bandwagonhost/#方法二从官网页面选择) · 图中右下角勾了 1 Year。想先试一个月，改选同一排最左侧的 1 Month。*

**2．再确认一次购买周期。** 在配置页展开 **Billing Cycle**。Monthly 是月付，Quarterly 是季付，Semi-Annually 是半年付，Annually 是年付。接着检查 [Location 下拉菜单](https://bwhchina.net/blog/tutorials/how-to-buy-bandwagonhost/#选择数据中心location)，确保机房没变，再点 **Add to Cart**。

![搬瓦工配置页的四种账单周期、Location 和 Add to Cart](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/bwh-cycle.png)

*图 1.3　[瓦工中国，账单周期实图](https://bwhchina.net/blog/tutorials/how-to-buy-bandwagonhost/#选择账单周期billing-cycle) · 这张示例的 Location 是温哥华。选洛杉矶的读者在这里重新核对 USCA_2。*

**3．对一下今天扣多少，下次扣多少。** 到 **Order Summary** 看 **Total Due Today** 和 **Total Recurring**，分别是本次应付和后续周期的续费。看错规格就点 **Edit Configuration**。确认购物车里只有需要的机器，再点 **Checkout**。

![搬瓦工订单摘要中的本次付款、续费金额与 Checkout](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/bwh-review.png)

*图 1.4　[瓦工中国，订单摘要](https://bwhchina.net/blog/tutorials/how-to-buy-bandwagonhost/#核对订单信息) · 绿色行看本次，粉色行看续费。这是另一笔年付订单，注意价格末尾的 Annually。*

**4．填账单资料并付款。** 老用户点 **Already Registered?**，新用户在 [Your Details](https://bwhchina.net/blog/tutorials/how-to-buy-bandwagonhost/#登录或填写账单地址) 填本人常用邮箱、姓名、电话和真实账单地址。如果有 Public SSH Keys 一栏，只填自己的公钥。到 **Payment Method** 选择本次可用的方式。核对币种、总价和条款，决定购买再点 **Complete Order**。收到验证邮件先验证邮箱。如果生成了未支付账单，从客户中心打开对应账单完成付款。

![搬瓦工结账页的付款方式、条款和 Complete Order](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/bwh-payment.png)

*图 1.5　[瓦工中国，付款区域](https://bwhchina.net/blog/tutorials/how-to-buy-bandwagonhost/#选择支付方式) · 提交订单和付款成功是两件事。已扣款却仍显示未付时，先核对订单号，避免重复支付。*

**5．取回服务器信息。** 从[客户中心](https://bandwagonhost.com/clientarea.php?action=products)进 **Services → My Services → KiwiVM Control Panel**。在 **Main Controls** 记下 IP 和 **SSH Port**，端口以面板显示为准。新空机需要选择系统时，选可用的 Ubuntu LTS。已有数据的机器别点重装。可对照[官方控制面板图解的第 3、4、16 步](https://bandwagonhost.com/kb.php?action=displayarticle&id=30)和[续费设置](https://bandwagonhost.com/kb.php?action=displayarticle&id=21)。

买了搬瓦工的朋友，直接去[核对是否开通](#vps-pay)，下面的 DMIT 跳过就好。

<a id="buy-dmit"></a>

#### B　DMIT 怎么买

**1．找对产品线。** 打开 [DMIT 洛杉矶机房](https://www.dmit.io/pages/location/los-angeles)，用浏览器的页面搜索找 `LAX.AN5.T1 (GENERAL)`，再找 **G4C8G**。看清 4 vCore、8 GB、160 GB SSD 和 **Monthly**，点该行的 **Order Now**。同一页可能有金额相同的年付小套餐，别只看数字。找不到这档时，从[产品列表](https://www.dmit.io/pages/cloud-instance)核对当前供应。

![DMIT 旧版套餐列表右侧的 Order Now 按钮](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/dmit-plans.png)

*图 1.6　[DMIT 中文指南，2025 年 8 月 7 日](https://dmitvps.github.io/buying-guide/) · 蓝色按钮在每行最右侧。这张图是旧版 LAX.Pro 产品线，第一行 TINY 只有 2 GB。*

**2．把周期、登录方式和系统一次选好。** 在 **Choose Billing Cycle** 选 **Monthly**。在 **SSH Key** 选择下单后生成密钥，或选择自己[已经导入的公钥](https://docs.dmit.io/zh/guide/sshkeys/apply-ssh-key)。在 **VM Template** 选择 Ubuntu 24.04 LTS（若可选），后文以它为例。

![DMIT 配置页从上到下的周期、SSH Key 和 VM Template](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/dmit-config.png)

*图 1.7　[DMIT 中文指南，实例配置](https://dmitvps.github.io/buying-guide/#第三步配置-vps-参数) · 旧图默认选中 Debian，右侧 9.99 美元是旧 TINY 的金额。照本教程操作时，要自行核对 Ubuntu 和实际规格。*

**3．检查加购项，进入购物车。** 下拉到[额外 IP、内存和磁盘](https://dmitvps.github.io/buying-guide/#第三步配置-vps-参数)。没有额外需求就把加购数量留在 0，看清 **Total Due Today** 再点 **Continue**。进入 **Review & Checkout** 后，逐项确认套餐、系统、加购项、周期和应付金额。要改就点 **Edit**，全都对了再点 **Checkout**。

![DMIT 购物车中的 Edit、Total Due Today 和 Checkout](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/dmit-cart.png)

*图 1.8　[DMIT 中文指南，购物车](https://dmitvps.github.io/buying-guide/#第四步添加到购物车并使用优惠码) · 核对左侧的 VM Template 和附加项，再看右侧小计与下方的应付金额。*

**4．登录或注册，核对付款。** 已有账号点 [Already Registered?](https://dmitvps.github.io/buying-guide/#第五步账号登录或注册)，首次购买用本人真实资料注册。在 **Payment Details** 选可用的支付方式，按[官方计费说明](https://docs.dmit.io/zh/guide/faq/billing)核实账单资料。阅读条款，确认续费周期和总价后再点 **Complete Order**，按账单指引支付。新用户按提示验证邮箱。回到客户中心核对账单是否已付、实例是否已开通。

![DMIT 结账页面上的 Payment Details 付款选择区域](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/dmit-payment.png)

*图 1.9　[DMIT 中文指南，支付选项局部](https://dmitvps.github.io/buying-guide/#第六步选择支付方式并完成支付) · 以自己结账时实际出现的渠道为准。*

**5．先拿到 SSH 密钥。** 打开[实例列表](https://www.dmit.io/clientarea.php?action=services)，点实例名称。选了自动生成密钥的用户，进入 **Access**，点 **Download**。下载机会只有一次，妥善保管压缩包。Mac 用里面的 `.pem` 私钥登录。选了自有公钥的用户继续用与它配对的私钥。

![DMIT 官方示例中 New SSH Keys 下的 Download 按钮和一次性下载提示](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/dmit-key-download.png)

*图 1.10　[DMIT 官方取密钥说明](https://docs.dmit.io/zh/guide/instance/get-ssh-keys) · 先确认本地能打开下载包。私钥只留在自己控制的设备上，不要贴到聊天、仓库或表单里。*

<a id="vps-pay"></a>

#### 付完主机费，怎么知道真的开通了？

我会回到主机商的客户中心对两处。先从 **Billing** 打开这笔订单的账单，再回到服务列表找对应的实例。

| 页面显示 | 下一步 |
| --- | --- |
| Unpaid，银行也没有扣款 | 打开这张账单，核对金额、币种和周期，再从账单里的支付入口继续。不要重新下一单 |
| 显示未付，但银行已经扣款 | 留下订单号和付款时间，先找主机商核对入账情况。不要再付一次 |
| Paid，实例仍是 Pending | 已付款，等实例开通或按服务商通知补齐资料。超过服务商给出的时间就用原订单提工单 |
| 实例为 Active | 在[搬瓦工服务列表](https://bandwagonhost.com/clientarea.php?action=products)或 [DMIT 实例列表](https://www.dmit.io/clientarea.php?action=services)点进这台机器，核对 IP、登录用户、SSH 端口和密钥 |

DMIT 如果续费后仍显示暂停，还要核对[本周期流量是否用完](https://docs.dmit.io/zh/guide/faq/billing)。续费不会重置已经超出的流量。记下下一次续费日期。[搬瓦工的续费设置](https://bandwagonhost.com/kb.php?action=displayarticle&id=21)和 [DMIT 的账单说明](https://docs.dmit.io/zh/guide/faq/billing)分别在这里。停用前先导出项目，关机和取消续费是两件事。

<a id="vps-login"></a>

#### 两家都从这里继续，第一次登录服务器

先打开 Mac 的「终端」。把下面格式中的用户名、端口和地址换成控制台给你的值。第一次连接前，用服务商控制台或可信渠道核对主机指纹。

- **搬瓦工**　按 [KiwiVM 的 SSH Port](https://bandwagonhost.com/kb.php?action=displayarticle&id=30) 填 `ssh -p 实际端口 用户名@服务器地址`。若使用密钥，还要加上 `-i 私钥路径`。
- **DMIT**　[默认禁止 root 密码远程登录](https://docs.dmit.io/zh/guide/faq/instance)。假设你把私钥保存在 `~/.ssh/dmit.pem`，先执行 `chmod 600 ~/.ssh/dmit.pem`，再执行 `ssh -i ~/.ssh/dmit.pem -p 22 root@服务器地址`。实际用户与端口以[实例面板](https://docs.dmit.io/zh/guide/instance/connect/termius)为准。

**第一次进来是 root 怎么办？** 我会把管理员和日常开发分开。已经有能使用 `sudo` 的普通用户，直接跳过下面三小步。

1. 在新装的 Ubuntu 上，用 root 登录后按 [Ubuntu 用户管理](https://documentation.ubuntu.com/server/how-to/security/user-management/)运行 `adduser dev`，依提示为自己的开发用户设置密码，再用 `usermod -aG sudo dev` 授予管理权限。
2. 如果用密钥登录，按 [OpenSSH 指南](https://documentation.ubuntu.com/server/how-to/security/openssh-server/)在服务器创建 `/home/dev/.ssh` 目录，把本机对应的 `.pub` 公钥整行加入该目录的 `authorized_keys`。目录和文件都应归 dev 用户所有，权限分别设为 `700` 和 `600`。切勿把 `.pem` 私钥传到服务器上。
3. 保留原来的窗口，另开一个终端。沿用刚才的端口、地址和密钥，把用户名换成 `dev`。登录后运行 `whoami` 应显示 `dev`。等 `sudo -v` 验证成功再关掉管理员窗口。

在刚登录的 **VPS 普通用户窗口** 运行下面四行。后文说的「SSH 窗口」就是它。

```bash
hostname
dpkg --print-architecture
sudo apt update
sudo apt install curl git less xvfb python3
```

**检查结果**　记下第一行的主机名和第二行的架构。第三步用 `amd64` 或 `arm64` 选安装包，第四步用主机名确认打开的是同一台机器。

### 第二步　连好 Mac 和 VPS，再判断要不要中转

**如果连第一次 SSH 登录都失败了，先别急着买中转机。** 打开主机商的网页控制台，先查实例状态、登录用户和 SSH 端口。从控制台进入自己的 Ubuntu，运行 `systemctl status ssh --no-pager` 查看 SSH 服务。端口以主机商和系统实际设置为准。服务正常仍超时，向主机商或本地网络管理员核对路由和允许的访问方式。仅凭超时或普通 ping 没回包，无法断定 IP 被封。

第一次 SSH 登录用的是主机商提供的公网地址。接下来，我要让自己的电脑能访问 Orca，同时把它的服务端口留在私网里。这里用 Tailscale 建设备之间的 VPN，按默认方式连接就够了。它不会自动接管整台电脑的上网流量，本文也用不到[出口节点](https://tailscale.com/docs/features/exit-nodes)。

先在 **Mac** 按[安装指引](https://tailscale.com/docs/install/mac)安装 Tailscale，登录你要用的账户。

![Tailscale 下载页的 macOS 和 Linux 平台选项](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/tailscale.png)

*图 1.11　[客户端下载](https://tailscale.com/download/mac) · Mac 安装 macOS 版。另一端是 Linux 服务器，在刚才的 SSH 窗口里安装。*

再回到 **VPS 的 SSH 窗口**，按 [Linux 安装说明](https://tailscale.com/docs/install/linux#mainstream-distributions)下载脚本。用 `less` 查看内容，按 `q` 退出。

```bash
curl -fsSL https://tailscale.com/install.sh -o tailscale-install.sh && less tailscale-install.sh
```

确认脚本无误后运行下面几行。如果 VPS 已装 Tailscale，从 `sudo tailscale up` 开始。首次连接时，在自己的浏览器打开终端给出的授权地址，选择和 Mac 相同的私网。

```bash
sh tailscale-install.sh
sudo tailscale up
tailscale status
tailscale ip -4
```

记下最后一行输出的 **VPS 私网 IPv4**。下文用 `100.101.102.103` 举例，要换成你自己的值。别复制截图里的地址，也别填 Mac 的地址。

<a id="relay-check"></a>

#### 国内网络连不上 VPS，什么时候才需要中转？

我也遇到过这样的情况。主机商面板显示一切正常，回到本地却怎么都连不上。这时我先分清两段路。**Mac 到 VPS** 负责工作台和文件传输，**VPS 到模型服务** 负责发出请求。连不上工作台，才需要检查第一段连接。工作台能用、只有模型拒绝请求时，给第一段加中转并不能解决问题。

**Mac 本机终端**　另开一个新窗口，保留前面已登录的 SSH 窗口。把例子里的地址换成刚才记下的 VPS 私网地址，执行下面两行。

```bash
tailscale ping 100.101.102.103
tailscale status
```

如果提示 `command not found`，独立版在 **Settings → CLI integration → Show me how → Install Now** 添加命令行工具。App Store 版可把命令开头的 `tailscale` 换成 `/Applications/Tailscale.app/Contents/MacOS/Tailscale`。参见 [Mac 命令行说明](https://tailscale.com/docs/reference/tailscale-cli?tab=macos)。

![Tailscale 官方示例先经 DERP，下一条显示直连地址和端口](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/ts-direct.png)

*图 1.12　[Tailscale 官方连接示例](https://tailscale.com/docs/reference/troubleshooting/network-configuration/derp-routing) · 第一行经 DERP，第二行已经直连。看完后面的结果再判断。*

**看 `status` 里 VPS 对应的那一行。**

| 你看到的结果 | 我会怎么处理 |
| --- | --- |
| `direct` | 两端已经直连。除非还有明显性能问题，否则不用加设备 |
| `relay` 和机房代码 | 官方 DERP 已在自动中转。先试一次传文件和远端预览，能用就不必再租一台机器 |
| `peer-relay` | 正在使用同一私网里获授权的另一台设备做中继 |
| 找不到 VPS 或一直没回应 | 到[设备列表](https://login.tailscale.com/admin/machines)核对两端所在私网、在线状态、设备授权和访问策略。再按[官方排查顺序](https://tailscale.com/docs/reference/troubleshooting/connectivity/connect-device-failure)检查两端 |

**什么情况下我才会考虑专门的中转？** 两端已经获准互通，长期无法直连，而且现有 DERP 明显影响传文件或预览时。我会在两端分别运行 `tailscale netcheck`，把出现问题的时间、两端连接类型和延迟交给网络管理员，先查[性能问题](https://tailscale.com/docs/reference/troubleshooting/poor-performance-tailnet)。如果手头有双方都能稳定直连的受管设备，再由管理员评估 [Peer Relay](https://tailscale.com/docs/features/peer-relay)。配置完成后，重新传同一份文件，比较耗时，再看状态是否出现 `peer-relay`。

![Tailscale 文档中从 DERP 切换到 peer-relay 的三次响应](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/ts-peer-relay.png)

*图 1.13　[官方 Peer Relay 示例](https://tailscale.com/docs/reference/connection-types#peer-relayed-connection-example) · 这台中继只转发设备之间的流量。它不会改变 Claude 的账号权限。*

如果主机商确认自己的网络故障或误拦，保留工单，等服务商修复后再测。如果所在网络明确限制了访问，请管理员确认可用的远程接入方式。Tailscale 两端都还没接入时，也不能指望这套中继先替你连上机器。

<a id="ssh-name"></a>

#### 给服务器起一个名字，后面传文件就不用反复输端口

如果你从这里开始，先确认 Mac 和 VPS 都已经加入同一个 Tailscale 私网，记下 VPS 的私网 IPv4。

收到 `pong` 只说明两台设备能互相回应。接下来还得确认 SSH 能进。这里沿用第一步的普通 SSH 服务，通过 Tailscale 私网连接，不需要额外启用 Tailscale SSH。

在 **Mac 本机终端** 运行 `mkdir -p ~/.ssh`，然后用 `nano ~/.ssh/config` 打开配置文件。没有这个文件就新建，有就保留原内容。在通用 `Host *` 规则之前放下面这一段，先确认 `studio-vps` 没有被占用。把地址、用户名、端口和私钥路径换成第一步和第二步的实际值。使用默认密钥或密码时，省略最后一行。

```sshconfig
Host studio-vps
    HostName 100.101.102.103
    User dev
    Port 22
    IdentityFile ~/.ssh/dmit.pem
```

**Mac 本机终端**　在 nano 里按 `Control+O`、回车保存，再按 `Control+X` 退出。按 [OpenSSH 配置说明](https://man.openbsd.org/ssh_config)检查后，执行下面这条。初次走新地址连接，先通过可信渠道核对主机指纹。它会在远端打印三项信息，结束后自动回到 Mac。

```bash
ssh studio-vps 'hostname && whoami && pwd'
```

**检查结果**　主机名和第一步一致，用户名是普通用户，最后一行是远端家目录，例如 `/home/dev`。如果出现 `Permission denied`，先检查 User、私钥和对应公钥。若 `pong` 正常但 SSH 超时，确认 SSH 是否接受私网连接、实际端口是否被允许，别先重装 Orca。

### 第三步　下载 Orca，Mac 和 VPS 分别装哪一个包？

<a id="orca-download"></a>

#### 先打开 GitHub 发布页

**[Orca 最新版下载 · GitHub Releases](https://github.com/stablyai/orca/releases/latest)**　·　[源码仓库 stablyai/orca](https://github.com/stablyai/orca)　·　[官方安装文档](https://orca.dev/docs/install)

从发布页往下找 **Assets**，如有折叠就展开全部。看到一排文件很容易选错。我先在 Mac 左上角苹果菜单打开「关于本机」，再看第一步 VPS 的 `dpkg --print-architecture` 输出。两台机器的芯片可以不同。

| 在哪里安装 | 看到什么 | 选哪个文件 |
| --- | --- | --- |
| Mac | 芯片为 Apple M 系列 | [orca-macos-arm64.dmg](https://github.com/stablyai/orca/releases/latest/download/orca-macos-arm64.dmg) |
| Mac | 处理器为 Intel | [orca-macos-x64.dmg](https://github.com/stablyai/orca/releases/latest/download/orca-macos-x64.dmg) |
| Ubuntu VPS | `amd64` | 文件名末尾为 `_amd64.deb` |
| Ubuntu VPS | `arm64` | 文件名末尾为 `_arm64.deb` |

![Orca 发布页 Assets 中的两个 deb 包和两个 Mac dmg 包](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/orca-release.png)

*图 1.14　[GitHub v1.4.322 发布页](https://github.com/stablyai/orca/releases/tag/v1.4.322)的 Assets 列表局部。版本号会变，认文件后缀。Mac 选 .dmg，跳过 .blockmap 和 Source code。*

**Mac 上怎么装？** 下载对应的 `.dmg`，双击打开，把 Orca 拖进「应用程序」，再从「应用程序」启动它。首次打开按 macOS 提示确认来源。先不用把本机项目添加进去，第四步我们会选服务器。

**服务器上怎么装？** 回到刚才的 [Assets](https://github.com/stablyai/orca/releases/latest)，右键对应的 `.deb` 包名，选「复制链接地址」。我们要用 [Linux 完整版](https://orca.dev/docs/install#linux)，因为第六步会用到浏览器面板。[仅含服务器的压缩包](https://orca.dev/docs/remote-servers#install-only-the-server-on-linux)不带这个面板。

![Orca 官方安装说明中的 macOS 与 Linux 分组](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/orca-install.png)

*图 1.15　[Orca 官方下载说明](https://orca.dev/docs/install#download) · 也可以从这里进入同一份发布列表。*

**VPS 的 SSH 窗口**　先运行 `hostname` 确认已经登录服务器。如果之前关了 SSH，用 Mac 的终端执行 `ssh studio-vps` 登录。接下来在服务器的 Bash 里执行整段，出现提示后粘贴刚复制的下载地址。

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

**检查结果**　最后一行应显示 `orca-ide` 的安装路径，例如 `/usr/bin/orca-ide`。后面的命令请保留 `-ide`，在 Linux 上单独输入 `orca` 可能打开[同名的屏幕阅读器](https://orca.dev/docs/install#the-cli-command-is-orca-ide)。

### 第四步　配对 Orca，把自己的项目传上去

<a id="orca-pair"></a>

#### 启动服务，在 Mac 上配对

**VPS 的 SSH 窗口**　先运行 `tailscale ip -4`，确认地址和第二步一致。按[服务启动说明](https://orca.dev/docs/remote-servers#alternative-orca-serve)执行下面这段。服务只监听 VPS 的私网地址，不用把 6768 端口向公网开放。多人私网还要用[访问规则](https://tailscale.com/docs/reference/examples/acls)限制允许连接的设备。

```bash
TS_IP="$(tailscale ip -4)" && test -n "$TS_IP" &&
  orca-ide serve --port 6768 --bind "$TS_IP" --pairing-address "$TS_IP" --refuse-public
```

**这个 SSH 窗口保持开着。** Orca 正在前台运行，终端会打印配对链接。只在自己的 Mac 客户端使用这条链接，它带有访问权限。不要把它发到聊天里，也别截进图中。

![Orca 官方 Linux 服务说明里的监听和配对参数](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/orca-linux-serve.png)

*图 1.16　[Linux 监听设置](https://orca.dev/docs/remote-servers#alternative-orca-serve) · `--bind` 管实际监听地址，`--pairing-address` 管链接里的地址。请用正文里同时设置两项的命令。*

**Mac 的 Orca 桌面版**　打开 **Settings → Remote Orca Servers → Add server**。在 **Access link** 粘贴上一步的链接，Name 填 `studio-vps`，点 **Add server**。如果是 Disconnected，点 **Connect**，等到显示 **Connected**。

![Orca 官方示例中的添加远程服务器窗口](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/remote-server-add-client.png)

*图 1.17　[官方配对图](https://orca.dev/docs/remote-servers#2-add-the-server-on-your-laptop) · 旧版的 Pairing code 对应新版 Access link。这里的 Name 是显示名，第二步写的 Host 是 SSH 别名，取同名只是为了好记。*

如果 SSH 能用、Orca 却连不上，先看前台窗口是不是已经退出，再查配对链接的私网地址、端口和设备权限。[官方排障说明](https://orca.dev/docs/remote-servers#access-and-security)列出了需要核对的设置。单独开通 Claude 订阅不会让 Orca 变成 Connected。

<a id="file-upload"></a>

#### Mac 上的文件，怎么传到 VPS？

**Connected 只代表工作台连上了。Mac 上的文件还在 Mac 上。** 以下命令都沿用[第二步配置的 SSH 别名](#ssh-name) `studio-vps`。我这次只需要修改网站首页，所以先在 Finder 的「文稿」中新建 `site-review`，把自己的 `index.html` 和它引用的样式、图片目录复制进去，保留原来的相对路径。检查一遍，里面只放这次允许上传的文件。不要把 `.env`、私钥、用户数据或指向其他目录的符号链接一起传上去。

**Mac 本机终端**　按 `⌘N` 另开一个终端窗口，确认没有登录 VPS。下面这段会检查首页是否存在，在 VPS 家目录下准备 `work`，再用 [scp](https://man.openbsd.org/scp) 上传整个文件夹。远端已有同名目录时停下，避免盖掉上一次的修改。

```bash
test -f "$HOME/Documents/site-review/index.html" &&
  ssh studio-vps 'mkdir -p work && test ! -e work/site-review' &&
  scp -r "$HOME/Documents/site-review" studio-vps:work/ &&
  ssh studio-vps 'cd work/site-review && pwd && ls -l index.html'
```

最后两行应能看到 `/home/dev/work/site-review` 和 `index.html`。如果没有输出，先核对本地文件夹的位置，再用 `ssh studio-vps 'ls -ld work/site-review'` 确认远端是否已经有副本。若有，先打开检查。需要另存一版，就换一个目录名，并同步替换后面的路径。

**只补一张图片怎么办？** 如果远端已有 `assets` 目录，想把下载目录里的新图传进去，在 Mac 本机执行 `scp "$HOME/Downloads/cover.png" studio-vps:work/site-review/assets/`。同名文件会被替换，先核对文件名。`scp` 先写来源，再写目标，有 `studio-vps:` 的一端就是服务器。

**项目本来就在 GitHub 上怎么办？** 上面的文件夹上传和 Git 克隆选一种。代码已经推送到仓库时，在另一个已登录的 SSH 窗口按 [GitHub 的克隆指引](https://docs.github.com/zh/repositories/creating-and-managing-repositories/cloning-a-repository)把获准使用的仓库克隆到 `~/work/site-review`。Mac 上未提交的改动不会随之过去。已有远端项目就直接用它的目录，不要往同一位置再传一遍。

<a id="orca-files"></a>

#### 在 Orca 里找到刚才上传的首页

1. 在左侧 **Projects** 的添加项目菜单里先选主机 **studio-vps**，再浏览服务器上的目录。打开上一段打印出来的完整路径，例如 `/home/dev/work/site-review`。普通文件夹出现 **Open as Folder** 时选它。Git 项目可以用 **Add Repo** 打开已有仓库。
2. 点开这个项目，在右侧 **Files** 找到 `index.html`，单击就能看内容。对照一下首页的旧标题。如果看到了 Mac 的 `/Users/…` 路径，先回去重选主机。
3. 在这个工作区选中终端区域，按 [⌘T 新建终端](https://orca.dev/docs/terminal#shortcuts)。选择普通终端，下一步再在这里启动 Claude。

![Orca 桌面版左侧项目区、中间终端和编辑器、右侧文件树](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/orca-editor.png)

*图 1.18　[Orca 官方工作台实图](https://orca.dev/docs/first-session#1-add-a-repository) · 图里打开的是 AGENTS.md。用同样的方法在右侧点自己的 index.html。*

**Orca 远端终端**　运行下面三行，确认哪台机器、哪个目录、哪份文件。

```bash
hostname
pwd
ls -l index.html
```

**检查结果**　主机名和第一步一致，目录与上传时打印的一样，文件也在。Git 仓库旁的加号可能[新建另一份工作目录](https://orca.dev/docs/first-session#2-create-a-worktree)。如果 `pwd` 不同，先选回原目录，否则你修改和下载的可能是两份代码。

**能直接拖吗？** [Orca 文件说明](https://orca.dev/docs/editing/file-explorer#external-drag-drop)区分两种动作。把文件拖进右侧 Files 树是复制，拖进 Agent 终端通常是把路径放进输入框。官方明确写了 SSH 工作区支持拖放上传。本文用的是配对的 Remote Orca Server，所以主线用 `scp`，传完再从 Files 核对。

### 第五步　付哪笔钱，Claude Code 才能在 Orca 里用？

<a id="claude-pay"></a>

#### 为什么同一款 Visa 卡，网页付款被拒，手机内购却可能成功？

以招商银行全币种 Visa 为例，直接在 Claude 网页刷卡或在 Safari 里用 Apple Pay 付款，都出现过被拒的情况。同款卡绑定到 Google Play 后，也有在 Android 版 Claude 里订阅成功的案例。

**付款前，先看结账页上是谁在收款。** [网页订阅由 Claude 收款，手机内购由 Google Play 或 App Store 结算](https://support.claude.com/en/articles/8325618-paid-plan-billing-faqs)。各家接受的付款方式不同。

> **如果你人在中国大陆，先别为订 Claude 花钱办卡、充礼品卡或买主机。** 中国大陆目前不在 [Anthropic 支持地区](https://www.anthropic.com/legal/supported-regions)内。海外卡、美区 Apple 账户、商店扣款成功或海外 VPS 都不会改变使用资格。

**刷国内卡会直接封号吗？** 中国大陆发行的银行卡不符合 Claude [网页直付的发卡地要求](https://support.claude.com/en/articles/9402418-why-was-my-card-declined)。看到 `Card declined` 只能确定这笔付款被拒，不能据此判断账号已停用。收到停用邮件时，按[官方申诉流程](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)申请复核。

**本人和所在组织都符合使用条件，再选一条。** 已有订阅或公司席位，先到 [Claude 账单页](https://claude.ai/settings/billing)或原商店核对。有 Claude Code 权限就[直接去 Orca 登录](#claude-login)。

[① Android · Google Play](#pay-android)  [② 海外银行卡 · 网页](#pay-web)  [③ iPhone · App Store](#pay-ios)

<a id="pay-android"></a>

#### ① Android　用 Google Play 订阅

**一定要有海外银行卡吗？** 先看 Google Play 结账时列出了哪些付款方式。国内发行的 Visa 卡有过内购成功的案例，但能绑卡不代表能完成这笔付款，首次订阅成功也不保证下个月能续上。

1. **查商店地区。** 在 Play 商店点头像 → 设置 → 常规 → 账号和设备偏好设置 → 国家/地区和个人资料。[Google 要求](https://support.google.com/googleplay/answer/7431675?hl=zh-Hans)设置新地区时本人要在那里，并有当地可用的付款方式。
2. **查能用什么付。** 回到头像 → 付款和订阅 → [付款方式](https://support.google.com/googleplay/answer/4646404?co=GENIE.Platform%3DAndroid&hl=zh-Hans)。查看本人可用的选项。手机上登了多个 Google 账号，先记住准备用来付钱的那一个。

![Google Play 付款方式菜单中的 Add credit or debit card 选项](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/pay-play-method.png)

*图 1.19　[Google 官方操作演示](https://support.google.com/googleplay/answer/4646404?co=GENIE.Platform%3DAndroid&hl=zh-Hans)截帧 · 图中这一项用来添加信用卡或借记卡。到这里还没订阅 Claude。*

3. **在 Claude 里下单。** 从 [Google Play](https://play.google.com/store/apps/details?id=com.anthropic.claude) 打开 Anthropic 发布的 Claude，用以后在 Orca 里要用的 Claude 账号登录。展开侧栏，点底部头像或齿轮 → Settings → **Want more Claude? → Upgrade → Pro**。选月付或年付，点 **Get Pro plan**。看到 Claude Pro 卡片的版本可[直接从卡片进入](https://support.claude.com/en/articles/9612892-how-do-i-sign-up-for-claude-pro-on-claude-for-android)。
4. **看清订单再确认。** 手机上登录了多个 Google 账号时，先核对付款弹窗里显示的是哪一个。再检查付款方式、金额、币种和续费日。付完回到[订阅列表](https://play.google.com/store/account/subscriptions)找 Claude。支付失败时按 [Google 的排查步骤](https://support.google.com/googleplay/answer/1267137?hl=zh-Hans)处理。

![Google Play 中文帮助页中的预算与历史记录入口](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/pay-play-orders.png)

*图 1.20　[Google 订单查询说明](https://support.google.com/googleplay/answer/2850369?hl=zh-Hans) · 「预算与历史记录」查这笔钱有没有付成，「订阅」查下一次什么时候扣钱。*

**还没到续费日，卡上怎么就冻结了 20 美元？** 比如 11 月 3 日到期，11 月 1 日银行就可能显示一笔冻结款。这可能是 [Google Play 的续费预授权](https://support.google.com/googleplay/answer/2476088?hl=zh-Hans)。先对照商店订单和银行账单，确认是否已正式扣款，避免重复订阅。

**付款成功后，账号仍可能被停用。** 如果在下次续费前收到停用邮件，先核对 Claude 账号状态，再到 Google Play 查看是否仍会自动续费。仅凭付款和停用的先后顺序，无法判断停用原因。

已在商店看到订阅？[回到 Orca 核对账号](#pay-check)。

<a id="pay-web"></a>

#### ② 海外银行卡　在 Claude 网页直接订阅

**有海外卡，还要核对哪两项？** 按[网页支付要求](https://support.claude.com/en/articles/9402418-why-was-my-card-declined)，发卡国家或地区、账单国家或地区都必须受支持，两者还要相符。地址要和银行留档一致。只看 Visa 或 Mastercard 标志，判断不了这张卡能否使用。网页接受信用卡和借记卡，不要求一定是美国卡。

1. **选套餐。** 在自己的浏览器用准备登录 Claude Code 的账号打开 [Upgrade plan](https://claude.ai/upgrade)。以 [Pro](https://support.claude.com/en/articles/8325609-how-do-i-sign-up-for-the-pro-plan) 为例，点 **Get Pro plan**，选月付或年付。示例标价是月付 20 美元，年付一次收 200 美元。需要 [Max](https://support.claude.com/en/articles/11049752-how-do-i-sign-up-for-the-max-plan) 时，在 Billing 找 **Upgrade to Max**。
2. **完成验证。** 填写本人有权使用的卡和真实账单地址。核对币种、税费、本次扣款和下次续费时间，再点 **Subscribe**，按发卡行要求完成验证。支付资料只填在结账页。
3. **查发票。** 回到 [Billing](https://claude.ai/settings/billing) 确认套餐已生效。打开 **Invoices → View**，核对账号、周期和实付金额。被拒就对照发卡地、地址和银行验证结果，向发卡行查询原因。

![Claude 官方已遮挡的付款方式表单，展示姓名、国家或地区与账单地址的输入位置](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/pay-method.png)

*图 1.21　[官方账单资料示例](https://support.claude.com/en/articles/8325618-paid-plan-billing-faqs#h_22c34a8a53) · 图中是修改已保存的付款方式，所以按钮叫 Update。首次订阅看 Subscribe。国家或地区按本人真实资料填写。*

![官方升级账单中旧套餐抵扣、税费、余额抵扣与实付金额](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/pay-invoice.png)

*图 1.22　[官方发票示例](https://support.claude.com/en/articles/16607638-understanding-your-pro-max-or-ultra-plan-invoices#h_681c6c3327) · 这是一笔中途升级。100 美元减去 14.74 美元未使用的旧套餐，加税 6.82 美元，再抵扣 82.24 美元余额，最后应付 9.84 美元。读最后一行 Amount due。*

已在网页看到套餐？[回到 Orca 核对账号](#pay-check)。

<a id="pay-ios"></a>

#### ③ iPhone　用 App Store 订阅

**订阅 Claude 一定要用美区 Apple 账户吗？** 不一定。先看[你所在地区支持哪些付款方式](https://support.apple.com/zh-cn/111741)。如果用的是美区礼品卡，就需要美区 Apple 账户。[礼品卡不能跨区兑换](https://support.apple.com/zh-cn/108285)，中国大陆区账户无法兑换美区卡。

**用 Apple Pay 买完礼品卡，为什么 Claude 还显示 Free？** 这笔钱买的是礼品卡。兑换后，钱才进入 Apple 账户余额。接下来还要在 Claude App 里确认订阅，才能开通套餐。[有些购买即使有余额也需要登记信用卡](https://support.apple.com/zh-cn/118245)，部分订阅不能用余额支付。买卡前先核对这些条件。

1. **看商店账号。** 在 iPhone 上打开设置 → 姓名 → 媒体与购买项目，核对用于 App Store 的账号和[国家/地区](https://support.apple.com/zh-cn/118283)。回到姓名下的「[付款与配送](https://support.apple.com/zh-cn/118429)」，确认付款方式有效。已经有商店接受的付款方式，可以跳过兑换。

![iPhone 设置中付款与配送和订阅两个相邻的入口](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/pay-ios-settings.png)

*图 1.23　[Apple 设置示例](https://support.apple.com/zh-cn/118428)局部 · 付款前看上面一行「付款与配送」，付完看下一行「订阅」。*

2. **可选，兑换同区礼品卡。** 在 App Store 点右上角头像 → [兑换代码](https://support.apple.com/zh-cn/118242)，按提示完成兑换。看到余额增加，只说明钱到了 Apple 账户。此时 Claude 仍可能是 Free。

![App Store 账户页底部的兑换代码按钮](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/pay-ios-redeem.png)

*图 1.24　[Apple 兑换示例](https://support.apple.com/zh-cn/118242)局部 · 中间的「兑换代码」用于已有礼品卡。左侧「充值」会发起另一笔操作。*

3. **在 Claude 里确认订阅。** 在当地 App Store 找到 [Claude by Anthropic（链接为美区示例）](https://apps.apple.com/us/app/claude-by-anthropic/id6473753684)，登录准备用于 Claude Code 的账号。侧栏左下角头像或齿轮 → Settings → **Get more Claude → Upgrade → Get Pro plan**。按 [Claude 的 iOS 说明](https://support.claude.com/en/articles/9266495-how-do-i-sign-up-for-claude-pro-on-the-claude-app-for-ios)核对 App Store 确认单上的价格和周期再授权。
4. **核对续费。** 设置 → 姓名 → [订阅](https://support.apple.com/zh-cn/118428) → Claude，查看到期或续费日。查已付款项可打开[购买记录](https://support.apple.com/zh-cn/118212)。

**余额不够，下个月还会扣卡吗？** 有可能。比如一笔 20 美元的 Pro 续费，Apple 先扣了 2.01 美元账户余额，又从绑定的卡上扣了 17.99 美元。按 [Apple 的扣款顺序](https://support.apple.com/zh-cn/118244)，余额不足时系统可能继续尝试主要付款方式。想停订，请到「订阅」里取消。

<a id="pay-check"></a>

#### 付完以后，Orca 里到底登哪个账号？

我会先在 Claude App 或网页确认套餐已生效，记下 **Claude 账号和工作区**。比如用 Google 账号 A 付了钱，当时登录 Claude 用的是账号 B，那就用 A 查订单，用 B 登录 Claude Code。苹果内购也是同理。回到 [Orca 的远端终端](#claude-login)，用刚才开通权益的 [同一 Claude 账号](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan)授权，输入 `/status` 核对。订阅用户可以跳过下面的 API 充值。

如果商店已显示订阅，Claude 仍显示 Free，先核对当时登录的是哪个 Claude 账号。确认已入账仍无权益，保留订单号联系[官方支持](https://support.claude.com/en/articles/9015913-how-to-get-support)。不要换个入口再付一次。[查账、取消和退款](#billing)

<a id="api-billing"></a>

#### 只有选择按 API 用量结算，才看这段

打开 [Claude Console → Billing](https://platform.claude.com/spending/billing)，核对组织。预付费组织由 Admin 或 Billing 角色点击 **Buy credits**，输入金额，确认后在同页核对可用余额。先看清是否启用了自动充值。签约按月开票的团队按组织约定执行。

![Claude Console 官方文档的 Buy credits 操作顺序](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/pay-credits.png)

*图 1.25　[官方充值说明](https://support.claude.com/en/articles/8977456-how-do-i-pay-for-my-claude-api-usage#h_577017c8b8) · 这是操作说明截图。自行购买的预付费额度和某些套餐赠送的[每月 API 额度](https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans)用途不同，后者不抵扣交互式 Claude Code 会话。*

<a id="claude-login"></a>

#### 在刚才的 Orca 远端终端装好 Claude Code

先输入 `claude --version`。有版本号就跳过安装。新机器按[官方快速入门](https://code.claude.com/docs/en/quickstart)下载 Linux 脚本。我把安装脚本放在临时目录，免得最后跟网页一起打包带回去。

**Orca 远端终端**　查看脚本时按 `q` 退出。确定要安装后，在同一个终端执行下一段。

```bash
installer="$(mktemp)" &&
  curl -fsSL https://claude.ai/install.sh -o "$installer" &&
  less "$installer"
```

```bash
bash "$installer" && "$HOME/.local/bin/claude" --version
```

新开一个远端终端，再运行 `claude --version`。找不到命令时，按[官方安装排错](https://code.claude.com/docs/en/troubleshoot-install)检查 PATH。接下来回到刚才上传的首页目录。

**Orca 远端终端**　这段只显示可能影响计费的变量名，不会显示密钥内容。

```bash
cd "$HOME/work/site-review" && pwd
env | cut -d= -f1 | grep -E '^ANTHROPIC_(API_KEY|AUTH_TOKEN|BASE_URL)$'
```

第二行没有输出，说明当前终端没导出这三项，仍要在登录后核对实际授权。如果出现 `ANTHROPIC_API_KEY`，它可能使请求[走 API 账单](https://support.claude.com/en/articles/12304248-manage-api-key-environment-variables-in-claude-code)。其他两项可能来自团队网关。先确认配置是谁设置的，不要擅自改团队环境。

1. 确认 `pwd` 是刚才的目录，输入 `claude`。只信任你了解的项目。按[首次登录提示](https://code.claude.com/docs/en/quickstart#step-2-start-your-first-session)在自己的浏览器授权。远端没有弹出浏览器时，在自己的浏览器打开终端提供的登录地址，按提示回到原终端完成授权。
2. 用订阅时，登录[已开通套餐的 Claude 账号](#pay-check)。手机内购时，商店扣款账号和 Claude 账号可能不同。走预付费时选择相应的 Console 组织。曾经走 Console、现在想换回订阅，可以在 Claude Code 里输入 [`/login`](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan)。不要把登录链接、验证码或密钥发给别人。
3. 在 **Claude Code 对话框** 输入 `/status`，检查认证来源和组织。想用订阅却看见 API Key 或陌生网关，就先停在这里，核对[认证及网关设置](#gateway)。

**检查结果**　在 `/status` 里确认当前工作区和计费方式符合预期。用订阅时核对 Claude 账号，用 API 时核对所属组织。确认后再发第一条会消耗额度的请求。

### 第六步　在 Orca 里让 Claude 只改一句，立即预览

这时我会在 Orca 里留两个终端。第一个终端里已经运行着 Claude Code，用它提要求。第二个用来预览和检查文件。两边打开的是同一个服务器目录。

**先让 Claude 找对地方。** 在第一个终端的 Claude Code 对话框里发下面这句话。

> 只读当前目录下的 index.html。找出首页首屏的主标题，告诉我原文和对应的 HTML 标签。先不要改文件，不要运行命令。如果有多个候选，列出来等我选。

回到右侧 **Files → index.html**，核对它给出的原文。如果对不上，先核对 `pwd` 和实际打开的文件。若对得上，再发下一条，按自己的产品替换目标标题。

> 只把刚才确认的那一个主标题改成「我做的产品和开发笔记」。保留原来的标签、样式和链接。不要改浏览器标签页的 title、其他文案和任何别的文件。改完给我看原句和新句。

看到编辑请求时，先看文件名和改动范围再确认。右侧的[编辑器](https://orca.dev/docs/editing/monaco)里能直接查看文件。用 Git 的读者也可以在 **Source Control** 里点开改动看差异。

**Orca 远端终端**　在工作区里按 `⌘T` 打开第二个普通终端，别把下面的命令发进 Claude 对话。这里假设首页是普通 HTML，目录里只有准备预览的网页文件。

```bash
cd "$HOME/work/site-review" &&
  python3 -m http.server 8000 --bind 127.0.0.1
```

保留这个窗口。命令在服务器本机启动[临时预览](https://docs.python.org/3/library/http.server.html#command-line-interface)，不要对公网开放。要是自己的项目用 React 或 Vue，就按项目 README 的启动命令运行，使用它实际打印的端口。

**Mac 的 Orca 桌面版**　打开 **Settings → Browser → Remote server workspaces**，选择 **Server (streamed)**。回到这个项目，按 `⌘⌥B` 打开右侧浏览器，在新标签页里输入 `http://127.0.0.1:8000/`。

![Orca 远端工作区的网页渲染方式选项](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/orca-rendering.png)

*图 1.26　[Orca 浏览器设置](https://orca.dev/docs/browser/overview#remote-workspaces) · 切换只对新标签页生效。本文使用配对服务器，这两种模式下网页请求都经过远端，选项决定由哪台机器绘制页面。*

为什么同一个地址放到 Mac 自带的 Safari 里可能打不开？`127.0.0.1` 指向发起访问的那台机器。在配对的 Orca 工作区里能访问 VPS 自己的预览服务，直接粘到本机 Safari 通常找的是 Mac 自己。

**检查结果**　主标题变成「我做的产品和开发笔记」，网页标签名、按钮和链接仍是原样。刷新时，第二个终端出现首页的访问记录。如果页面没变，先核对浏览器所属的工作区和端口。确认完在第二个终端按 `Ctrl+C` 停止临时预览，保留 Orca 服务。

### 第七步　把改好的首页拿回 Mac，确认只动了这一句

<a id="file-return"></a>

#### 方法一，直接用 Orca 下载

在 **Mac 的 Orca 桌面版** 进入刚才的远端项目，右侧 **Files → 右键 index.html → Download**。保存到「下载」里新建的空文件夹，先别覆盖原稿。如果要拿回整个目录，右键文件夹找 **Download Folder**。只有支持递归传输的连接才会出现这个选项，网页客户端没有这个下载入口。

![Orca 官方文档中的远程文件 Download 和目录 Download Folder](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/orca-download.png)

*图 1.27　[Orca 下载说明](https://orca.dev/docs/editing/file-explorer#download-ssh--remote) · 找不到按钮时先确认用的是桌面版、打开的是远端文件。如果菜单里仍然没有，就用下一种办法。*

#### 方法二，用同一个 SSH 别名取回并对比

**Mac 本机终端**　回到没有登录服务器的窗口。注意，这回 `studio-vps:` 写在前面，表示从 VPS 下载。每次都在下载目录新建一个文件夹，不改最初的文件。

```bash
out="$(mktemp -d "$HOME/Downloads/site-review.XXXXXX")" &&
  scp studio-vps:work/site-review/index.html "$out/index.html" &&
  printf '新文件保存在 %s\n' "$out/index.html" &&
  diff -u "$HOME/Documents/site-review/index.html" "$out/index.html"
```

[`diff -u`](https://man.openbsd.org/diff) 输出里，跳过 `---` 和 `+++` 开头的文件名。下面以原标题「我的主页」为例，减号是旧行，加号是新行。

```diff
-<h1>我的主页</h1>
+<h1>我做的产品和开发笔记</h1>
```

如果出现一大片其他改动，先保留 Mac 原稿，在 Orca 里逐项核对。完全没有输出且没有报错，说明两个文件内容相同。差异符合预期，再把新文件放回自己的项目，按平时的方式提交、测试或发布。**浏览器里预览成功并不会自动更新你的网站。**

如果需要拿回完整目录，在同一 Mac 终端执行 `out="$(mktemp -d "$HOME/Downloads/site-copy.XXXXXX")" && scp -r studio-vps:work/site-review "$out/" && open "$out"`。先确认远端目录里仍然只有允许带回的文件。长期维护的 Git 项目，我更愿意在远端检查差异、提交到自己的分支，再在 Mac 拉取同一分支，避免两边同时覆盖。

<a id="daily-use"></a>

#### 下次打开电脑，哪些步骤还要做？

第一次是从 **Mac 原稿 → VPS 副本 → Orca 里修改和预览 → 下载到新目录 → 对比后采用**。日常使用不必每次重新购买、配对或上传。决定好哪边是最新版，后续只在那一份上继续。

如果打算长期使用，可以把前台运行的 Orca 改成后台服务。先确认文件已保存、重要任务已结束，再回到第四步一直留着的 **SSH 窗口**，按 `Ctrl+C` 停止前台 Orca。这里停止的是工作台服务，和第六步停止预览是两件事。保持同一普通用户登录。

先预览后台服务的配置。看 `ExecStart` 那一行，确认 `--bind` 和 `--pairing-address` 后面都是第二步记下的私网 IP，端口是 6768。若当前版本不支持这些参数，先更新 Orca，或继续用第四步的前台模式。

```bash
TS_IP="$(tailscale ip -4)" && test -n "$TS_IP" &&
  orca-ide serve service install --port 6768 --bind "$TS_IP" \
    --pairing-address "$TS_IP" --refuse-public --dry-run
```

确认后再安装。Linux 上如果提示 `lingering is off`，退出登录后用户服务可能停止。需要登出后继续运行且有相应权限时，用同一用户执行 `loginctl enable-linger`，再检查服务状态。这个设置会影响该用户的所有 systemd 用户服务。

```bash
TS_IP="$(tailscale ip -4)" && test -n "$TS_IP" &&
  orca-ide serve service install --port 6768 --bind "$TS_IP" \
    --pairing-address "$TS_IP" --refuse-public
orca-ide serve service status
```

![Orca 后台服务的安装与状态检查](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/orca-service.png)

*图 1.28　[后台服务](https://orca.dev/docs/remote-servers#orca-serve-as-a-service) · 确认状态是运行中。服务日志不会显示配对链接，Linux 上命令名仍用 orca-ide。*

在 Mac 的 Orca 重新连接 `studio-vps`。若要新增自己的客户端，在 VPS 的窗口里用 `orca-ide pair --address "$TS_IP"` 生成新链接。若刚换过窗口，先执行 `TS_IP="$(tailscale ip -4)"`。参见[重新配对](https://orca.dev/docs/remote-servers#pair-without-restarting-the-server)和[服务参数](https://github.com/stablyai/orca/blob/main/src/cli/server/serve-service.ts#L258-L276)。

**检查结果**　我在 Mac 里保留了原件和改后版本，差异只有确认过的标题。下次先确认两端的 Tailscale 在线。如果用的是前台模式，之前的 SSH 窗口已关闭且 Orca 服务已停止，就先按[第四步](#orca-pair)重新启动服务。后台服务仍在运行时可以直接连接。打开 Orca 里的 `studio-vps`，选原来的项目，核对 `pwd`，再启动 `claude`。如果要重新看网页，在另一个远端终端启动预览即可。

**哪一步卡住，就查哪一段。**

| 你看到的情况 | 我会先去哪里看 |
| --- | --- |
| 只有工作台连不上 | 先看[直连与中转](#relay-check)，再看[第四步前台窗口](#orca-pair)或后台模式的 `orca-ide serve service status` |
| 传完文件却找不到 | 对照[Files 和远端终端](#orca-files)的 `pwd`，核对主机与目录。如果开了新 worktree，先看原目录 |
| 工作台正常，只有模型报错 | 先看 `/status`，然后查[网关、权限和用量](#gateway)与[服务状态](https://status.claude.com/) |
| 已扣费却没有相应权益 | 看[主机订单](#vps-pay)和[Claude 账单](#claude-pay)，分清主机、Claude 订阅、API 或第三方平台 |
| 收到明确的停用通知 | 保存提示和请求编号，按[官方申诉流程](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)处理 |

这就是我推荐这套组合的原因。即使账号暂时用不了，今天改过的代码在哪里、哪项测试没通过、下一步要做什么，我都能说清楚。

**还有哪些选择？** 把刚才这套算在内，我一共试过八种。下面留了另外七套的详细步骤和两份排查说明，按需展开即可。想先比较优缺点，直接看[文末的八种方案横评](#comparison)。

<a id="goldcage"></a>
<details>
<summary>02　GoldCage 双容器，隔开桌面与开发工具</summary>

## 02　GoldCage 双容器，按需调用 Mac 算力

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

![GoldCage 的项目树，根目录是 Compose 和环境文件，proxy 子目录是网络配置](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/gold-files.png)

*图 2.1　[项目文件清单](https://github.com/jidouqie/goldcage#目录结构) · 先找到 compose.yaml 和 proxy 两处。Finder 默认隐藏点号开头的文件，可以按 Command + Shift + 句号。*

### 第二步　把构建端口和桌面端口填对

打开已有网络客户端的端口设置，找 **HTTP** 和 **SOCKS5**。如果显示 Mixed Port，两个地方就用同一个端口。没有可用代理时先停在这里，GoldCage 不提供上游网络服务。

1. 在 Mac 的文本编辑器里打开 [proxy/sing-box.json](https://github.com/jidouqie/goldcage/blob/main/proxy/sing-box.json.example)。在 `outbounds` 第一项，把 `server_port` 改成 **SOCKS5** 端口，填数字。客户端在这台 Mac 上时，保留 `host.docker.internal`。
2. 打开根目录的 [.env](https://github.com/jidouqie/goldcage/blob/main/.env.example)。修改已有的 `PROXY_URL` 和 `BOX_HOSTNAME` 两行。下面假设 HTTP 端口是 7890。机器名称用你能认出的项目名。
3. 如需共享代码，先在 Mac 建好项目文件夹，只填写 `CODE_DIR` 的绝对路径。其他目录留空。容器可以改写挂载的文件，请先提交或备份项目。

```text
PROXY_URL=http://host.docker.internal:7890
BOX_HOSTNAME=studio-dev
```

![网络模板中代理服务器地址和 server_port 的位置](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/gold-port.png)

*图 2.2　[GoldCage 代理配置](https://github.com/jidouqie/goldcage#2-配置代理必做) · 图中 7890 只是示例。若 HTTP 为 7890、SOCKS5 为 7891，这张图填 7891，.env 里填 7890。*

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

![上游手动部署使用的建卷、构建、后台启动三条命令](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/gold-build.png)

*图 2.3　[手动部署顺序](https://github.com/jidouqie/goldcage#3-构建并启动) · 第一次会下载镜像。构建阶段下载失败，检查 Docker 自身的网络与 HTTP 代理。用默认模板和上面的主机名在 Docker Compose v2.37.1 检查，服务名为 net 和 desktop。启动情况以你机器上的 ps 为准。*

### 第四步　打开桌面，再从里面检查网络

1. 在这台 Mac 的 Chrome 或 Edge 地址栏输入 `http://127.0.0.1:3000`。如果改过 `DESKTOP_PORT`，用新端口。看到 Linux 桌面后，在**桌面内的终端**执行 `box-check`。
2. 在桌面内打开浏览器和 [Claude 服务状态页](https://status.claude.com/)。若页面打不开，回到 Mac 运行下面的命令，先看 `net` 的日志，再查 SOCKS5 端口。若连桌面都没有，先看 `docker compose ps` 及 `desktop` 的日志。
3. 确认应用来源、权限和账号资格后再登录。在桌面里新建一个无敏感信息的文件，在 Mac 上执行 `docker compose restart desktop`，重开后核对文件是否保留。不要把含有登录数据的卷发给别人。

```bash
docker compose logs --tail=50 net
docker compose logs --tail=50 desktop
```

![项目指定从本机浏览器打开回环地址的说明](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/gold-open.png)

*图 2.4　[浏览器入口](https://github.com/jidouqie/goldcage#3-构建并启动) · 在本机打开这个地址，无需对公网开放 3000。只想隔开桌面的读者到这里就完成了。*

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

![容器内配置 hostrun 时宿主机用户名参数的位置](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/gold-hostrun.png)

*图 2.5　[可选的 SSH 对接](https://github.com/jidouqie/goldcage#可选进阶对接宿主机满血性能hostrun) · 先用只读命令验证目录和操作系统，再运行实际构建。*

**检查结果**　桌面能重开，文件仍在。启用 hostrun 后，`pwd` 应对应 Mac 上的项目目录，`uname -s` 应返回 `Darwin`。结束使用可在 Mac 执行 `docker compose stop`。不再需要宿主执行时，单独撤销对应公钥。

[回到八种方案横评](#comparison) · [回到七步主教程](#orca)

</details>

<a id="parallels"></a>
<details>
<summary>03　Parallels + hostrun，保留原生 macOS 工作流</summary>

## 03　Parallels 里用 macOS，hostrun 把任务送回真机

**如果需要 macOS 应用，又不想在虚拟机里装两份编译环境，选这一条。** 下面以 Apple 芯片 Mac 为例。项目文件在真机，虚拟机读写共享目录，编译由真机完成。共享文件与 SSH 都会缩小隔离范围。

### 第一步　新建一台能正常关机、开机的 macOS 虚拟机

安装 [Parallels Desktop](https://www.parallels.com/products/desktop/)。点菜单栏图标 → Control Center → 右上角 **+** → Continue。在 Free Systems 一行选 **Download macOS**，点 Download。完成安装，建立虚拟机自己的用户。在里面打开「关于本机」，确认需要的软件和系统版本兼容。不同版本的快照支持有差异，先做好独立的代码备份。

![Parallels 新建窗口，下方 Free Systems 中选 Download macOS](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/pd-new.png)

*图 3.1　[Parallels 安装说明](https://kb.parallels.com/en/125561) · 看窗口下方的苹果图标。自动安装通常下载和宿主机相同的 macOS 版本。*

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

![上游项目的虚拟机与物理机共享路径示意图](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vm-share.png)

*图 3.2　[共享原理](https://github.com/jidouqie/claude-vm-hostrun) · 图中 Home 表示共享整个主目录。下面改用只共享 code 的示例。两个系统看到的路径不同，但改到的是同一个文件。*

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

![上游快速开始中首次执行 setup-vm 后需要安装公钥并重跑](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vm-setup.png)

*图 3.3　[项目快速开始](https://github.com/jidouqie/claude-vm-hostrun#快速开始新虚拟机) · 图里用的是共享主目录的默认路径。共享单个文件夹时保留正文里的 --map。*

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

![hostrun 用法示例，前缀决定构建在哪台机器上执行](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vm-task.png)

*图 3.4　[hostrun 用法](https://github.com/jidouqie/claude-vm-hostrun#hostrun-用法) · 项目本来用 npm 构建时，在已信任的项目目录里执行 hostrun npm run build。其他项目按自己的构建方式来。*

**检查结果**　第一条路径在 `/Volumes/` 下，第二条指向真机的 `/Users/…/code`。虚拟机更新或恢复后找不到文件，先检查挂载，再按[恢复说明](https://github.com/jidouqie/claude-vm-hostrun/blob/main/NEW-VM.md)重新检查。虚拟机回滚不会恢复真机上被修改的代码。

[回到八种方案横评](#comparison) · [回到七步主教程](#orca)

</details>

<a id="native"></a>
<details>
<summary>04　本机与静态 IP，理清应用和终端各自的设置</summary>

## 04　本机环境清理与独享静态 IP

**在 Mac 上，浏览器能用，终端却接了另一个网关，怎么办？** 能实际查证的是浏览器资料、网络路径、凭据来源和账单。没有可核验的固定等待天数或聊天次数。

### 第一步　分开浏览器资料，找出旧配置

在 Safari 中打开 **设置 → 描述文件**，新建工作描述文件，选一个和日常窗口不同的颜色。在该窗口核对当前账号。然后在 Mac 终端运行下面的命令，只显示已设置的变量名。在 Claude Code 输入 `/status`，核对当前组织和认证来源。

```bash
env | cut -d= -f1 | grep -Ei '^(all_proxy|https?_proxy|no_proxy|anthropic_base_url|anthropic_auth_token|anthropic_api_key)$'
```

如果看到意外的网关，先备份你自己的终端配置，查清哪条配置在启动时生效。暂时退出旧账号，用本人账号重新授权。不要整目录删除 `~/.claude` 或批量清空钥匙串。

![苹果官方示例中的 Safari 不同描述文件](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/safari.png)

*图 4.1　[Apple 浏览器描述文件](https://support.apple.com/zh-cn/105100) · 浏览器能分开 Cookie 和历史记录。终端还需单独查[环境变量](https://code.claude.com/docs/en/network-config)。*

### 第二步　判断是否真的需要额外买静态地址

有固定办公出口且符合业务要求时，跳过购买。需要为自己的系统配置固定来源地址时，在 [Webshare 静态产品页](https://www.webshare.io/static-residential-proxy)看 **Static Residential**，再核对共享级别。

- **Private** 仍可能和其他客户共用。只有 **Dedicated** 标为独享。静态 ISP 地址与放在民宅的实体机器也不同。
- 点开[独享套餐](https://www.webshare.io/dedicated-static-residential-proxy)，看最低购买数量、可用流量、自动换址和本期总额。每 IP 折算价乘以数量之后，才接近实际账单。确认有固定出口的需要再下单。

![Webshare 的 Private 和 Dedicated 两种共享范围](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/static-buy.png)

*图 4.2　[厂商对共享级别的定义](https://help.webshare.io/en/articles/8625115-what-types-of-static-residential-proxies-do-you-have) · 看两处 Sharing。需要单人独享时选 Dedicated。*

### 第三步　把自己的代理资料填到本地客户端

以 Mac 上已有的 Clash Party 配置为例。先导出当前配置作备份。从服务商的[控制台](https://dashboard.webshare.io/)进入 Proxy List，选择 HTTP，记下主机、端口和本人连接资料。打开 [one-exit 覆写模板](https://github.com/wquguru/one-exit/blob/main/clash-party/override.yaml)，先读它会改动哪些域名的路由，确认都适用再导入。

在客户端点「覆写」→ 导入，选择核对过的模板。在 `Residential` 项下改下面四个占位值。端口应是实际数字。只在本机保存，关联到正在使用的配置，重启内核。模板还依赖已有的上游分组，如果 `Dialer-Res` 是空的，恢复之前的配置并检查分组。重新从 URL 更新可能覆盖自己填的值。

![one-exit 模板中 server、port、username、password 四个字段](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/one-fields.png)

*图 4.3　[项目字段对照](https://github.com/wquguru/one-exit#住宅-http-代理) · 这里填服务商端口。下一步使用本地客户端监听端口，两者通常不同。*

### 第四步　分别检查浏览器和命令行

先查客户端的本地 HTTP 或混合端口。假设为 7890，在 Mac 运行下面第一行，再在工作浏览器里打开[同一地址](https://ipv4.webshare.io/)。对照你自己配置的路由预期，避免把检测结果发到公开群。如果工具需要 HTTP 代理，可以在已核对、没有旧代理变量冲突的终端中使用第二行，只影响本次进程。

```bash
curl -fsS --max-time 10 -x http://127.0.0.1:7890 https://ipv4.webshare.io/
HTTPS_PROXY=http://127.0.0.1:7890 claude
```

![one-exit 的检查命令与本地 HTTP 代理地址](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/one-test.png)

*图 4.4　[网络检查示例](https://github.com/wquguru/one-exit#核对) · 地址对应检测站这一条请求。再到客户端的连接记录确认具体应用适用了哪条规则。*

**检查结果**　能解释浏览器、终端各自走哪条网络，`/status` 显示预期的服务。Claude Code 读取代理变量有[优先顺序](https://code.claude.com/docs/en/network-config#proxy-configuration)，只支持 SOCKS 的端口不适合直接填进 HTTP 变量。访问异常就先关掉新增覆写，恢复备份。

[回到八种方案横评](#comparison) · [回到七步主教程](#orca)

</details>

<a id="zenmux"></a>
<details>
<summary>05　ZenMux，给模型调用设预算</summary>

## 05　用 ZenMux 给 Claude Code 单独设一个预算

适合想在终端里使用 Claude Code、允许把项目上下文发给第三方网关，且已经确认自己有权使用目标模型的人。操作完成后，你能核对它连到了哪里、调用了哪个模型，以及这次从哪笔钱扣费。

ZenMux 会处理发给模型的内容。开始前先核对[服务协议](https://zenmux.ai/docs/terms-of-service)和上游模型适用条件。公司项目还要确认团队允许使用该网关。只用自己在 ZenMux 创建的密钥，切勿提交个人 Claude 凭据或项目机密。

### 第一步　先查想用的模型能否接入

打开已筛选 [Anthropic Messages 的模型列表](https://zenmux.ai/models?sort=newest&supported_protocol=messages)，在搜索框输入你要用的 Claude 型号。点开对应模型，在 Model Protocol Compatibility 下找 Anthropic API Compatible 的勾选标记，记下模型名、输入单价和输出单价。模型没列出或不支持该协议时，先别充值。

![模型详情中红框处应打勾](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-protocol.png)

*图 5.1　[官方示例](https://zenmux.ai/docs/zh/best-practices/claude-code.html#支持的模型) · 模型详情中红框处应打勾。*

[ZenMux 的协议筛选示例](https://zenmux.ai/docs/zh/best-practices/claude-code.html#支持的模型)

### 第二步　选一种付款方式，先核对余额

**少量使用可以选按量付费。** 登录 [Pay As You Go](https://zenmux.ai/platform/pay-as-you-go)，确认所在工作区，查看 Total Balance。账户已有足够余额可跳过充值。需要充值时点右上角 Top Up，选择金额，核对币种和付款渠道后再确认。官方[充值说明](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#手动充值)列出的最低金额是 5 美元，实际金额和可用支付方式以收银台为准。付款后回到同一页，确认余额到账。第一次测试可以先不开自动充值。

![Pay As You Go 页面左上显示总余额，右上是 Top Up](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-balance.png)

*图 5.2　[官方示例](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#第一步-登录控制台) · Pay As You Go 页面左上显示总余额，右上是 Top Up。*

**已有订阅或想按月使用，可以走另一条分支。** 打开[订阅定价页](https://zenmux.ai/pricing/subscription)，点套餐卡片的 View，搜索目标型号。Free 只支持 Studio Chat。Starter 标价每月 20 美元，部分型号会轮换。看到 PAYG Only 表示只能按量调用。确认可用再点 Get Starter 等按钮付款。进入[订阅管理](https://zenmux.ai/platform/subscription)，查看 5 小时窗口和每周剩余额度，在这里生成订阅专用 Key。检查 [Extra Usage](https://zenmux.ai/docs/zh/guide/subscription.html#extra-usage-超额自动切换)，如果只想花月费，保持关闭。拿到订阅 Key 后直接进入第四步。

![订阅卡片的 View 按钮可以查看实际支持的模型](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-sub.png)

*图 5.3　[官方示例](https://zenmux.ai/docs/zh/guide/subscription.html#第-2-步-—-点击卡片中的-view-按钮) · 订阅卡片的 View 按钮可以查看实际支持的模型。*

[套餐及配额说明](https://zenmux.ai/docs/zh/guide/subscription.html#套餐总览)

### 第三步　为按量付费的 Key 设置独立上限

回到 [Pay As You Go](https://zenmux.ai/platform/pay-as-you-go)。在 API Keys 一栏点右侧 **+ Create API Key**，用能辨认的名字，例如 `claude-code-personal`。创建后把密钥保存到自己的密码管理器里。

![API Keys 列表右上角的创建按钮，右侧还有 Details](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-keys.png)

*图 5.4　[官方示例](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#创建和管理-api-key) · API Keys 列表右上角的创建按钮，右侧还有 Details。*

在该行点编辑图标，打开 **Enable Limits**。在 Credit Limit 填入你愿意为这把 Key 花的总额度，按页面单位填写。在 Supported Models 确认第一步的型号可用，检查 Key Status 为 Enabled，再点 Save。图中的 No limit 表示仍未设上限。Credit Threshold 只负责提醒。

![Edit Key 弹窗里的 Enable Limits、Credit Limit 和 Save](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-limit.png)

*图 5.5　[官方示例](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#limits-限制配置) · Edit Key 弹窗里的 Enable Limits、Credit Limit 和 Save。*

[各项限额的区别](https://zenmux.ai/docs/zh/guide/pay-as-you-go.html#limits-限制配置)

### 第四步　安装并确认命令可用

打开 [Claude Code 官方快速入门](https://code.claude.com/docs/zh-CN/quickstart)，在安装一节选择操作系统对应的命令。Mac 已装 Homebrew 可以用 `brew install --cask claude-code`，Windows 已装 WinGet 可以用 `winget install Anthropic.ClaudeCode`。选一种即可。已有可用版本可以省去安装。

![官方快速入门提供原生安装、Homebrew 和 WinGet](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-install.png)

*图 5.6　[官方示例](https://code.claude.com/docs/zh-CN/quickstart) · 官方快速入门提供原生安装、Homebrew 和 WinGet。*

重开终端，执行 `claude --version`。显示版本号后再继续。找不到命令就先按快速入门检查 PATH。

![检查 claude 命令是否可用](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-version.png)

*图 5.7　[官方示例](https://code.claude.com/docs/zh-CN/quickstart) · 检查 claude 命令是否可用。*

### 第五步　在临时会话里接入网关

先在一个不含敏感资料的文件夹中打开终端。核对 [ZenMux 的 Claude Code 配置](https://zenmux.ai/docs/zh/best-practices/claude-code.html#配置原理说明)和 [Claude Code 的凭据类型](https://code.claude.com/docs/zh-CN/llm-gateway-connect)。这里用 `ANTHROPIC_AUTH_TOKEN` 接收 ZenMux 的 Key，网关地址填 `https://zenmux.ai/api/anthropic`。如果设备已有公司托管的网关设置，应按管理员配置使用。

![Claude Code 网关凭据对照表，ZenMux 使用第一行](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-auth.png)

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

![ZenMux 官方文档中的两项状态检查](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-status.png)

*图 5.9　[官方示例](https://zenmux.ai/docs/zh/best-practices/claude-code.html#步骤-3-验证连接状态) · ZenMux 官方文档中的两项状态检查。*

关闭状态页，输入 `/model` 选第一步核对过的型号。发一句“只回复数字 12，不调用工具，不读取或修改文件”。收到回复后，按量用户到 [API Keys](https://zenmux.ai/platform/pay-as-you-go) 点对应行的 Details，核对最新一条请求的时间、实际模型与费用。订阅用户到[订阅管理](https://zenmux.ai/platform/subscription)看用量变化。短请求也可能计费。

![订阅管理中分别查看当前 5 小时和本周用量](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/zm-windows.png)

*图 5.10　[官方示例](https://zenmux.ai/docs/zh/guide/subscription.html#第-3-步-管理订阅并获取-api-key) · 订阅管理中分别查看当前 5 小时和本周用量。*

只看到地址还不足以确认成功。若请求失败，身份错误先检查 Key 是否启用和计费类型，模型不可用先查套餐或 Key 的模型范围，额度不足则查窗口和余额。先查[连接验证方法](https://zenmux.ai/docs/zh/best-practices/claude-code.html#步骤-3-验证连接状态)，避免重复充值。

**检查结果**　发出一条请求后，模型、Key 和实际扣费记录能对上。

[回到八种方案横评](#comparison) · [回到七步主教程](#orca)

</details>

<a id="copilot"></a>
<details>
<summary>06　VS Code + Copilot，用现有团队席位开发</summary>

## 06　在 VS Code 里使用 Claude Agent，由 Copilot 计费

适合已经有 GitHub Copilot 订阅、想在编辑器中使用 Anthropic Claude Agent SDK 的人。全程只需登录有相应权限的 GitHub 账号，可省去安装 Claude Code CLI、Anthropic 扩展和填写 API Key 的步骤。以下配图来自 VS Code 官方公开示例。

### 第一步　安装桌面版，登录有 Copilot 权限的账号

从 [VS Code 官网](https://code.visualstudio.com/download)下载当前稳定版。Mac 将应用移入“应用程序”，Windows 运行下载的安装程序。已有 VS Code 可以直接更新。[1.109 版](https://code.visualstudio.com/updates/v1_109#_claude-agent-preview)首次预览这个入口，旧截图中的功能名和位置可能不同。

打开 VS Code，点标题栏 **Sign In**。也可以点左侧 Accounts → Sign in to use GitHub Copilot。选择 GitHub，在浏览器核对自己的账号并完成授权。返回编辑器，确认底部 Copilot 图标已启用。

![标题栏红框中的 Sign In](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vs-signin.png)

*图 6.1　[官方示例](https://code.visualstudio.com/docs/setup/copilot/#_set-up-github-copilot) · 标题栏红框中的 Sign In。*

[官方登录步骤](https://code.visualstudio.com/docs/setup/copilot/#_set-up-github-copilot)

### 第二步　先确认能否手选 Claude，还有多少额度

点底部状态栏的 Copilot 图标，查看已登录账号的套餐、已用额度和重置时间。图中的 **47% used** 表示已用 47%。如果已经有团队席位，先向管理员确认 Claude 模型及 Claude Agent 都已开放。

![Copilot 的月度额度面板，月份和用量为官方示例](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vs-usage.png)

*图 6.2　[官方示例](https://code.visualstudio.com/docs/agents/guides/optimize-usage#_monitor-your-usage) · Copilot 的月度额度面板，月份和用量为官方示例。*

[个人计费页](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing)列出的 Free 和 Student 只提供 Auto 自动选模。需要点名使用 Claude 时，先对照[账号支持的模型](https://docs.github.com/en/copilot/reference/ai-models/supported-models)确认权限。个人 Pro 标价每月 10 美元，含 1,000 点基础额度，另有浮动额度。当前文档列出的浮动额度为 500 点，可能调整。实际消耗取决于[模型和处理的 token](https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing)。只打算使用套餐内额度时，确认个人额外用量预算为 0。

### 第三步　新建一个会话

用 File → Open Folder 选择一个自己信任且可发给模型的项目。点标题栏 **Open in Agents**，或在命令面板搜索 `Chat: Open Agents window`。在新窗口点 New，选择目标项目文件夹，第一次发送前先停在输入框。

![VS Code 顶部 Open in Agents 按钮](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vs-open.png)

*图 6.3　[官方示例](https://code.visualstudio.com/docs/agents/quickstart#_2-build-the-app) · VS Code 顶部 Open in Agents 按钮。*

如果习惯右侧聊天栏，也可以打开 Chat，点右上的 **+** 新建会话。下一步以独立窗口为例，侧栏的布局略有不同。

![在编辑器的 Chat 侧栏新建对话](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vs-new.png)

*图 6.4　[官方示例](https://code.visualstudio.com/docs/agents/quickstart#_2-build-the-app) · 在编辑器的 Chat 侧栏新建对话。*

[查看两种界面的打开方式](https://code.visualstudio.com/docs/agents/quickstart#_2-build-the-app)

### 第四步　先选 Claude Agent，再选模型

在输入框附近找到 **Session Target**。它常显示为当前选项 Copilot。点开这个菜单，选择下拉列表中的 **Claude**。如果你已经发过消息，先新建会话再切换。

![红框是会话目标入口，展开后要点第二行 Claude](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vs-claude.png)

*图 6.5　[官方示例](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_select-a-harness) · 红框是会话目标入口，展开后要点第二行 Claude。*

[确认当前会话](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_identify-your-current-harness)。在编辑器里看聊天标题前缀，在 Agents 独立窗口里看输入框的提示文字，或悬停在左侧会话上。这里应显示 Claude。若仍是 Copilot，即便下一步选择 Claude 模型，也会继续由 Copilot 的执行框架处理任务。

菜单里完全找不到 Claude 时，先升级 VS Code，检查设置里的 `chat.agentHost.claudeAgent.enabled`。受组织管理的设备可能需要管理员允许，详见 [Claude 会话的启用条件](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_claude)。

### 第五步　选择由 Copilot 提供的 Claude 型号

点输入框旁的模型名。若同时出现 Anthropic 和 Copilot 两组，展开 **Copilot**，选择你有权使用的 Claude 型号。若只有一组，请确认当前模型来源为 Copilot。图中只示意分组的位置，型号会随账号和时间变化。

![模型菜单顶部标明 Copilot，下方列出可选的 Claude 型号](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vs-group.png)

*图 6.6　[官方示例](https://code.visualstudio.com/docs/agent-customization/language-models#_change-the-model-for-chat) · 模型菜单顶部标明 Copilot，下方列出可选的 Claude 型号。*

如果已有自备 API Key，选择 Anthropic 组会使用对应的凭据和账单。每次切换模型提供方时都应重新核对，详见[官方计费说明](https://code.visualstudio.com/docs/agents/run/agent-harnesses#_claude)和[模型选择器说明](https://code.visualstudio.com/docs/agent-customization/language-models#_change-the-model-for-chat)。

### 第六步　用一条只读问题核对本次消耗

在有公开 README 的项目里输入“只读 README.md，列出文档里写明的第一条启动命令并附小节名。没有就说未找到。不要执行命令或修改文件。”如需确认权限，仅允许本次读取这个文件。对照原文检查回答，并确认项目没有新增改动。

把鼠标停在回复上看这一轮的消耗，点输入框旁的上下文指示器可以查看会话累计用量。图中的 8% 指上下文占用，Session Cost 才是本次会话的费用。图中的 8% 指上下文占用，Session Cost 才是本次会话的费用。月度用量回到第二步的状态栏面板查看。短请求可能不足以让月度百分比产生明显变化。

![查看会话 token 和消耗的上下文入口](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/vs-context.png)

*图 6.7　[官方示例](https://code.visualstudio.com/docs/agents/guides/optimize-usage#_monitor-your-usage) · 查看会话 token 和消耗的上下文入口。*

[按单次回复、会话及整月核对额度](https://code.visualstudio.com/docs/agents/guides/optimize-usage#_monitor-your-usage)

**检查结果**　会话目标是 Claude，模型来源是 Copilot，能在同一账号看到会话和用量。

[回到八种方案横评](#comparison) · [回到七步主教程](#orca)

</details>

<a id="macmini"></a>
<details>
<summary>07　Mac mini + KVM，远程操作实体 Mac</summary>

## 07　北美家宽里的 Mac mini，接入硬件 KVM

**重启后 Mac 停在登录界面，远程桌面软件没有启动，这时怎么进去？** KVM 通过 HDMI 看画面，通过 USB 操作键盘和鼠标。即使 Mac 的远程桌面没运行，也有机会看到开机画面。最好先在身边完成接线和异地测试，再寄送。家中停电、断网或硬件卡死仍可能需要现场人员。

### 第一步　把视频线和控制线分别接上

按 [GL.iNet Comet Pro（GL-RM10）接线手册](https://docs.gl-inet.com/kvm/en/user_guide/gl-rm10/quick_setup_guide/#connect-devices)准备 Mac mini、KVM、HDMI 线、USB 数据线、网线和电源。先给 KVM 单独供电。

1. Mac mini 的 **HDMI 输出** → KVM 的 **HD IN**。若要保留现场显示器，再把 KVM 的 HD OUT 接显示器。
2. KVM 的 USB 控制口 → Mac 的 USB 口。选支持数据传输的线。Mac 和 KVM 接到同一路由器，优先有线。路由器可以选 Flint 2，手里已有合适的也可以直接用。
3. 需要防短时断电时，把光猫、路由器、KVM 和 Mac 一起计入 UPS 负载。寄放前和现场人员约定断网时如何恢复。

![Comet Pro 官方硬件图，视频输出应接 HD IN](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/kvm-hd.png)

*图 7.1　[HDMI 接线图](https://docs.gl-inet.com/kvm/en/user_guide/gl-rm10/quick_setup_guide/#connect-devices) · 原厂以电脑机箱示意。换成 Mac mini 时同样从电脑的视频输出接入 KVM。*

![Comet Pro 官方 USB 数据线连接图](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/kvm-usb.png)

*图 7.2　[USB 接线图](https://docs.gl-inet.com/kvm/en/user_guide/gl-rm10/quick_setup_guide/#connect-devices) · 有画面却不能动鼠标，优先查这根线和对应端口。*

### 第二步　在家里的局域网完成首次登录

用同一局域网内的另一台电脑，在地址栏输入 `glkvm.local`。打不开就从 Comet Pro 屏幕读取局域网地址，输入该地址。按提示设置独立管理员密码，登录后移动鼠标，在空白文稿里打几个字，确认视频和键盘都正常。此时先别把机器寄走。

![GLKVM 初次配置后出现的管理员登录画面](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/kvm-login.png)

*图 7.3　[本地登录](https://docs.gl-inet.com/kvm/en/user_guide/gl-rm10/quick_setup_guide/#local-access) · 这里输入 KVM 的管理密码。看到 Mac 的登录画面后，才使用 Mac 的账号。*

### 第三步　用 Tailscale 连接 KVM 本身

进入 KVM 控制台的 **Apps Center → Tailscale**，打开开关，点 **Bind Device**。登录自己的 Tailscale，确认加入正确的私网。控制端笔记本也加入同一私网。只向需要的管理设备授权，路由器无需把 KVM 管理页面映射到公网。

![Comet Pro 的 Apps Center 中的 Tailscale 开关和绑定按钮](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/kvm-ts.png)

*图 7.4　[GL.iNet 绑定步骤](https://docs.gl-inet.com/kvm/en/faq/remote_access_via_tailscale/) · 在 KVM 的控制台操作。这样即使 Mac 上的应用还没有启动，KVM 也能单独在线。*

### 第四步　在离开现场之前模拟一次异地操作

1. 打开 [Tailscale 设备列表](https://login.tailscale.com/admin/machines)，看控制端和 KVM 是否都在线，记下 **KVM 自己的私网地址**。
2. 让笔记本改连手机热点，保持 Tailscale 在线。在浏览器打开上一步的私网地址，重新登录 KVM。打开 Mac 的浏览器或 Claude Code，确认实际工作环境在 Mac mini 上。
3. 保存工作后重启一次 Mac mini，验证能不能在远端看到登录或解锁画面、操作键盘并重新进入桌面。测试失败就先解决供电、视频或 USB 问题。没有现场保障时，避免远程试断电。

![Tailscale Machines 中两台设备的地址和在线状态](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/kvm-panel.png)

*图 7.5　[原厂异地访问示例](https://docs.gl-inet.com/kvm/en/faq/remote_access_via_tailscale/) · 对照设备名找 KVM，图中地址属于厂商示例。*

**检查结果**　换网络之后还能看到并操作 Mac，正常重启后也能重新进入。租用托管硬件时另问清设备归属、谁能接触硬盘、上门响应和退租擦除方式。

[回到八种方案横评](#comparison) · [回到七步主教程](#orca)

</details>

<a id="hybrid"></a>
<details>
<summary>08　本机 + VPS + 自有家宽，管理模型网关</summary>

## 08　本机 Harness + 美西 VPS + 自有家宽出口

**想留在本机编辑代码，又需要自己控制请求经过哪里、日志留下什么。** 下面用 Caddy 和 Tailscale 搭一条可检查的 API 链路。这里的「脱敏」只处理自管日志，保留真实认证与客户端信息。个人订阅不用于多人共享。

本机 Claude Code → SSH 转发 → VPS 上只监听本机的 Caddy → 获授权的家宽出口 → Anthropic API。文件和工具在本机执行，发送给模型的内容仍会经过 VPS。VPS 能读到转发内容和 API 凭据，必须由你信任的人管理。没有合适的授权 API、专用 VPS 或家宽设备，不建议走这条。

### 第一步　让 VPS 和家宽设备建立可撤销的路由

以两台自己管理的 Linux 机器为例。按照[主教程](#orca)前两步把 Mac、VPS 和家里的常开主机加入同一个 Tailscale 私网。**在家里这台 Linux 主机上**按照 [Tailscale 的 Linux 说明](https://tailscale.com/docs/features/exit-nodes/configure?tab=linux)启用 IPv4、IPv6 转发，先核对防火墙默认禁止未授权转发。在使用 sysctl.d 的专用 Linux 节点上，先检查 `sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding`。若尚未开启，在 `/etc/sysctl.d/99-tailscale.conf` 里将 `net.ipv4.ip_forward` 和 `net.ipv6.conf.all.forwarding` 设为 `1`，运行 `sudo sysctl -p /etc/sysctl.d/99-tailscale.conf` 使设置生效，保留原值以便恢复。确认两项都返回 1 后再运行下面的命令。

```bash
sudo tailscale set --advertise-exit-node
```

到 [Machines](https://login.tailscale.com/admin/machines) 找到家里的机器 → **… → Edit exit node → Allow exit node routing → Save**。访问策略只允许指定的 VPS 使用这个出口。先确认云控制台能登录，保留一条恢复连接。

![Tailscale 官方文档中管理员批准出口设备的位置](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/exit-ok.png)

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

![Caddy 反向代理的 streaming 相关配置项](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/caddy-serve.png)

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

![Caddy 默认遮盖的几个敏感 HTTP 头名称](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/caddy-log.png)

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

![Claude Code 说明中的 API Key 和网关令牌两类认证方式](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/gateway.png)

*图 8.4　[网关凭据说明](https://code.claude.com/docs/zh-CN/llm-gateway-connect) · 这个例子由 Anthropic API 项目计费，使用 API Key。方案五使用的 ZenMux Key 不能混用。*

**检查结果**　在 `/status` 中核对地址、凭据来源。先发一个短请求，再用一条较长的回答验证能逐步返回并正常结束。到 Console 核对时间、模型和用量。结束后退出 Claude、关闭 SSH 转发和测试进程，按第一步恢复 VPS 路由。正式长期运行前还要做服务托管、日志抽查及断线恢复测试。

[回到八种方案横评](#comparison) · [回到七步主教程](#orca)

</details>

<a id="billing"></a>
<details>
<summary>A　账单排查、续费和退款</summary>

## A　账单排查、续费与退款

### 付款前先核对服务范围

[地区政策](https://www.anthropic.com/legal/supported-regions)同时考虑使用者的实际所在地和组织条件。中国大陆目前不在支持名单中。购买 VPS、静态地址或第三方套餐之前，先核对自己所在地区和服务商条款。若不满足条件，先保留代码与文档，选当地可用且团队允许的服务。

![Anthropic 支持地区政策页的生效日期](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/regions.png)

*图 A.1　[地区政策原页](https://www.anthropic.com/legal/supported-regions) · 先看生效时间，再看正文地区列表和适用对象。*

### 确认费用由谁收取

| 费用是谁收的 | 到哪里核对 | 它买到了什么 |
| --- | --- | --- |
| Claude 网页订阅 | [Settings → Billing](https://claude.ai/settings/billing) | 该账号的订阅权益和周期 |
| iPhone 或 Android 内购 | [Apple 订阅](https://support.apple.com/zh-cn/118428)或[Google Play 订阅](https://play.google.com/store/account/subscriptions) | 下单时登录的 Claude 账号获得订阅权益，原商店管理续费 |
| 开发者 API | [Claude Console](https://platform.claude.com/) 的 Usage、Billing | 当前组织的 API 额度和消耗 |
| 团队网关或云平台 | 公司分配的项目和云账单 | 公司采购的模型用量，费用归属由接入方式决定 |
| VPS 主机商 | 主机商的 Billing 页面 | 计算、磁盘、流量等资源，不包含 Claude 订阅 |

![官方计费页的个人、团队、API 标签及不同周期](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/plans.png)

*图 A.2　[Claude 定价页](https://claude.com/pricing) · 先看上面的计费类别，再看月付或年付。按月折算价格和今天一次扣多少钱可能不同。*

### 已经付过钱，怎么排查

第一次订阅先看[地区与发卡要求](#claude-pay)，然后选 [Google Play](#pay-android)、[网页银行卡](#pay-web)或 [App Store](#pay-ios)。开发者走 [API 账单](#api-billing)。查不到权益，先对照[订阅账号与登录账号](#pay-check)。

![Claude 官方帮助页标注从 Billing 进入 Upgrade plan 的位置](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/billing.png)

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

[回到八种方案横评](#comparison) · [回到七步主教程](#orca)

</details>

<a id="help"></a>
<details>
<summary>B　网关报错、用量排查和账号申诉</summary>

## B　服务故障、网关报错和账号申诉

### 一分钟内先做三件事

1. **记下错误。** 保留时间、时区、入口、完整报错、请求编号。截图时遮住账号、密钥、支付资料和客户内容。先保存已经生成的结果，别连续重发可能收费的长任务。
2. **看服务状态。** 打开 [Claude Status](https://status.claude.com/)，找发生问题的产品和时段。网页、API 和不同模型可能只有一项出故障。发生大范围故障时，先等官方更新。
3. **只对照一个变量。** 在有权使用的前提下，网页正常而终端失败，先查[认证与网关](#help)。仅远端失败，先查[远程连接](#orca)。所有入口都出现明确停用通知，去看[复核流程](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)。

![Claude Status 页面显示服务总状态与不同模型的可用性历史](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/service.png)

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

![官方用量示例中展示 Estimated cost 和模型消耗](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/usage.png)

*图 B.2　[用量说明](https://code.claude.com/docs/zh-CN/costs#track-your-costs) · Estimated cost 是会话成本估算。判断实际扣款请看发票或调用方账单。*

**检查结果**　能够说清受影响的是整项服务、某个组织、某条网关、某台设备，还是单个模型。原因仍不明时保留原始信息，不要猜测是哪一个设备特征触发了封禁。

<a name="appeal" id="appeal"></a>

### 已收到明确停用通知，怎么申请复核

- **个人账户**　从 [Claude 官方申诉说明](https://support.claude.com/en/articles/8241253-safeguards-warnings-and-appeals)进入，登录受影响的账号，点击 **Submit an appeal**。描述实际使用地点、真实用途和你看到的提示。若提示与你的情况不符，说明具体哪一点需要复核。
- **组织被暂停**　在受影响的组织旁找 **Request a review**。普通成员看不到这一项时，让组织负责人核对通知和权限。
- **无法登录或根本找不到通知**　打开[帮助中心](https://support.claude.com/en/articles/9015913-how-to-get-support)，按无法访问账户的情况联系支持。普通登录故障和账号复核有不同处理队列。

![申诉页的 Submit an appeal 和需要登录的提示](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/appeals.png)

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

![官方帮助页中 Settings、Privacy、Export data 的位置](https://liaowu-alex.github.io/claude-stable-usage-guide/assets/export.png)

*图 B.4　[数据导出路径](https://support.claude.com/en/articles/9450526-export-your-claude-data) · 建议平时就保存重要结果，避免到停用时才第一次导出。*

[回到八种方案横评](#comparison) · [回到七步主教程](#orca)

</details>

<a id="comparison"></a>

## 横评　八种方案用下来，我会怎么选？

如果让我再选一次，我还是会把日常开发放在海外 VPS 上。但要是你只想把工作和生活分开，或者团队已经买了 Copilot，照着我的配置再花一笔钱，可能就不合算了。

我把每种方案帮我解决的问题、用起来最麻烦的地方和长期费用列在一起。点第一列能回到对应步骤。**我没有给「封号概率」打分。** 个人使用经历不能代替可靠的账号风险数据。

| 方案 | 好用的地方 | 要接受的代价 | 主要费用 | 更适合谁 |
| --- | --- | --- | --- | --- |
| [01 VPS + Orca + Tailscale](#orca) | 项目集中在一台机器，换电脑也能接着做 | 要管理服务器、权限和备份，先确认代码允许放到远端 | 本例主机每月 36.90 或 39.99 美元，模型另计 | 每天开发、经常换设备的人 |
| [02 GoldCage 双容器](#goldcage) | 桌面和工具独立，还能调用 Mac 编译 | 要管端口、挂载和宿主机权限，留意非商业许可 | 本机资源和网络服务 | 有空闲 Mac 算力，想分开工作环境的人 |
| [03 Parallels + hostrun](#parallels) | 虚拟机里保留原生 Mac 应用，编译工具可以复用 | 共享目录和 SSH 权限需要维护，也占内存 | 虚拟机授权、内存和磁盘 | 依赖 macOS 应用又想隔开系统的人 |
| [04 本机 + 静态 IP](#native) | 原来的编辑器和工具都能保留 | 浏览器和终端可能走不同配置，静态地址也未必独享 | 按需购买网络服务和流量 | 代码需留在本机，网络配置较简单的人 |
| [05 ZenMux](#zenmux) | 能给不同项目分别控制模型开销 | 得查模型可用性、超额规则和数据处理条款 | 按量或订阅，可能有额外用量 | 要在多个模型间分配预算的人 |
| [06 VS Code + Copilot](#copilot) | 可用团队现有席位，从编辑器里开始 | 可选模型和额度由组织策略与计划决定 | 席位、AI credits 和额外用量 | 已有 Copilot 权限的团队 |
| [07 Mac mini + KVM](#macmini) | 用实体 Mac 跑原生任务，系统出问题时还能看屏幕 | 断电和硬件故障可能需要现场处理 | 设备、托管、宽带和维护 | 长期做苹果平台开发的人 |
| [08 本机 + VPS + 家宽](#hybrid) | 代码留在本机，网关和日志自己管 | 要同时维护多台设备、网络和日志隐私 | API、主机、宽带和运维 | 有明确网关审计需求和维护能力的团队 |

**最后算一笔我真正关心的账。** 假设原本每月已经花 20 美元使用模型服务，搬到服务器后这部分费用不变。按上面两个 8 GB 示例，选 [DMIT](#buy-dmit) 是每月 56.90 美元，选 [搬瓦工](#buy-bwh) 是 59.99 美元。换句话说，我每月多付的是那台主机的钱。如果还要备份、额外流量或付费软件，再把这些费用加进去。实际价格可以分别查 [Claude](https://claude.com/pricing)、[ZenMux](https://zenmux.ai/pricing/subscription) 和 [Copilot](https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing)。

如果项目必须留在本机，我会先把本地工作环境分开。如果每天都要在几台电脑之间切换，项目又允许放到远端，这笔月租对我就值得。至于担心封号的朋友，我最建议你今天就做一件事。**关掉对话窗口，试试看，只靠仓库和项目文档，你能不能把昨天的工作接下去。**

---

[从第一步开始](#step-one) · [订阅与付款](#claude-pay) · [排错与申诉](#help) · [作者主页](https://alex-build.top/) · [反馈失效链接或界面变化](https://github.com/liaowu-alex/claude-stable-usage-guide/issues)

架构图为本文绘制。界面截图引自各图下方标注的项目文档、厂商和公开图文教程，原图权利归各自作者所有。购买示例仅用于说明界面，服务范围、库存和账单以官方页面为准。
