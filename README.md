# CBDB 历代人物与文史专名拼音词库（Fcitx5 / 安卓小企鹅输入法）

[![License: MITNC-1.1](https://img.shields.io/badge/License-MITNC--1.1-red.svg)](./LICENSE)
[![CBDB Data](https://img.shields.io/badge/CBDB-2026--12--19-blue)](https://github.com/cbdb-project/cbdb_sqlite)
[![Entries](https://img.shields.io/badge/词条数-261%2C560%20(简)%20%2F%20263%2C175%20(繁)-brightgreen)](#一键直接下载)
[![Fcitx5](https://img.shields.io/badge/适配-Fcitx5%20%2F%20安卓小企鹅输入法-orange)](https://github.com/fcitx5-android/fcitx5-android)

基于 **中国历代人物传记资料库（CBDB, China Biographical Database）** 官方开源 SQLite 数据集构建的 **Fcitx5（libime）拼音/双拼词库**，适用于 **安卓版小企鹅输入法（Fcitx5 for Android）** 以及 **Linux / macOS 桌面端 Fcitx5**。

适合文史学习、古籍阅读、历史论文写作与日常文史交流，涵盖**历代人物正名与字号别称、历代官职、历史地名与朝代年号、古籍著述书名**，并针对历史多音姓氏、古人名多音字与日常打字防干扰做了专门清洗与权重校准。

---

## 一键直接下载

> **不知道选哪个？直接下载第一行的 [`cbdb_chs.dict`](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_chs.dict) 即可**（拼音与双拼通用，安卓小企鹅直接导入，加载最快）。

### 合集词库（包含全部四类）

| 文件（点击直接下载） | 格式 | 简繁 | 词条数 | 体积 | 适用场景 |
| --- | --- | :---: | ---: | ---: | --- |
| [**`cbdb_chs.dict`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_chs.dict) | libime 二进制 | 简体 | 261,560 | 4.7 MB | **推荐首选**：安卓/桌面端直接导入，速度最快 |
| [**`cbdb_cht.dict`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_cht.dict) | libime 二进制 | 繁体 | 263,175 | 4.7 MB | 纯繁体输入用户（保留 CBDB 原始繁体） |
| [**`cbdb_chs.txt`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_chs.txt) | libime 文本 | 简体 | 261,560 | 8.0 MB | 可用文本编辑器查看、增删词条 |
| [**`cbdb_cht.txt`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_cht.txt) | libime 文本 | 繁体 | 263,175 | 8.1 MB | 繁体纯文本版，方便自行修改或转其他输入法 |

### 分模块词库（按需单独导入）

如果你只想导入其中某几类（例如只要历史人名或只要古籍书名），可下载分模块合集压缩包解压选用：

- [**`cbdb_by_category_dicts.zip`**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_by_category_dicts.zip)（15 MB，简繁各 4 份，均含 `.dict` 与 `.txt`）：
  - **历史人物（正名 + 字、号、谥号、封爵、庙号、别名及高频“姓+字/号”）**：`cbdb_persons_{chs,cht}`（185,191 / 186,514 条）
  - **历代官职**：`cbdb_offices_{chs,cht}`（22,570 / 22,656 条）
  - **历史地名、朝代与年号**：`cbdb_places_{chs,cht}`（7,790 / 7,816 条）
  - **古籍与著述书名**：`cbdb_books_{chs,cht}`（47,088 / 47,251 条）

> 也可前往 [Releases 页面](https://github.com/crbanana1/cbdb-fcitx5-dict/releases/latest) 查看版本历史。

---

## 安装与导入指南

### 安卓版小企鹅输入法（Fcitx5 for Android）

**方法一：在 App 设置中导入（推荐）**
1. 在手机浏览器中点击下载 [`cbdb_chs.dict`](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_chs.dict)。
2. 打开 **小企鹅输入法 5** → **附加组件** → **拼音（点击右侧齿轮图标）** → **词典（Pinyin Dictionaries）**。
3. 点击右下角 **+** 按钮，选中刚下载的 `cbdb_chs.dict` 导入，并确认其右侧开关已开启。

**方法二：文件管理器直接打开**
- 在手机系统文件管理器中点击已下载的 `.dict`（或 `.txt`）文件，选择用 **小企鹅输入法 5** 打开即可自动导入。

### 桌面端 Fcitx5（Linux / macOS）

1. 将下载的 `cbdb_chs.dict` 放入对应词典目录（目录不存在可手动新建）：
   - **Linux**：`~/.local/share/fcitx5/pinyin/dictionaries/`
   - **macOS（fcitx5-macos）**：`~/Library/fcitx5/pinyin/dictionaries/`
2. 重启 Fcitx5（或在 Fcitx5 设置 → 拼音 → 词典中启用）即可生效。

---

## 收词与校音示例

词库并非简单照搬数据库原始文本，而是针对文史输入做了多轮清洗与校音：

| 类别 | 示例词条 | 词库拼音 | 说明 |
| --- | --- | --- | --- |
| 多音姓氏 | 查慎行 / 解缙 / 长孙无忌 / 尉迟敬德 / 种师道 | `zha'shen'xing` / `xie'jin` / `zhang'sun'wu'ji` / `yu'chi'jing'de` / `chong'shi'dao` | 内置历史单/复姓多音表，避免读成 `cha`/`jie`/`chang` |
| 古人名多音字 | 魏了翁 / 楼钥 / 洪适 | `wei'liao'weng` / `lou'yue` / `hong'kuo` | 结合 CBDB 原生拼音字段与多音字集自动校音 |
| 高频别号称谓 | 苏东坡 / 王阳明 / 陶渊明 / 徐霞客 / 曹雪芹 / 白香山 | `su'dong'po` / `wang'yang'ming` / `tao'yuan'ming` / ... | 结合正名与字号自动拼合常见“姓+字/号”称谓 |
| 历代官职 | 给事中 / 御史大夫 / 同中书门下平章事 / 国子监祭酒 | `ji'shi'zhong` / `yu'shi'da'fu` / ... | 剔除 `知某州` 等占位词，文学雅称自动降权 |
| 历史地名与年号 | 会稽 / 番禺 / 歙县 / 乾兴 / 贞观 / 咸淳 | `kuai'ji` / `pan'yu` / `she'xian` / `qian'xing` / ... | 修正历史古地名异读与 OpenCC 对 `乾` 字的误简化 |
| 古籍书名 | 资治通鉴 / 剑南诗稿 / 三朝北盟会编 / 咸淳临安志 | `zi'zhi'tong'jian` / `jian'nan'shi'gao` / ... | 自动剥离 `:八十五卷`、`不分卷` 及现代数据库条目 |

---

## 常见问题（FAQ）

- **Q：双拼用户可以用吗？**
  可以。Fcitx5 的全拼与双拼共用同一套拼音词典，直接导入 `cbdb_chs.dict` 即可生效。
- **Q：导入 26 万条历史词会不会干扰日常打字？**
  做了双重防干扰设计：① 按史料丰富度精选，已过滤掉 CBDB 中约 30 余万条孤立无传记的生僻人名和 `X氏`/`某` 占位词；② 权重按 `libime` 对数概率刻度校准在 `[-0.75, +1.50]`，不会压过系统语言模型中的日常高频词，同时能保证同音历史人名按知名度优先排序（如 `su'shi` 优先出「苏轼」，`zhu'xi` 优先出「朱熹」）。
- **Q：我平时简繁都打，需要把简体版和繁体版同时导入吗？**
  不需要。建议只导入 **`cbdb_chs.dict`**，需要输出繁体时在小企鹅输入法中开启内置的 **简繁转换（OpenCC）** 即可；只有长期纯繁体输入的用户才建议单独导入 `cbdb_cht.dict`。

---

## 自行重新构建（更新至最新版 CBDB）

如需在未来 CBDB 数据更新后重新生成词库，可使用本仓库的 [`build_cbdb_dict.py`](./build_cbdb_dict.py)：

```bash
# 1. 安装依赖（Ubuntu / Debian 示例）
sudo apt-get install libime-bin
pip install pypinyin opencc-python-reimplemented

# 2. 从 CBDB 官方仓库下载最新 SQLite 数据库并解压
#    https://github.com/cbdb-project/cbdb_sqlite

# 3. 运行构建脚本（自动输出 .txt 和编译好的 .dict）
python3 build_cbdb_dict.py --db /path/to/cbdb.sqlite3 --out-dir ./output
```

---

## 数据来源与许可

- **数据来源**：中国历代人物传记资料库（CBDB）由哈佛大学费正清中国研究中心、中央研究院历史语言研究所与北京大学中国古代史研究中心/数字人文研究中心共同维护：
  - CBDB 项目主页：https://cbdb.hsites.harvard.edu/
  - 北京大学数字人文研究中心 CBDB 在线检索系统：https://pkudh.org/project/cbdb/
  - CBDB 官方 SQLite 发布仓库：https://github.com/cbdb-project/cbdb_sqlite
- **代码、编排与文档许可（`MITNC-1.1`）**：本仓库中的原创构建脚本（[`build_cbdb_dict.py`](./build_cbdb_dict.py)）、清洗校音与权重编排逻辑及文档采用 **[MIT + No Capture License (MITNC-1.1)](./LICENSE)**（`SPDX-License-Identifier: LicenseRef-MITNC-1.1`）授权——对普通开发者、个人用户与科研团队照常免费开放使用、修改和分发，同时保留文本与数据挖掘权利，排除符合条款第 2 节定义的受限 AI 实体（Excluded Parties）抓取、训练或评测使用。
- **底层历史数据许可**：词库中的底层历代人物、职官、地名、书目数据衍生自 CBDB 公开数据集，仍受上游 [CBDB Data Licensing Terms](https://cbdb.hsites.harvard.edu/cbdb-data-licensing-terms)（含 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 及 CBDB 补充条款，详见 [`cbdb_sqlite/LICENSE.md`](https://github.com/cbdb-project/cbdb_sqlite/blob/master/LICENSE.md)）约束。引用或再分发词库数据时，请同时注明数据来源为 **China Biographical Database (CBDB)** 及所用版本（`cbdb_20261219`）。
