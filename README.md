# DictForge

DictForge 是一个面向 Android Wi-Fi 安全审计工具的模块化词库资源仓库。它用一份公开、版本化的 JSON 索引描述分类资源，让 Android App 可以通过 GitHub Raw 获取索引、通过 GitHub Raw 或 GitHub Releases 下载资源，无需自建服务器或登录 GitHub。

> 当前内置一份合成的四位数字测试样本，以及一份经逐文件溯源、采用 CC BY-SA 4.0 的 62 行 WPA 长度常见密码小列表。没有导入大型词库；项目用于授权安全审计和测试，不提供绕过认证的功能。

## 项目定位

- **资源与客户端解耦**：App 只需理解稳定的 manifest，不必随每个词库更新发版。
- **来源可审计**：每个条目分别记录来源、许可证、版本、大小、数据类型和凭据类型，不以仓库根许可证覆盖第三方数据。
- **默认安全**：优先合成样本与风险统计，不提交来源不明的数据、账号凭据或未授权再分发的第三方词库。
- **离线友好**：索引和已下载资源都可保存在 App 私有目录；刷新或下载失败时继续使用上一份有效数据。
- **Git 轻量化**：小型合成资源和逐文件授权的微型列表可直接进入 Git，大型字典只作为 GitHub Release 资产发布。

## 目录结构

```text
DictForge/
├── .github/workflows/validate.yml   # push / pull_request 自动校验
├── manifest/
│   ├── index.json                   # 唯一的正式资源索引
│   └── schema.json                  # JSON Schema 2020-12 及分类元数据定义
├── word-resources/
│   ├── README.md
│   ├── common-passwords/            # 通用密码风险数据
│   ├── numeric-patterns/            # 数字模式合成测试数据
│   ├── router-defaults/             # 路由器管理凭据风险检查数据
│   ├── wifi-lab/                    # 自有实验室 Wi-Fi 测试数据
│   ├── wpa-config/                  # WPA/WPA2/WPA3 配置样本
│   ├── leaked-statistics/           # 泄露密码统计及风险特征
│   └── custom/                      # 用户自定义资源
├── scripts/
│   ├── validate.py                  # 统一校验入口
│   └── tests/test_validate.py       # 验证器回归测试
├── datasets/README.md               # 旧目录到正式分类的兼容映射
├── licenses/CC-BY-SA-4.0.txt        # 第三方资源许可证全文
├── requirements.txt                 # 验证依赖
├── SOURCES.md                       # 外部候选来源评估
├── THIRD_PARTY_NOTICES.md           # 署名、来源、修改声明与校验值
└── README.md
```

每个 `word-resources/<category>/` 都包含独立的 `README.md` 和 `metadata.json`。旧 `datasets/` 命名只保留兼容说明；正式下载路径统一为 `word-resources/...`，正式清单以 `manifest/index.json` 为准。

## 词库分类

| 分类 | 用途 | 典型数据类型 | 凭据边界 |
| --- | --- | --- | --- |
| `common-passwords` | 通用弱口令特征、规则和授权数据 | 实际、统计、合成 | 资源必须明确是通用、Wi-Fi 还是路由器管理口令 |
| `numeric-patterns` | 长度、字符集和格式检查 | 合成 | 不表示真实用户口令 |
| `router-defaults` | 路由器后台默认管理口令风险检查 | 有文档依据的参考、合成 | 仅路由器管理密码，不是 Wi-Fi 密码 |
| `wifi-lab` | 自有或授权实验室的 Wi-Fi 测试 | 合成优先，少量授权实际数据 | 仅 Wi-Fi 口令 |
| `wpa-config` | WPA/WPA2/WPA3 配置解析样本 | 脱敏配置、合成 | 不得包含真实预共享密钥 |
| `leaked-statistics` | 泄露密码的聚合分布与风险特征 | 统计 | 不保存可还原用户的明文凭据 |
| `custom` | 用户自行创建或获授权的资源 | 全部类型 | 按条目标记，不得默认当作 Wi-Fi 密码 |

### 当前内置资源

| ID | 分类 | 版本 | 数据类型 | 凭据类型 | 许可证 | 内容 |
| --- | --- | --- | --- | --- | --- | --- |
| `numeric-0000-9999-v1` | `numeric-patterns` | 1.0.0 | `synthetic` | `wifi_password` | MIT | 全部四位数字字符串，10,000 行，50,000 字节 |
| `probable-v2-wpa-top62-v2` | `common-passwords` | 2.0.0 | `actual` | `wifi_password` | CC-BY-SA-4.0 | Probable-Wordlists v2 的 WPA 长度 Top 62，62 行，573 字节 |

两份资源都只表示可用于 Wi-Fi 口令测试流程，不表示它们采集自 Wi-Fi 网络。第二份文件是上游按真实密码流行度聚合的 8–40 字符子集，不是本项目生成的样本；其署名、固定来源、许可证文本及 SHA-256 记录在 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

### 必须区分的两个维度

`credential_type` 描述数据针对什么凭据：

| 值 | 含义 |
| --- | --- |
| `wifi_password` | Wi-Fi 接入口令（PSK/passphrase 等） |
| `router_admin_password` | 路由器后台管理口令 |
| `generic_password` | 不限定设备的通用口令 |
| `mixed` | 一个资源明确包含多种凭据，需在说明中解释 |
| `not_applicable` | 非凭据配置或格式资料 |

`data_type` 描述数据怎么产生：

| 值 | 含义 |
| --- | --- |
| `actual` | 来自真实但自有或明确授权的数据；必须脱敏并保留授权依据 |
| `synthetic` | 算法或人工构造的测试样本，不是真实泄露数据 |
| `statistical` | 可复核的聚合统计或风险特征 |
| `configuration` | 配置样本，不应当作密码字典 |
| `reference` | 有可核实出处的参考资料，例如厂商默认值文档 |

资源分类表示用途，以上两个维度表示实际内容。例如四位数字样本属于 `numeric-patterns`，其 `data_type` 是 `synthetic`，`credential_type` 是 `wifi_password`，仅表示可用于 Wi-Fi 输入流程测试。

## JSON 索引格式

- 索引：<https://raw.githubusercontent.com/mylogo1024/DictForge/main/manifest/index.json>
- JSON Schema：<https://raw.githubusercontent.com/mylogo1024/DictForge/main/manifest/schema.json>
- Schema 方言：JSON Schema Draft 2020-12，`schema_version` 当前为 `1`。

顶层字段为 `schema_version`、`repository`、`updated_at` 和 `resources`。`resources` 的每个条目对应一个不可变的版本记录，至少包含：

| 字段 | 类型 | 规则 |
| --- | --- | --- |
| `id` | string | 全索引唯一的不可变记录 ID，小写字母、数字和连字符 |
| `resource_key` | string | 同一逻辑资源的稳定键；同一键可有多个版本 |
| `name` | string | 展示名称 |
| `category` | enum | 七个正式分类之一 |
| `version` | string | `MAJOR.MINOR.PATCH`，各段为非负整数且不带前导零 |
| `description` | string | 内容、用途和限制说明 |
| `file` | string | 相对仓库根目录的路径，或本仓库 GitHub Release 资产 URL |
| `size` | integer | 精确字节数，必须大于 0 |
| `format` | enum | `txt`、`csv`、`jsonl`、`json`、`conf`、`gz`、`zip`，须与扩展名匹配 |
| `encoding` | enum | 文本为 `utf-8`，`gz`/`zip` 为 `binary` |
| `source` | string | 可审计的来源或确定性生成方法 |
| `license` | string | 具体许可证，不接受 `unknown`、`TBD`、`NOASSERTION` 等占位符 |
| `updated_at` | date | 该记录最后更新的 ISO 日期 |
| `status` | enum | `active`、`disabled` 或 `deprecated` |
| `credential_type` | enum | 见上一节 |
| `data_type` | enum | 见上一节 |

`manifest/index.json` 是可直接读取的真实示例。下面只演示 Release 条目的结构，不是当前已存在的资源：

```json
{
  "id": "numeric-0000-9999-v2",
  "resource_key": "numeric-0000-9999",
  "name": "四位数字测试样本（0000–9999）v2",
  "category": "numeric-patterns",
  "version": "2.0.0",
  "description": "示例：仅用于说明 Release 资产的登记方式，当前 manifest 未登记此版本。",
  "file": "https://github.com/mylogo1024/DictForge/releases/download/numeric-v2.0.0/numeric-0000-9999-v2.txt",
  "size": 123456,
  "format": "txt",
  "encoding": "utf-8",
  "source": "DictForge 自行生成",
  "license": "MIT",
  "updated_at": "2026-12-28",
  "status": "active",
  "credential_type": "wifi_password",
  "data_type": "synthetic"
}
```

状态语义：

- `active`：新客户端可展示和下载。
- `disabled`：暂时下架，不提供给客户端；资产仍保留，重新启用前仍须通过校验。
- `deprecated`：保留旧版本供兼容使用，不推荐新安装；仍不能引用不存在的本地文件。

同一 `resource_key` 同时存在多个版本时必须只提供一个 `active` 版本。要彻底删除资源，应同时移除清单条目和本地资产；Android 已缓存的副本由客户端自行管理。

## 如何添加新资源

1. 先确认授权和来源，确定分类、`credential_type`、`data_type`、许可证和版本。不要从第三方仓库批量复制文件。
2. 小型文件放入 `word-resources/<category>/`；大型文件上传到 GitHub Releases，不上传 Git。
3. 在 `manifest/index.json` 的 `resources` 中登记。`id` 使用新的唯一值，例如 `my-samples-v1`；同一逻辑资源的后续版本复用同一个 `resource_key`。
4. 将 `id` 加入对应 `word-resources/<category>/metadata.json` 的 `resource_ids`。
5. 用 `wc -c <file>` 获取本地文件的准确字节数，填入 `size`。Release 资产也填写上传文件的字节数，不能填 HTTP 响应体解压后大小。
6. 运行验证和测试，提交变更。

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate.py
python3 -m unittest discover -s scripts/tests -v
```

本地 `active` 文件必须存在、位于对应分类目录、后缀匹配 `format`、大小与 `size` 完全一致；UTF-8 文本会被实际解码检查。**不要手动维护“自动统计”的大小**：文件变更后同步更新 `size`，校验器会报告任何偏差。

## 如何更新版本

1. 为新内容使用新文件名和新 `id`，递增 `version`，例如从 `1.0.0` 到 `1.1.0`；复用 `resource_key`。
2. 新增一条清单记录并将旧记录改成 `deprecated`，或暂时改成 `disabled`。不要覆盖旧版本的文件或改变它已发布版本的语义。
3. 把新 `id` 加入分类元数据；保留旧 `id`，直到旧条目从索引删除。
4. 更新根 `updated_at`、记录 `updated_at` 并运行验证。

Android 按 `resource_key` 查找 `status == "active"` 的记录，再比较三段数字版本。客户端保存已安装版本；只有远端版本更高时才下载。

## GitHub Releases 发布

1. 创建可追溯的标签，例如 `numeric-v1.1.0`，并把大文件作为一个独立资产上传到该 Release。
2. 资产 URL 必须是 `https://github.com/mylogo1024/DictForge/releases/download/<tag>/<asset>`，文件名后缀匹配 `format`，大小等于 `size`。
3. `file` 直接填写该资产 URL；Android 可直接下载，重定向由 HTTPS 客户端处理，无需 Token。

默认 CI 对 Release 条目做离线结构与扩展名检查，不依赖公网稳定性。发布前可用下面的命令发送 `HEAD` 并核对 HTTP 状态及 `Content-Length`：

```bash
python3 scripts/validate.py --check-remote
```

Release 资产被删除或不可访问时，不应继续把它留在有效索引中。不要用可变分支 URL 冒充固定 Release 资产。

## Android 接入方式

### 获取与筛选

OkHttp 可直接请求上面的 Raw 索引 URL，不需要认证。下面的 Kotlin 示例使用 OkHttp 和 Android 自带的 `org.json`，只展示接入要点：

```kotlin
data class ResourceRecord(
    val id: String,
    val resourceKey: String,
    val category: String,
    val version: String,
    val file: String,
    val size: Long,
    val status: String,
    val license: String,
    val source: String,
)

fun parseIndex(body: String): List<ResourceRecord> {
    val root = JSONObject(body)
    require(root.getInt("schema_version") == 1) { "不支持的索引版本" }
    require(root.getString("repository") == "mylogo1024/DictForge")
    val items = root.getJSONArray("resources")
    return List(items.length()) { index ->
        val item = items.getJSONObject(index)
        ResourceRecord(
            id = item.getString("id"),
            resourceKey = item.getString("resource_key"),
            category = item.getString("category"),
            version = item.getString("version"),
            file = item.getString("file"),
            size = item.getLong("size"),
            status = item.getString("status"),
            license = item.getString("license"),
            source = item.getString("source"),
        )
    }
}

fun rawUrl(path: String): String =
    if (path.startsWith("https://")) path
    else "https://raw.githubusercontent.com/mylogo1024/DictForge/main/$path"
```

读取并使用索引时只处理 `status == "active"` 的条目：

```kotlin
val active = records.filter { it.status == "active" }
val wifiLab = active.filter { it.category == "wifi-lab" }
val latest = active
    .filter { it.resourceKey == "numeric-0000-9999" }
    .maxByOrNull { parseVersion(it.version) }
```

`parseVersion` 将 `MAJOR.MINOR.PATCH` 转为三个整数后依次比较。响应、字段类型或 `schema_version` 不符合预期时，应把整次刷新视为失败，不覆盖旧索引。

### 离线缓存与下载失败保护

1. 把最后一次验证成功的索引原样保存到 `filesDir`，例如 `dictforge/index.json`。启动时先读本地索引，再异步刷新 Raw；刷新失败或 JSON 无效时保留原文件。
2. 使用 OkHttp `Cache` 缓存 Raw 响应可以减少流量，但 App 私有目录中的已验证索引才是可靠的离线来源。
3. 下载 `rawUrl(record.file)`。GitHub Releases 的 `file` 已是完整 URL，`rawUrl` 会原样返回；OkHttp 默认跟随 HTTPS 重定向。
4. 先写入同一目录下的 `.part` 临时文件，按实际读取字节数核对 `record.size`；完整后才替换正式文件。失败只删除临时文件，不删除或截断已安装版本。
5. 成功后再把新版本号、许可证和来源写入本地状态。更新索引失败不应影响已安装资源；远端 `disabled`/`deprecated` 也不应删除用户现有离线文件。

```kotlin
val client = OkHttpClient()

fun download(client: OkHttpClient, record: ResourceRecord, target: File) {
    require(record.status == "active")
    target.parentFile?.mkdirs()
    val part = File(target.parentFile, "${target.name}.part")
    try {
        val request = Request.Builder().url(rawUrl(record.file)).build()
        client.newCall(request).execute().use { response ->
            check(response.isSuccessful) { "HTTP ${response.code}" }
            val body = checkNotNull(response.body)
            part.outputStream().buffered().use { output ->
                body.byteStream().use { input -> input.copyTo(output) }
            }
        }
        check(part.length() == record.size) { "文件大小不符" }
        // API 21+：rename 在同一文件系统内原子替换旧文件。
        android.system.Os.rename(part.absolutePath, target.absolutePath)
    } catch (error: Exception) {
        part.delete()
        throw error
    }
}
```

应用清单需要 `android.permission.INTERNET`。网络只在刷新和下载时使用；读取缓存、已安装资源和显示许可证不需要网络。公开 Raw 与 Release 下载均不要求 GitHub 登录。

## 数据来源与许可证规范

- 项目代码和 DictForge 自行生成的样本采用根目录 [MIT License](LICENSE)。
- **每个第三方资源的许可证以该条目的 `license` 为准**，根 MIT 许可证不自动覆盖第三方数据。
- `source` 必须能定位到原始项目、具体文件/版本、官方文档，或说明可重复的生成算法；只写“网上收集”不合格。
- 贡献者必须有权再分发内容。许可证缺失、条款冲突或无法定位原始文件的候选只可登记为参考，不得导入。
- 自有实际采集必须来自自有或明确授权环境并脱敏；第三方实际密码列表只在具体文件具有明确许可证、来源可固定且体量适当时引入，不提交账号、真实网络名称、MAC、BSSID、企业凭据或个人信息。
- 统计结果必须提供原始数据集、样本范围、字段定义和计算方法，不编造数字、来源或覆盖率。

### 已提供候选来源的核实结论

详细记录见 [SOURCES.md](SOURCES.md)。截至 2026-12-28：

| 候选 | 已核实事实 | 当前处理 |
| --- | --- | --- |
| [Probable-Wordlists v2](https://github.com/berzerk0/Probable-Wordlists) | 作者将列表描述为真实密码聚合，并以 CC BY-SA 4.0 发布 | 定向导入 WPA 长度 Top 62 一个文件，保留上游许可证与署名 |
| [SecLists](https://github.com/danielmiessler/SecLists) | 仓库根 `LICENSE` 为 MIT；汇集多种列表，具体文件可能来自其他项目 | 仅镜像上述 Probable-Wordlists Top 62，固定到提交 `9d4bac7`；其余文件未导入 |
| [Kali wordlists](https://www.kali.org/tools/wordlists/) | 页面展示的是多个软件包提供的词表及符号链接，不能据此获得统一的再分发许可证 | 仅参考，未导入 |
| [zacheller/rockyou](https://github.com/zacheller/rockyou/blob/master/README.md) | README 描述的是 2009 年事件中的明文口令集合；核查的 `master` 根目录没有 LICENSE | 不导入；不把泄露明文作为仓库初始数据 |

## 验证与 CI

本地统一入口：

```bash
python3 scripts/validate.py
```

它检查 JSON 语法与 Schema、重复 `id`、重复 `resource_key + version`、每个 `resource_key` 只能有一个 `active` 版本、七个分类的目录/README/元数据、元数据与索引一致性、路径越界与分类归属、本地文件存在性、扩展名、文件大小、UTF-8 内容，以及 Release URL 结构。错误会带具体字段路径一次输出，任一错误都会返回非零退出码。

`.github/workflows/validate.yml` 在每次 `push` 和 `pull_request` 时安装 `requirements.txt`，先运行 18 项验证器回归测试，再校验真实仓库。工作流只使用公开依赖与只读仓库权限，不需要 GitHub Token 或任何私密凭据。

本项目不强制 SHA256；`size` 用于发现截断或索引失配，不等同于内容完整性签名。
