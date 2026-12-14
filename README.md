# tvbox-spiders

TVBox csp spider jars + 订阅配置（纯静态文件，无构建）

## 仓库地址（先看这里，下载别到处找）

本套配置**同源双仓**，两个仓库内容一致，任选其一使用。

### GitHub（本仓库）

| 项 | 地址 |
|---|---|
| 仓库主页 | https://github.com/wgsjjj/tvbox-spiders |
| API 基址 | `https://api.github.com/repos/wgsjjj/tvbox-spiders` |
| 直连 raw | `https://raw.githubusercontent.com/wgsjjj/tvbox-spiders/main/` |
| 镜像 raw（国内可用） | `https://ghfast.top/https://raw.githubusercontent.com/wgsjjj/tvbox-spiders/main/` |

### CNB（国内主仓，结构不同，见下方路径表）

| 项 | 地址 |
|---|---|
| 仓库主页 | https://cnb.cool/wbox171751/wbox |
| raw 基址 | `https://cnb.cool/wbox171751/wbox/-/git/raw/main/` |
| API 基址 | `https://api.cnb.build/wbox171751/wbox/-/git/contents/` |

> **CNB 路径坑**：只有 `/-/git/raw/main/<path>` 能取到文件。`/-/raw/main/<path>` 返回的是 `Page not found` 的 HTML（实测 131651 字节 HTML，不是文件），不要用。

## 订阅

| 用途 | GitHub | CNB |
|---|---|---|
| 点播全量 | `<GH>/WBOX.json` | `<CNB>/01-vod/WBOX.json` |
| 体育（88看球+嗨球+咖啡+大米） | `<GH>/k88-1.json` | `<CNB>/02-sports/k88-1.json` |
| 点播 jar | `<GH>/wbox.jar` | `<CNB>/03-jar/wbox.jar` |

`<GH>` = `https://ghfast.top/https://raw.githubusercontent.com/wgsjjj/tvbox-spiders/main`
`<CNB>` = `https://cnb.cool/wbox171751/wbox/-/git/raw/main`

例（CNB 点播订阅，直接粘进 TVBox）：

```
https://cnb.cool/wbox171751/wbox/-/git/raw/main/01-vod/WBOX.json
```

例（GitHub 镜像，国内）：

```
https://ghfast.top/https://raw.githubusercontent.com/wgsjjj/tvbox-spiders/main/WBOX.json
```

`WBOX.json` 里第 1 项为 `piandi4k`（片帝，含 jar）。

## 两个仓库的文件对应关系

| GitHub 根目录 | CNB 路径 | 说明 |
|---|---|---|
| `WBOX.json` | `01-vod/WBOX.json` | 点播订阅，内容一致；spider 字段各自指向本仓 jar |
| — | `01-vod/WBOX-cnb.json` | 与 `01-vod/WBOX.json` 字节一致（同 sha），历史副本 |
| `v-51a73e30.json` | `01-vod/v-51a73e30.json` | 短链配置 |
| `k88-1.json` | `02-sports/k88-1.json` | 体育订阅 |
| `wbox.jar` | `03-jar/wbox.jar` | 主爬虫 jar，**两仓应保持同步** |
| `sports_v6.jar` | `03-jar/sports_v6.jar` | 体育 jar |
| `dami-spider.jar` | `03-jar/dami-spider.jar` | 大米直播 jar |
| `dongpian/*.java` | — | 片帝源码（GitHub 侧保留） |
| `README.md` | `04-docs/README.md` | 本文件（两份各自适配） |

## 合并后的 wbox.jar 结构（9 个 dex）

`wbox.jar` 是**多 dex 合并产物**，TVBox 通过全局 `spider` 一次性加载，站点用 `api: "csp_XXX"` 指到对应类。

| dex | 大小 | 承载 |
|---|---|---|
| `classes.dex` | 623,944 | 主体（官方 + 大量站点类），**改动时一字节不能动** |
| `classes2.dex` | 21,284 | 站点类 |
| `classes3.dex` | 22,800 | 站点类 |
| `classes4.dex` | 19,196 | 站点类 |
| `classes5.dex` | 19,708 | 站点类 |
| `classes6.dex` | 35,904 | `com.github.catvod.spider.Gulu`（咕噜，gulu_v14） |
| `classes7.dex` | 18,972 | 站点类 |
| `classes8.dex` | 9,920 | 站点类 |
| `classes9.dex` | 18,724 | 站点类 |

当前 `wbox.jar`：**442,048 字节**，md5 `fb98ee5238900302c1245a982e5f82f8`。

### 合并 gulu 的做法（可复现）

1. 取 `gulu_v14.jar` 的 `classes.dex`（35,904 字节）
2. 用二进制等长/同结构替换 `wbox.jar` 的 `classes6.dex`
3. `classes.dex` 与其余 dex 原样不动
4. 重算整包 md5，同步写进订阅的 `spider` 字段

> 站点已在全局 jar 里，**不要**再给 gulu 站单独挂 `jar` 覆盖，否则会重复加载、走旧版。

## 推送（GitHub 走 API，git 协议在此环境走不通）

### 为什么不用 git push

本机网络对 `github.com` 有 DNS 污染与 TLS 干扰：
`github.com` 解析出 `198.51.44.8` 等假地址、`raw.githubusercontent.com` 解析为 `0.0.0.0`。
`git push` 报 `Recv failure: Connection was aborted` / `Empty reply from server`。
`git config` 里的 `url.https://ghfast.top/https://github.com/.insteadof=https://github.com/`
在用 `-c ...insteadOf=` 清空时会反向把所有 URL 拼成双层前缀，直接 `fatal`。

**结论：走 HTTPS Git Data API 推送，绕开 git 传输层。**

### API 推送完整流程

凭证在 `~/.git-credentials`（`https://<user>:<token>@github.com`）。

```bash
API=https://api.github.com/repos/wgsjjj/tvbox-spiders
TOK=<github_pat_...>
H1="Authorization: Bearer $TOK"
H2="User-Agent: dsh-agent"
H3="Accept: application/vnd.github+json"
H4="X-GitHub-Api-Version: 2022-11-28"
```

**第 1 步 — 取远端当前 head**

```bash
curl -s -H "$H1" -H "$H2" -H "$H3" -H "$H4" "$API/git/ref/heads/main"
# → {"ref":"refs/heads/main","object":{"sha":"<BASE_COMMIT>"}}
```

**第 2 步 — 取 base commit 的 tree**

```bash
curl -s -H "$H1" -H "$H2" -H "$H3" -H "$H4" "$API/git/commits/<BASE_COMMIT>"
# → tree.sha = <BASE_TREE>

curl -s -H "$H1" -H "$H2" -H "$H3" -H "$H4" "$API/git/trees/<BASE_TREE>?recursive=1"
# 注意 ?recursive=1 必须带，否则只返回顶层
```

**第 3 步 — 建 blob（只对真正变了的文件）**

内容 base64 后 POST，返回 `sha`。已存在的相同内容可复用远端已有 blob sha，不必重建。

```bash
# 先判是否真的变：算 git blob sha1 与远端条目对比
git hash-object -- <file>

curl -s -X POST -H "$H1" -H "$H2" -H "$H3" -H "$H4" \
  -d "{\"encoding\":\"base64\",\"content\":\"$(base64 -w0 <file>)\"}" \
  "$API/git/blobs"
```

**第 4 步 — 建新 tree**

以 `BASE_TREE` 为底，只列出**变更项**。删除的文件给 `sha: null`。

```bash
curl -s -X POST -H "$H1" -H "$H2" -H "$H3" -H "$H4" \
  -d '{
    "base_tree": "<BASE_TREE>",
    "tree": [
      {"path":"wbox.jar","mode":"100644","type":"blob","sha":"<BLOB_JAR>"},
      {"path":"WBOX.json","mode":"100644","type":"blob","sha":"<BLOB_JSON>"},
      {"path":".gitignore","mode":"100644","type":"blob","sha":"<BLOB_GI>"},
      {"path":"gulu_v14.jar","mode":"100644","type":"blob","sha":null}
    ]
  }' "$API/git/trees"
```

**第 5 步 — 建 commit**

```bash
curl -s -X POST -H "$H1" -H "$H2" -H "$H3" -H "$H4" \
  -d '{
    "message":"<commit message>",
    "tree":"<NEW_TREE>",
    "parents":["<BASE_COMMIT>"]
  }' "$API/git/commits"
```

**第 6 步 — 移动 ref（原子生效）**

```bash
curl -s -X PATCH -H "$H1" -H "$H2" -H "$H3" -H "$H4" \
  -d '{"sha":"<NEW_COMMIT>","force":false}' \
  "$API/git/refs/heads/main"
```

`force:false` 时若远端已前进会 422，需回到第 1 步重取，避免覆盖别人提交。

**第 7 步 — 回读校验**

```bash
curl -s -H "$H1" -H "$H2" -H "$H3" -H "$H4" "$API/git/ref/heads/main"
curl -s -H "$H1" -H "$H2" -H "$H3" -H "$H4" "$API/repos/wgsjjj/tvbox-spiders/contents/wbox.jar"
# 比对 size 与 sha 是否为预期值
```

### PowerShell 版本（本机实用写法）

```powershell
$all  = Get-Content "$env:USERPROFILE\.git-credentials"
$cred = @($all | Where-Object { $_ -match 'github\.com' })[0]
$TOK  = [regex]::Match($cred,'^https://[^:]+:(.+?)@github\.com$').Groups[1].Value

$H = @{
  Authorization          = "Bearer $TOK"
  "User-Agent"           = "dsh-agent"
  Accept                 = "application/vnd.github+json"
  "X-GitHub-Api-Version" = "2022-11-28"
}
$API = "https://api.github.com/repos/wgsjjj/tvbox-spiders"

# 建 blob
$b64 = [Convert]::ToBase64String([IO.File]::ReadAllBytes($file))
$blob = Invoke-RestMethod "$API/git/blobs" -Headers $H -Method Post `
        -Body (@{encoding='base64';content=$b64} | ConvertTo-Json) -ContentType 'application/json'

# 建 tree
$tree = Invoke-RestMethod "$API/git/trees" -Headers $H -Method Post `
        -Body (@{base_tree=$BASETREE; tree=@(@{path='wbox.jar';mode='100644';type='blob';sha=$blob.sha})} | ConvertTo-Json -Depth 5) `
        -ContentType 'application/json'

# 建 commit
$cm = Invoke-RestMethod "$API/git/commits" -Headers $H -Method Post `
      -Body (@{message=$msg;tree=$tree.sha;parents=@($BASE)} | ConvertTo-Json) -ContentType 'application/json'

# 推 ref
Invoke-RestMethod "$API/git/refs/heads/main" -Headers $H -Method Patch `
  -Body (@{sha=$cm.sha;force=$false} | ConvertTo-Json) -ContentType 'application/json'
```

### 大文件注意

`wbox.jar` 442 KB，base64 后约 590 KB，远低于 blob API 上限；若后续 jar 超过 **100 MB**，
单 blob API 不可用，改走 `git push` 或 Git LFS。

## Cloudflare Workers 部署

本仓库是**纯静态资源**，无需构建。

### 配置（已在仓库内）

- `wrangler.jsonc` — `assets.directory: "./"`，直接部署根目录所有文件
- `.assetsignore` — 排除 `.git` / `*.py` / 日志
- `package.json` — 锁定 `wrangler@^4.171.1`，避免每次临时下载最新版

### Dashboard 构建设置

| 项 | 值 |
|---|---|
| **构建命令** | `npm install`（或留空） |
| **部署命令** | `npx wrangler deploy` |
| **根目录** | `/`（仓库根，非 monorepo） |

### 或本地部署

```bash
npm install
npx wrangler deploy
```

### 部署后的地址

```
https://tvbox-spiders.<你的子域>.workers.dev/WBOX.json
https://tvbox-spiders.<你的子域>.workers.dev/wbox.jar
```

**注意：Workers 免费版单文件最大 25 MB、单次部署总量 25 MB（压缩后）。本仓库约 19 MB 未压缩，可以过。**

## 目录说明

```
.
├── wrangler.jsonc          部署配置
├── .assetsignore           部署排除规则
├── package.json            wrangler 版本锁定
├── WBOX.json               ★ 主订阅（14 站，含片帝/咕噜）
├── wbox.jar                ★ 合并后 9-dex 主爬虫（442,048 字节）
├── k88-1.json              88看球 + 嗨球 + 咖啡直播订阅
├── sports_v6.jar           上面订阅用的 jar
├── dami-spider.jar         大米直播 jar
├── v-51a73e30.json         短链配置
├── dongpian/
│   ├── PianDi.java         片帝 spider 源码
│   └── Spider.java         基类 stub（编译用，不打包）
└── qr/                     m3u8 测试资源
```

## 文件校验（当前版本）

| 文件 | 大小 | MD5 |
|---|---|---|
| `wbox.jar` | 442,048 | `fb98ee5238900302c1245a982e5f82f8` |
| `sports_v6.jar` | 68,132 | `41aa4381da3461c85d5dd3ed0086c16a` |
| `dami-spider.jar` | 18,788 | `a965f879fe0ef938d5ec4d99ef51c6a0` |
| `WBOX.json` | 5,144 | `04c6858188dd46caafe3c0a5f1b616ba` |
| `k88-1.json` | 1,283 | `77427c4ac8ea06b76ec09d8d75992cd9` |

TVBox 的 `spider` 字段带 md5 校验，**换了 jar 必须同步改 md5**，否则加载失败。

## 片帝 spider 要点

详见 `tvbox-notes` 私有仓库的《经验与踩坑库.md》第 18 章，摘要：

- **签名**：`HMAC-SHA256(SECRET, "{METHOD}\n{path}\n{ts}\n{nonce}")` — 换行分隔，不是空格
- **搜索参数**：`q`（`keyword`/`search`/`query` 都被忽略）
- **详情懒解析**：只请求 `catalog`，线路名用预置常量，点播时才换票
- **`playback_source_id` 每集不同**：必须按 `label` 匹配
- **分类必须带 `sort=heat_desc`**：不带返回空
- **「最近更新」分类不存在**：`updated_desc`/`update_desc`/`latest` 全是空

## 咕噜（Gulu）要点

- 类名 `com.github.catvod.spider.Gulu`，位于合并 jar 的 `classes6.dex`
- parser id 取自 boot 里 `f4.f8` 的 loose varint，加 `FLAG_PID` 兜底
- `playerContent` 优先走官方 `op69` 的精确 pid 映射
- 站点在 `WBOX.json` 里用 `"api": "csp_Gulu"`，**不要再单独挂 `jar`**

## 更新记录

- `wbox.jar` 里的秒看爬虫（`com.github.catvod.spider.MiaoKan`）是重写版：
  - 账号随机（Fisher-Yates 洗牌，不是顺序轮询）
  - 每解析一条线路前强制 `refreshLogin()`
  - 去掉了原实现的 8 秒重登节流
  - `vodParse` 兼容 `data.json` 二次解析
- 咕噜 gulu_v14 并入 `classes6.dex`，两仓 jar 对齐为 `fb98ee52...`