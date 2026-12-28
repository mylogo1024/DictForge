# 用户自定义资源

本分类供使用者登记自行创建或获得明确授权的数据。资源可以描述 Wi-Fi 口令、路由器管理口令、通用口令、混合内容或非凭据配置，但必须在每个条目的 `credential_type`、`data_type` 和 `description` 中说明。

## 准入规则

- 仅提交自己创建、拥有或获得明确再分发许可的内容；在 `source` 中写明生成方法或授权来源。
- 在 `license` 中填写具体许可证。没有公开许可证的自有内容可使用 `LicenseRef-Proprietary` 或项目 MIT 许可证；不得填写 `unknown`、`TBD` 或 `NOASSERTION`。
- 真实凭据必须脱敏，不能提交他人的 Wi-Fi 口令、路由器管理密码或账号信息。
- 大型文件上传到 GitHub Releases，不提交到 Git；索引中使用该 Release 资产的固定 URL。
