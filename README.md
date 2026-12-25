# CBDB 中国历代人物与文史专名拼音词库（全平台多输入法）

[![License: MITNC-1.1](https://img.shields.io/badge/License-MITNC--1.1-red.svg)](./LICENSE)
[![CBDB Data](https://img.shields.io/badge/CBDB-2026--12--19-blue)](https://github.com/cbdb-project/cbdb_sqlite)
[![Entries](https://img.shields.io/badge/词条数-261%2C560%20(简)%20%2F%20263%2C175%20(繁)-brightgreen)](#全平台一键直接下载)
[![Platforms](https://img.shields.io/badge/支持-Fcitx5%20%7C%20Rime%20%7C%20微软拼音%20%7C%20Gboard%20%7C%20macOS%20%7C%20搜狗%2FQQ%2F百度-orange)](#全平台一键直接下载)

基于 **中国历代人物传记资料库（CBDB, China Biographical Database）** 官方开源 SQLite 数据集构建的**多平台通用历史专名拼音/双拼词库**，覆盖 **Android / iOS / Windows / macOS / Linux** 常见输入法。

涵盖**历代人物正名与字号别称、历代官职、历史地名与朝代年号、古籍著述书名**四大类，并针对历史多音姓氏、古人名多音字、书目卷次清洗与日常打字防干扰做了专门校音与权重校准。

---

## 全平台一键直接下载

> **免登录直接点击文件名即可下载**；如需按「人物 / 官职 / 地名 / 古籍」单独导入，请下载对应分模块压缩包。

### 1. 小企鹅输入法 / Fcitx5（Android / Linux / macOS）

| 文件（点击直接下载） | 格式 | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | :---: | ---: | ---: | --- |
| [**`cbdb_chs.dict`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_chs.dict) | libime 二进制 | 简体 | 261,560 | 4.7 MB | **推荐首选**：安卓小企鹅/桌面 Fcitx5 直接导入，拼音双拼通用 |
| [**`cbdb_cht.dict`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_cht.dict) | libime 二进制 | 繁体 | 263,175 | 4.7 MB | 纯繁体用户（保留 CBDB 原始繁体） |
| [**`cbdb_chs.txt`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_chs.txt) | libime 文本 | 简体 | 261,560 | 8.0 MB | 可查阅、二次编辑 |
| [**`cbdb_cht.txt`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_cht.txt) | libime 文本 | 繁体 | 263,175 | 8.1 MB | 繁体纯文本源码 |
| [**`cbdb_by_category_dicts.zip`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_by_category_dicts.zip) | 压缩包 | 简+繁 | 4 分类 | 15 MB | 按人物/官职/地名/古籍拆分的独立词库 |

### 2. Rime 中州韵全家桶（雾凇拼音 / 朙月拼音 / 小狼毫 / 鼠须管 / 同文 / iOS 仓输入法）

| 文件（点击直接下载） | 格式 | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | :---: | ---: | ---: | --- |
| [**`cbdb_chs.dict.yaml`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/rime/cbdb_chs.dict.yaml) | Rime YAML | 简体 | 261,560 | 7.1 MB | **推荐**：直接挂载到 `rime_ice`（雾凇拼音）或 `luna_pinyin` |
| [**`cbdb_cht.dict.yaml`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/rime/cbdb_cht.dict.yaml) | Rime YAML | 繁体 | 263,175 | 7.1 MB | 繁体 Rime 词典 |
| [**`cbdb_rime_by_category.zip`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/rime/cbdb_rime_by_category.zip) | 压缩包 | 简+繁 | 4 分类 | 5.3 MB | 按分类拆分的 `.dict.yaml` 合集 |

### 3. Windows / Android / macOS / iOS 及国内主流输入法

| 适用输入法 | 文件（点击直接下载） | 词条数 | 体积 | 说明 |
| --- | --- | ---: | ---: | --- |
| **Windows 10/11 微软拼音** | [**`cbdb_mspinyin_top20k_chs.dat`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/mspinyin/cbdb_mspinyin_top20k_chs.dat) | 20,000 | 995 KB | 原生 `mschxudp` 二进制，精选 Top 2 万核心专名（贴合微软 2 万条导入上限） |
| **Gboard（安卓谷歌键盘）** | [**`cbdb_gboard_top30k_chs.zip`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/gboard/cbdb_gboard_top30k_chs.zip) | 30,000 | 294 KB | **推荐**：精选 3 万条防卡顿（另备 [完整 26 万条版](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/gboard/cbdb_gboard_full_chs.zip)） |
| **macOS / iOS 原生拼音** | [**`cbdb_macos_top5k_chs.plist`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/others/cbdb_macos_top5k_chs.plist) | 5,000 | 572 KB | 原生「文本替换」`.plist`，精选 Top 5,000 最核心历史专名，支持 iCloud 同步 |
| **搜狗输入法（PC）** | [**`cbdb_sogou_chs.txt`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/others/cbdb_sogou_chs.txt) | 261,152 | 5.8 MB | GBK 编码，搜狗 PC 端属性设置直接导入文本词库 |
| **搜狗 / QQ / 百度拼音合集** | [**`cbdb_sogou_qq_baidu_chs.zip`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/others/cbdb_sogou_qq_baidu_chs.zip) | 261,560 | 8.0 MB | 内含搜狗（GBK）、QQ（UTF-16）、百度（UTF-16）三份文本词库 |
| **微信 / 讯飞 / 手心 / 五笔等任意输入法** | [**`cbdb_universal_tsv.zip`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/others/cbdb_universal_tsv.zip) | 261,560 | 5.6 MB | UTF-8 通用表（含分类列），用 [深蓝词库转换](https://github.com/studyzy/imewlconverter) 一键转 50+ 种格式 |

> 也可前往 [Releases 页面](https://github.com/crbanana1/cbdb-fcitx5-dict/releases/latest) 查看版本记录。

---

## 各输入法导入教程

### 1. 安卓版小企鹅输入法（Fcitx5 for Android）
1. 在手机下载 [`cbdb_chs.dict`](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_chs.dict)；
2. 打开 **小企鹅输入法 5** → **附加组件** → **拼音（右侧齿轮）** → **词典** → 点击右下角 **+** 导入并勾选启用（或在文件管理器直接点击 `.dict` 文件，选择用小企鹅输入法打开）。

### 2. Linux / macOS 桌面端 Fcitx5
将 `cbdb_chs.dict` 放入对应目录并重启 Fcitx5：
- **Linux**：`~/.local/share/fcitx5/pinyin/dictionaries/`
- **macOS（fcitx5-macos）**：`~/Library/fcitx5/pinyin/dictionaries/`

### 3. Rime（雾凇拼音 `rime-ice` / 朙月拼音 / 小狼毫 / 鼠须管 / 同文 / 仓输入法）
1. 将 [`cbdb_chs.dict.yaml`](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/rime/cbdb_chs.dict.yaml) 放入 Rime 用户配置目录（如雾凇拼音的 `cn_dicts/` 或根目录）；
2. 在主词典文件的 `import_tables:` 下加入一行（例如在 `rime_ice.dict.yaml` 中添加 `- cn_dicts/cbdb_chs` 或 `- cbdb_chs`）：
   ```yaml
   import_tables:
     - cn_dicts/8105
     - cn_dicts/base
     - cn_dicts/ext
     - cn_dicts/cbdb_chs
   ```
3. 点击 **重新部署（Deploy）** 即可生效（全拼与双拼自动共用）。

### 4. Windows 10/11 系统自带微软拼音
1. 打开 **设置 → 时间和语言 → 语言 → 中文（简体）→ 语言选项 → 微软拼音 → 词库和自学习**；
2. 点击 **添加或编辑自定义短语 → 导入**，选择 [`cbdb_mspinyin_top20k_chs.dat`](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/mspinyin/cbdb_mspinyin_top20k_chs.dat) 即可。

### 5. Gboard（安卓谷歌键盘）
1. 在手机下载 [`cbdb_gboard_top30k_chs.zip`](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/gboard/cbdb_gboard_top30k_chs.zip)（**无需解压**）；
2. 打开 **Gboard 设置 → 字典 → 个人字典 → 中文（简体）** → 点击右上角 **⋮ → 导入**，选择该 `.zip` 文件。

### 6. macOS / iOS 系统自带拼音
- 在 Mac 上打开 **系统设置 → 键盘 → 文本替换**，直接将 [`cbdb_macos_top5k_chs.plist`](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/others/cbdb_macos_top5k_chs.plist) 拖入列表窗口即可导入，并可通过 iCloud 自动同步到 iPhone / iPad。

### 7. 搜狗 / QQ / 百度 / 微信输入法等
- **搜狗 PC 端**：右键状态栏 → **属性设置 → 词库 → 细胞词库/用户词库 → 导入文本词库**，选择 [`cbdb_sogou_chs.txt`](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/others/cbdb_sogou_chs.txt)。
- **微信输入法 / 讯飞 / 手心 / 五笔等其他输入法**：下载 [`cbdb_universal_tsv.zip`](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/others/cbdb_universal_tsv.zip) 或 `cbdb_chs.txt`，使用开源工具 **[深蓝词库转换（imewlconverter）](https://github.com/studyzy/imewlconverter)** 选择目标输入法一键转换。

---

## 收词与校音示例

词库并非简单照搬数据库原始文本，而是针对文史输入做了多轮清洗与校音：

| 类别 | 示例词条 | 词库拼音 | 说明 |
| --- | --- | --- | --- |
| 多音姓氏 | 查慎行 / 解缙 / 长孙无忌 / 尉迟敬德 / 种师道 | `zha'shen'xing` / `xie'jin` / `zhang'sun'wu'ji` / `yu'chi'jing'de` / `chong'shi'dao` | 内置历史单/复姓多音表，避免误读成 `cha`/`jie`/`chang` |
| 古人名多音字 | 魏了翁 / 楼钥 / 洪适 | `wei'liao'weng` / `lou'yue` / `hong'kuo` | 结合 CBDB 原生拼音字段与多音字集动态规划校音 |
| 高频别号称谓 | 苏东坡 / 王阳明 / 陶渊明 / 徐霞客 / 曹雪芹 / 白香山 | `su'dong'po` / `wang'yang'ming` / `tao'yuan'ming` / ... | 结合正名与字号自动拼合高频“姓+字/号”称谓 |
| 历代官职 | 给事中 / 御史大夫 / 同中书门下平章事 / 国子监祭酒 | `ji'shi'zhong` / `yu'shi'da'fu` / ... | 剔除 `知某州` 等占位词，文学雅称自动降权 |
| 历史地名与年号 | 会稽 / 番禺 / 歙县 / 乾兴 / 贞观 / 咸淳 | `kuai'ji` / `pan'yu` / `she'xian` / `qian'xing` / ... | 修正古地名异读与 OpenCC 对 `乾` 字的误简化 |
| 古籍书名 | 资治通鉴 / 剑南诗稿 / 三朝北盟会编 / 咸淳临安志 | `zi'zhi'tong'jian` / `jian'nan'shi'gao` / ... | 自动剥离 `:八十五卷`、`不分卷` 及现代数据库条目 |

---

## 常见问题（FAQ）

- **Q：双拼用户可以用吗？**
  可以。Fcitx5、Rime、微软拼音、Gboard 等主流输入法的双拼均与全拼共用同一套词库，直接导入即可生效。
- **Q：导入 26 万条历史词会不会干扰日常打字？**
  做了双重防干扰设计：① 按史料丰富度精选，已过滤掉 CBDB 中约 30 余万条孤立无传记的生僻人名和 `X氏`/`某` 占位词；② 权重经过平滑校准（Fcitx5 限制在 `[-0.75, +1.50]`，Rime 限制在 `[10, 2000]`），不会压过现代汉语日常高频词，同时保证同音历史人名按知名度优先排序（如 `su'shi` 优先出「苏轼」，`zhu'xi` 优先出「朱熹」）。
- **Q：我平时简繁都打，需要把简体版和繁体版同时导入吗？**
  不需要。建议只导入**简体版**，需要繁体输出时开启输入法内置的简繁转换（OpenCC）即可；只有长期纯繁体输入的用户才建议导入繁体版。

---

## 自行重新构建（更新至最新版 CBDB）

```bash
# 1. 安装依赖（Ubuntu / Debian 示例）
sudo apt-get install libime-bin
pip install pypinyin opencc-python-reimplemented

# 2. 从 CBDB 官方仓库下载最新 SQLite 数据库并解压
#    https://github.com/cbdb-project/cbdb_sqlite

# 3. 构建 Fcitx5 词库（.txt + .dict）
python3 build_cbdb_dict.py --db /path/to/cbdb.sqlite3 --out-dir ./output

# 4. 导出 Rime / 微软拼音 / Gboard / macOS / 搜狗 / QQ / 百度 / 通用 TSV 全平台词库
python3 export_multi_ime.py --src-dir ./output --dst-dir ./dicts
```

---

## 数据来源与许可

- **数据来源**：中国历代人物传记资料库（CBDB）由哈佛大学费正清中国研究中心、中央研究院历史语言研究所与北京大学中国古代史研究中心/数字人文研究中心共同维护：
  - CBDB 项目主页：https://cbdb.hsites.harvard.edu/
  - 北京大学数字人文研究中心 CBDB 在线检索系统：https://pkudh.org/project/cbdb/
  - CBDB 官方 SQLite 发布仓库：https://github.com/cbdb-project/cbdb_sqlite
- **代码、编排与文档许可（`MITNC-1.1`）**：本仓库中的原创构建与导出脚本（[`build_cbdb_dict.py`](./build_cbdb_dict.py)、[`export_multi_ime.py`](./export_multi_ime.py)）、清洗校音与权重编排逻辑及文档采用 **[MIT + No Capture License (MITNC-1.1)](./LICENSE)**（`SPDX-License-Identifier: LicenseRef-MITNC-1.1`）授权——对普通开发者、个人用户与科研团队照常免费开放使用、修改和分发，同时保留文本与数据挖掘权利，排除符合条款第 2 节定义的受限 AI 实体（Excluded Parties）抓取、训练或评测使用。
- **底层历史数据许可**：词库中的底层历代人物、职官、地名、书目数据衍生自 CBDB 公开数据集，仍受上游 [CBDB Data Licensing Terms](https://cbdb.hsites.harvard.edu/cbdb-data-licensing-terms)（含 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 及 CBDB 补充条款，详见 [`cbdb_sqlite/LICENSE.md`](https://github.com/cbdb-project/cbdb_sqlite/blob/master/LICENSE.md)）约束。引用或再分发词库数据时，请同时注明数据来源为 **China Biographical Database (CBDB)** 及所用版本（`cbdb_20261219`）。
