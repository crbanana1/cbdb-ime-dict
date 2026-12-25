# CBDB 安卓版小企鹅输入法（Fcitx5 for Android）历史专名拼音词库

基于 **中国历代人物传记资料库（CBDB）** 官方 SQLite 公开版（`cbdb_20261219.sqlite3`）构建的 **libime 拼音/双拼词库**，适配 **安卓版小企鹅输入法（Fcitx5 for Android）** 以及桌面端 Fcitx5。

## 直接下载（手机免登录一键下载）

点击下方链接即可直接下载（也可进入 [`dicts/`](./dicts/) 目录下载）：

### 1. 合集词库（推荐直接导入）

| 文件 | 格式 | 简繁 | 词条数 | 体积 | 说明 |
| --- | --- | --- | ---: | ---: | --- |
| [**cbdb_chs.dict**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_chs.dict) | libime 二进制 | 简体 | 261,560 | 4.7 MB | **推荐**：安卓小企鹅直接导入，加载最快 |
| [**cbdb_chs.txt**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_chs.txt) | libime 文本 | 简体 | 261,560 | 8.0 MB | 可查阅、二次编辑，小企鹅导入时会自动转 `.dict` |
| [**cbdb_cht.dict**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_cht.dict) | libime 二进制 | 繁体 | 263,175 | 4.7 MB | 保留 CBDB 原始繁体 |
| [**cbdb_cht.txt**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_cht.txt) | libime 文本 | 繁体 | 263,175 | 8.1 MB | 繁体纯文本源码 |
| [**cbdb_by_category_dicts.zip**](https://github.com/crbanana1/cbdb-fcitx5-dict/raw/main/dicts/cbdb_by_category_dicts.zip) | 压缩包 | 简+繁 | — | 15 MB | 按人物/官职/地名/古籍拆分的独立词库合集 |

### 2. 分模块词库（按需单独启用，位于 `output/by_category/`）

- **历史人物（正名 + 字、号、谥号、封爵、庙号、别名及高热度“姓+字/号”）**：`cbdb_persons_chs.{dict,txt}`（185,191 条）、`cbdb_persons_cht.{dict,txt}`（186,514 条）
- **历代官职**：`cbdb_offices_chs.{dict,txt}`（22,570 条）、`cbdb_offices_cht.{dict,txt}`（22,656 条）
- **历史地名、朝代与年号**：`cbdb_places_chs.{dict,txt}`（7,790 条）、`cbdb_places_cht.{dict,txt}`（7,816 条）
- **古籍与著述书名**：`cbdb_books_chs.{dict,txt}`（47,088 条）、`cbdb_books_cht.{dict,txt}`（47,251 条）

## 安卓版小企鹅输入法导入步骤

### 方法一：直接通过设置导入（推荐）
1. 将 `output/cbdb_chs.dict`（或需要的分类 `.dict` / `.txt` 文件）传到手机。
2. 打开 **小企鹅输入法 5（Fcitx5 for Android）** App。
3. 进入 **附加组件 → 拼音（点击右侧齿轮） → 词典（Pinyin Dictionaries）**。
4. 点击右下角 **+** 号，选择 `cbdb_chs.dict` 完成导入，并确认开关已勾选。
5. 若平时也输入繁体，只需保留简体词库并在小企鹅内开启「简繁转换（OpenCC）」，或直接导入 `cbdb_cht.dict`。

### 方法二：文件管理器直接打开
小企鹅输入法 5 已注册 `.dict` 与 `.txt` 文件的打开方式，在系统文件管理器中点击 `cbdb_chs.dict`，选择用「小企鹅输入法 5」打开即可直接导入。

## 词库构建与清洗策略

- **精选降噪**：仅收录具备较丰富史料记录（传记来源、职官、著述、社会关系、入仕、别号或中文维基/中研院人名权威/ctext 收录）的历史人物，剔除约 30 余万条孤立无传记的无名小卒与 `某` / `未详` / `X氏` 占位符，减少日常打字干扰。
- **书目与别名清洗**：自动剥离古籍书名后的 `:八十五卷`、`不分卷` 等卷次注记与现代数字平台名称，并从 `(咸淳) 臨安志` 等方志格式提取 `咸淳临安志`、`临安志`。
- **多音姓氏与历史专名校音**：
  - 结合 CBDB 原生拼音字段与 `pypinyin` 多音字集做动态规划匹配，自动校正 `魏了翁 (wei'liao'weng)`、`楼钥 (lou'yue)`、`洪适 (hong'kuo)` 等历史名读音；
  - 内置历史多音姓氏表（`查 zha`、`解 xie`、`单 shan`、`曾 zeng`、`种 chong`、`长孙 zhang'sun`、`尉迟 yu'chi`、`耶律 ye'lv` 等）及历史地名/官职校音（`会稽 kuai'ji`、`番禺 pan'yu`、`歙县 she'xian`、`给事中 ji'shi'zhong`、`御史大夫 yu'shi'da'fu` 等）；
  - 修正 OpenCC 简繁转换对人名/年号中 `乾(qián)` 字的误简化（如保留 `乾兴`、`陈体乾`）。
- **权重校准**：按 `libime` 对数概率偏移刻度校准至 `[-0.75, +1.50]`，既保证同音历史专名按知名度排序（如 `su'shi` 优先出「苏轼」，`zhu'xi` 优先出「朱熹」），又不会覆盖日常高频现代汉语词汇。

## 重新构建（更新至最新版 CBDB）

```bash
# 依赖：sudo apt-get install libime-bin && pip install pypinyin opencc-python-reimplemented
python3 build_cbdb_dict.py --db /path/to/cbdb.sqlite3 --out-dir ./output
```

## 数据来源与许可

- 数据源：[CBDB (China Biographical Database)](https://cbdb.hsites.harvard.edu/) / [cbdb-project/cbdb_sqlite](https://github.com/cbdb-project/cbdb_sqlite)，数据使用遵循 CBDB Data Licensing Terms（学术及非商业使用请注明来源）。
- 构建脚本 `build_cbdb_dict.py` 可自由修改复用。
