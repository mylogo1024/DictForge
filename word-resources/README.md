# DictForge 词库资源

本目录保存可随仓库分发的小型合成资源和逐文件授权的小型数据。大型数据应作为 GitHub Release 资产发布，再由 `manifest/index.json` 引用；不要把大型字典直接提交到 Git。第三方内容必须单独标注许可证与署名，不能用根项目 MIT 覆盖。

每个分类目录都包含说明和 `metadata.json`。实际可下载条目统一登记在 `manifest/index.json`，不能仅凭目录中存在文件就认定它是正式资源。

分类和凭据类型是两件事：分类说明用途，`credential_type` 说明数据针对 Wi-Fi 口令、路由器管理口令还是通用口令。二者不能互相替代。
