# 外部候选来源评估

本文件记录候选词库的授权核查结果。列在这里不等于已经导入整个项目、认可其全部内容或取得全量再分发许可。核查日期：2026-12-28。

## Probable-Wordlists v2（已定向导入一个文件）

- 项目：<https://github.com/berzerk0/Probable-Wordlists>
- 核查提交：`2df55facf06c7742f2038a8f6607ea9071596128`。
- 授权证据：该提交的 [`License.txt`](https://github.com/berzerk0/Probable-Wordlists/blob/2df55facf06c7742f2038a8f6607ea9071596128/License.txt) 为 CC BY-SA 4.0；项目 README 和 [WPA-Length README](https://github.com/berzerk0/Probable-Wordlists/blob/2df55facf06c7742f2038a8f6607ea9071596128/Real-Passwords/WPA-Length/README.md) 同样声明该许可证。
- 数据性质：作者把 Real-Passwords 描述为从公开密码材料聚合的真实密码，并按流行度排序；WPA-Length 是其中筛选为 8–40 字符的子集。它不是 Wi-Fi 专属统计，也不是合成数据。
- 处理：**只导入 WPA-Length Top 62 这一个 573 字节文件**，登记为 `actual`、`wifi_password`、`CC-BY-SA-4.0`。许可证文本保存在 `licenses/CC-BY-SA-4.0.txt`，署名和哈希见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。其余大型真实密码列表不导入 Git。
- 边界：上游作者的许可声明是当前授权依据；本仓库未独立证明原始数据的每一项权利状态，也不把该文件改标为 MIT。

## SecLists

- 仓库：<https://github.com/danielmiessler/SecLists>
- 核查位置：`master` 分支根目录 [`LICENSE`](https://raw.githubusercontent.com/danielmiessler/SecLists/master/LICENSE)，以及固定提交 `9d4bac77227046b9dfb13f9caa4e5f0f96377e09` 的文件列表。
- 观察结果：根许可证为 MIT License，版权行是 `Copyright (c) 2018 Daniel Miessler`。项目说明称它是多种安全测试列表的集合。
- 结论：仓库根许可证为 MIT，但不能覆盖所有文件的上游来源。本次仅选择 `Passwords/WiFi-WPA/probable-v2-wpa-top62.txt` 作为 Probable-Wordlists 的一个小文件镜像，固定到上述提交，并按上游项目声明的 CC BY-SA 4.0 管理。详见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
- 其余文件：没有逐个确认来源、附加条款或隐私合规性，**不导入**。不能因为 Top 62 已导入就推定其他 SecLists 文件可用。
- 后续引入前提：继续按具体文件核对原始作者、上游路径、提交或版本与许可证；无法确认时只登记参考。

## Kali wordlists

- 工具页面：<https://www.kali.org/tools/wordlists/>
- 观察结果：页面展示 `/usr/share/wordlists/` 下的 `rockyou.txt.gz`、`metasploit`、`dirb`、`dirbuster`、`wfuzz` 等文件或指向其他软件包目录的符号链接。
- 结论：这是多个上游软件包词表的入口，页面没有给出一个覆盖所有内容的统一许可证。**仅作为环境说明，不导入其中任何文件。** 即使某个上游包采用宽松许可证，也不推定其收集的凭据数据全部可再分发。
- 引入前提：先确定具体词表实际归属的软件包，再核对对应上游许可证、数据来源和本地法律要求；不能只引用 Kali 工具页面作为授权依据。

## zacheller/rockyou README

- README：<https://github.com/zacheller/rockyou/blob/master/README.md>
- 核查位置：`master` 分支 README 与根目录 `LICENSE`。
- 观察结果：README 将该列表描述为 2009 年 RockYou 事件中超过 1400 万条明文口令，并说明它用于 CTF 和渗透测试挑战。根目录 `LICENSE` 请求返回 HTTP 404。
- 结论：未能确认仓库再分发授权，且内容被描述为泄露凭据。**不导入、不镜像，也不把其行数或内容当作本项目的统计结果。**
- 对应替代方案：`leaked-statistics` 只接收有可核实来源和许可证的聚合统计；`common-passwords` 优先项目自建的合成数据或风险规则。

## 变更规则

候选来源的许可证或内容发生变化时，应重新核查并更新本文件及分类 `metadata.json`。只有完成具体文件级审计并保留授权证据的资源才能进入 `manifest/index.json`；参考链接本身不会产生可下载条目。
