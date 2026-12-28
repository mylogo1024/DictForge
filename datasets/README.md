# 旧版数据集目录（保留兼容说明）

早期版本曾计划使用以下目录。它们不是当前索引的下载地址；正式资源、分类元数据和文件现在统一放在 [`word-resources/`](../word-resources/) 与 [`manifest/index.json`](../manifest/index.json)。

| 旧目录 | 对应的正式分类 |
| --- | --- |
| `datasets/basic` | `common-passwords`、`router-defaults` |
| `datasets/numeric` | `numeric-patterns` |
| `datasets/lab` | `wifi-lab`、`wpa-config` |
| `datasets/custom` | `custom` |

保留此说明是为了让已有读者能找到新位置，不删除历史命名。旧目录中的空目录不再作为资源结构使用；任何文件都必须登记到正式 manifest 并通过校验后才算有效资源。

所有资源必须注明来源、许可证、版本和用途。禁止提交来源不明或未经授权重新分发的数据。
