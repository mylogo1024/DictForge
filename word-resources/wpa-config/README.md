# WPA/WPA2/WPA3 配置测试样本

本分类保存用于解析和检查 WPA、WPA2、WPA3 配置的脱敏配置或合成样本。

## 准入规则

- 资源说明必须注明目标安全模式、字段含义和来源。
- 使用合成密钥或明确的占位符，例如 `EXAMPLE_ONLY`；禁止提交真实预共享密钥、企业凭据或个人信息。
- 配置文本可使用 `conf` 或 `txt`，结构化样本可使用 `json`；二进制归档必须声明 `binary` 编码。
- `credential_type` 按内容填写为 `wifi_password` 或 `not_applicable`，不得填写路由器管理凭据。
- 当前没有正式资源。
