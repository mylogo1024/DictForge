# 通用密码风险数据

本分类保存通用口令风险特征、规则、经审阅的统计资料和逐文件核实授权的数据，用于风险提示和测试设计，不宣称这些口令适用于所有 Wi-Fi 设备。

## 当前资源

| ID | 版本 | 文件 | 大小 | 数据类型 | 许可证 |
| --- | --- | --- | --- | --- | --- |
| `probable-v2-wpa-top62-v2` | 2.0.0 | `probable-v2-wpa-top62.txt` | 573 字节 | `actual` | CC-BY-SA-4.0 |

该文件是 Probable-Wordlists v2 中按原作者流行度排序的 WPA 长度 Top 62，62 行、每行一个 8–40 字符口令。它是真实常见密码而不是合成样本；`wifi_password` 表示其来源按 WPA/WPA2 长度筛选，不能据此声称它是 Wi-Fi 专属统计。文件从 SecLists 的固定提交原样镜像，署名、上游许可证和完整性校验值见 [`THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md)。

## 凭据范围

条目必须用 `credential_type` 明确标记适用范围：`generic_password` 表示通用口令，`wifi_password` 表示 Wi-Fi 接入口令，`router_admin_password` 表示路由器管理界面口令。未标明范围的混合数据使用 `mixed`，并在说明中解释。

## 数据与授权

- 优先接收不可逆的风险特征、合成样本和有明确出处的统计结论；第三方密码列表仅在具体文件来源、再分发许可和隐私风险均核实后逐个引入，不使用“整个仓库一个许可证”的笼统判断。
- 每个条目独立记录 `source` 与 `license`；分类元数据中的参考链接不代表已获得数据再分发许可。
- `actual` 条目必须保留来源和许可证，不得改标为合成数据；CC BY-SA 4.0 材料与根项目 MIT 许可证分开管理，再分发时保留署名及相同许可证。
- 外部候选来源的完整评估见 [`SOURCES.md`](../../SOURCES.md) 和 `metadata.json`。

添加流程见[仓库 README](../../README.md#如何添加新资源)。
