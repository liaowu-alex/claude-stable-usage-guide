# 用 AI 搭建 Claude Code 远程工作区

适用于 Mac + Ubuntu VPS，使用 Tailscale 连接两端，在 Mac 的 Orca 里打开远端项目。

[七步图文教程](https://liaowu-alex.github.io/claude-stable-usage-guide/#step-one) · [GitHub](https://github.com/liaowu-alex/claude-stable-usage-guide)

## 把这份文件发给能操作电脑的 AI 助手，再发一句话

> 请按附件的七步流程帮我搭建远程工作区。先检查已有环境，能复用就复用。只问影响下一步的问题，遇到需要我本人操作的地方再停。最后用一个文件验证上传、预览和取回，并告诉我下次怎么打开。

## 给 AI 助手的执行说明

目标是验证一条完整流程。Mac 上有一份文件，能从 Orca 打开 VPS 上的副本、预览、下载到新目录，再和原件比较。用户没有指定项目时，使用下面的临时单页，原项目保持不动。如果你只有对话能力，每次给出一条需要用户执行的操作和预期结果，收到结果后再继续。不要把建议或模拟输出当成已经完成的操作。

- 先检查本机系统、架构、已安装的软件和用户指定的 SSH 连接。按需询问缺失项，包括已有服务器、获准操作的普通用户、项目目录和可用的 Claude 权限。路径和主机名以实际值为准。没有 SSH 连接或目标机不明确时，先确认目标。
- 用户本人完成购买、支付、登录、验证码、管理员密码和 Orca 配对。不要索取或回显密码、私钥、配对链接、访问令牌、支付资料或完整环境变量。已有安装先验证，不重复购买或覆盖。开始安装软件、上传文件或更改系统配置前说明范围，遵守用户授权。
- 仅在本人及所在组织符合 [Anthropic 服务地区要求](https://www.anthropic.com/legal/supported-regions)时使用 Claude。服务器或付款渠道不会改变使用资格。没有适用权限时，只验证远程工作区和文件往返，标明 Claude 未验证。
- 每一步说明在哪台机器执行，检查结果后再继续。以下用 `studio-vps` 表示用户已确认的 SSH 别名。不要原样套用示例地址或路径。任何一步失败，先保留现场，说明失败环节和最小修复方案。

## 1. 确认服务器和权限

[对照图文步骤](https://liaowu-alex.github.io/claude-stable-usage-guide/#step-one)

先核对本机 `uname -m`、`sw_vers` 和已有的 Orca、Tailscale。没有服务器时，先说明费用由主机和模型服务分开收取，给出所需规格与入口，等用户自行决定。不要自行下单。

在用户已授权的 Ubuntu VPS 终端运行以下只读检查。首次连接由用户对照主机商控制台核实 SSH 主机指纹。使用普通开发用户，系统管理操作由用户授权。

```bash
hostname
whoami
dpkg --print-architecture
command -v curl git less python3 Xvfb
```

记录主机名、CPU 架构、开发用户名和实际 SSH 端口。如果服务器使用其他系统，先调整方案。Ubuntu 上只补齐缺失的依赖。`less` 用来查看安装脚本，远端浏览器预览用的 `Xvfb` 对应软件包 `xvfb`。

## 2. 让两端通过 Tailscale 连接

[安装与连接](https://tailscale.com/download) · [配置 SSH 别名](https://liaowu-alex.github.io/claude-stable-usage-guide/#ssh-name)

按官方说明分别安装 Tailscale，已有客户端直接复用。让用户把两端登录到同一个获准使用的私网。在 VPS 用 `tailscale ip -4` 取得私网地址。Mac 端用 `tailscale ping` 加上这个地址测试。若已有 SSH 别名，先检查它的实际目标。需要新建时保留原配置，使用实际地址、用户和端口。已有同名配置且目标不同，换一个新名称。

在 Mac 验证连接，结果应与第一步一致。连不上时先核对设备在线状态、访问权限和 SSH 端口。不要关闭主机密钥检查、修改防火墙或开放公网端口。

```bash
ssh studio-vps 'hostname && whoami && pwd'
```

## 3. 安装匹配架构的 Orca

[官方发布页](https://github.com/stablyai/orca/releases/latest) · [安装图解](https://liaowu-alex.github.io/claude-stable-usage-guide/#orca-download)

选择与 Mac 芯片匹配的桌面版，以及与 VPS 实际架构匹配的 Ubuntu 完整版 `.deb`。需要远端浏览器预览时使用包含该功能的版本。检查来源和包信息后再安装，使用官方发布页当前提供的文件。不要覆盖较新的可用版本。

确认 Mac 可以启动 Orca，VPS 能执行 `command -v orca-ide` 和 `orca-ide serve --help`，核对下一步参数可用。Linux 上命令名是 `orca-ide`。

## 4. 配对并传一份副本

[Orca 远端工作区](https://orca.dev/docs/remote-servers) · [文件往返图解](https://liaowu-alex.github.io/claude-stable-usage-guide/#file-upload)

先检查已有服务和端口。需要首次配对时，请用户在自己的 VPS 交互终端执行以下命令并保持窗口开启，避免把包含授权信息的输出发到对话中。只允许受信设备通过私网连接。

```bash
TS_IP="$(tailscale ip -4)" && test -n "$TS_IP" &&
  orca-ide serve --port 6768 --bind "$TS_IP" --pairing-address "$TS_IP" --refuse-public
```

用户在 Mac 的 Orca 打开 Settings → Remote Orca Servers → Add server，在 Access link 粘贴配对链接。显示 Connected 后继续。已有连接直接验证，不重复配对。

保留运行 Orca 的 SSH 窗口。在 Mac 上另开一个本机终端，确认没有登录 VPS，再执行下列命令。新建临时目录，只传一个不含私人信息的 HTML 文件。记下输出的 `local_dir` 和 `remote_dir` 供第七步使用。

```bash
local_dir="$(mktemp -d "$HOME/Downloads/orca-check.XXXXXX")" &&
  printf '%s\n' '<!doctype html><meta charset="utf-8"><h1>远程工作区</h1>' > "$local_dir/index.html" &&
  remote_dir="$(ssh studio-vps 'mktemp -d "$HOME/orca-check.XXXXXX"')" &&
  test -n "$remote_dir" &&
  printf 'local_dir=%s\nremote_dir=%s\n' "$local_dir" "$remote_dir" &&
  scp "$local_dir/index.html" "studio-vps:$remote_dir/index.html"
```

在 Orca 选中刚配对的服务器，打开输出的远端目录。在远端普通终端执行 `hostname`、`pwd` 和 `ls -l index.html`，核对主机与文件。使用真实项目时只上传用户确认的文件，不传私钥、环境文件或用户数据。远端已有项目先核对路径，避免覆盖。

## 5. 核对 Claude Code 的使用权限

[登录步骤](https://liaowu-alex.github.io/claude-stable-usage-guide/#claude-login) · [官方安装说明](https://code.claude.com/docs/en/quickstart)

符合使用条件时，在 Orca 的远端终端检查 `claude --version`。缺失时依据官方说明安装并在新终端重新验证。用户本人启动 `claude` 完成授权，输入 `/status` 确认使用的账号、工作区和计费方式。没有明确选择 API 付费时，不配置 API Key，不充值。已有团队网关的环境先与管理员确认，不擅自更改。

## 6. 在远端预览改动

有可用权限并同意消耗相应额度时，在临时目录中给 Claude Code 一条指令。使用真实项目时由用户指定改动范围。

> 只把当前目录 index.html 中的标题「远程工作区」改成「远程工作区已就绪」。保留其他内容，告诉我改了哪一行。

如果第五步跳过，保留原始测试页，单独验证预览和文件传输。在临时页面所在的远端普通终端运行以下命令。若端口已用，另选空闲端口，不停止其他进程。

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

在 Mac 的 Orca 打开 Settings → Browser → Remote server workspaces → Server (streamed)，在远端浏览器面板访问 `http://127.0.0.1:8000/`。确认标题和远端文件一致后，用 Ctrl+C 停止刚刚启动的预览。不要对外发布页面。

## 7. 下载、对比、交接

[取回文件](https://liaowu-alex.github.io/claude-stable-usage-guide/#file-return)

回到第四步原来的 Mac 终端。若新开了窗口，先用记录的真实路径恢复两个变量，核实目录仍是本次创建的临时目录。以下命令把结果另存为新文件。

```bash
test -n "$local_dir" && test -n "$remote_dir" &&
  test -f "$local_dir/index.html" &&
  test ! -e "$local_dir/returned.html" &&
  scp "studio-vps:$remote_dir/index.html" "$local_dir/returned.html" &&
  diff -u "$local_dir/index.html" "$local_dir/returned.html"
```

`diff` 返回 0 表示文件相同，1 表示存在差异，大于 1 表示出错。如果第六步改了标题，应只看到那一处差异。若跳过了 Claude，未改动的副本应一致。不得覆盖原件或自动提交、推送、部署。

最后简要汇报每步的通过、跳过或阻塞状态，以及本地原件和取回文件的位置。说明下次怎样连接、哪些临时服务仍在运行、如何停止。如果前台 Orca 服务已随 SSH 窗口关闭而停止，下次先按第四步重新启动，再连接原来的工作区。不要声称未实测的功能已经可用。
