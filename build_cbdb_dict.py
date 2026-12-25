#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
# Copyright (c) 2026 crbanana1
"""Build curated Fcitx5 (libime) Pinyin dictionaries from CBDB SQLite database.

Generates both Simplified Chinese (chs) and Traditional Chinese (cht) dictionaries
in libime text (.txt) and compiled binary (.dict) formats for Fcitx5 for Android
(安卓版小企鹅输入法) and desktop Fcitx5.
"""

from __future__ import annotations

import argparse
import math
import os
import re
import sqlite3
import subprocess
import tempfile
import unicodedata
from collections import defaultdict
from pathlib import Path

from opencc import OpenCC
from pypinyin import Style, lazy_pinyin, pinyin as pypinyin_full


# Pure CJK Unified Ideographs (BMP + Extension A)
CJK_RE = re.compile(r"^[\u4e00-\u9fff\u3400-\u4dbf]+$")

# Valid libime/Fcitx5 Pinyin syllables (will also be supplemented from sc.dict if available)
BASE_VALID_SYLLABLES = {
    "a", "ai", "an", "ang", "ao",
    "ba", "bai", "ban", "bang", "bao", "bei", "ben", "beng", "bi", "bian", "biao", "bie", "bin", "bing", "bo", "bu",
    "ca", "cai", "can", "cang", "cao", "ce", "cen", "ceng", "cha", "chai", "chan", "chang", "chao", "che", "chen", "cheng", "chi", "chong", "chou", "chu", "chua", "chuai", "chuan", "chuang", "chui", "chun", "chuo", "ci", "cong", "cou", "cu", "cuan", "cui", "cun", "cuo",
    "da", "dai", "dan", "dang", "dao", "de", "dei", "den", "deng", "di", "dia", "dian", "diao", "die", "ding", "diu", "dong", "dou", "du", "duan", "dui", "dun", "duo",
    "e", "ei", "en", "eng", "er",
    "fa", "fan", "fang", "fei", "fen", "feng", "fiao", "fo", "fou", "fu",
    "ga", "gai", "gan", "gang", "gao", "ge", "gei", "gen", "geng", "gong", "gou", "gu", "gua", "guai", "guan", "guang", "gui", "gun", "guo",
    "ha", "hai", "han", "hang", "hao", "he", "hei", "hen", "heng", "hm", "hng", "hong", "hou", "hu", "hua", "huai", "huan", "huang", "hui", "hun", "huo",
    "ji", "jia", "jian", "jiang", "jiao", "jie", "jin", "jing", "jiong", "jiu", "ju", "juan", "jue", "jun",
    "ka", "kai", "kan", "kang", "kao", "ke", "kei", "ken", "keng", "kong", "kou", "ku", "kua", "kuai", "kuan", "kuang", "kui", "kun", "kuo",
    "la", "lai", "lan", "lang", "lao", "le", "lei", "leng", "li", "lia", "lian", "liang", "liao", "lie", "lin", "ling", "liu", "lo", "long", "lou", "lu", "luan", "lun", "luo", "lv", "lve",
    "m", "ma", "mai", "man", "mang", "mao", "me", "mei", "men", "meng", "mi", "mian", "miao", "mie", "min", "ming", "miu", "mo", "mou", "mu",
    "n", "na", "nai", "nan", "nang", "nao", "ne", "nei", "nen", "neng", "ng", "ni", "nian", "niang", "niao", "nie", "nin", "ning", "niu", "nong", "nou", "nu", "nuan", "nun", "nuo", "nv", "nve",
    "o", "ou",
    "pa", "pai", "pan", "pang", "pao", "pei", "pen", "peng", "pi", "pian", "piao", "pie", "pin", "ping", "po", "pou", "pu",
    "qi", "qia", "qian", "qiang", "qiao", "qie", "qin", "qing", "qiong", "qiu", "qu", "quan", "que", "qun",
    "ran", "rang", "rao", "re", "ren", "reng", "ri", "rong", "rou", "ru", "rua", "ruan", "rui", "run", "ruo",
    "sa", "sai", "san", "sang", "sao", "se", "sen", "seng", "sha", "shai", "shan", "shang", "shao", "she", "shei", "shen", "sheng", "shi", "shou", "shu", "shua", "shuai", "shuan", "shuang", "shui", "shun", "shuo", "si", "song", "sou", "su", "suan", "sui", "sun", "suo",
    "ta", "tai", "tan", "tang", "tao", "te", "tei", "teng", "ti", "tian", "tiao", "tie", "ting", "tong", "tou", "tu", "tuan", "tui", "tun", "tuo",
    "wa", "wai", "wan", "wang", "wei", "wen", "weng", "wo", "wu",
    "xi", "xia", "xian", "xiang", "xiao", "xie", "xin", "xing", "xiong", "xiu", "xu", "xuan", "xue", "xun",
    "ya", "yan", "yang", "yao", "ye", "yi", "yin", "ying", "yo", "yong", "you", "yu", "yuan", "yue", "yun",
    "za", "zai", "zan", "zang", "zao", "ze", "zei", "zen", "zeng", "zha", "zhai", "zhan", "zhang", "zhao", "zhe", "zhei", "zhen", "zheng", "zhi", "zhong", "zhou", "zhu", "zhua", "zhuai", "zhuan", "zhuang", "zhui", "zhun", "zhuo", "zi", "zong", "zou", "zu", "zuan", "zui", "zun", "zuo",
}

# Polyphonic single-character surnames (Traditional & Simplified keys)
SURNAME_PINYIN_1 = {
    "曾": "zeng",
    "查": "zha",
    "單": "shan", "单": "shan",
    "解": "xie",
    "區": "ou", "区": "ou",
    "仇": "qiu",
    "朴": "piao",
    "樂": "yue", "乐": "yue",
    "種": "chong", "种": "chong",
    "蓋": "ge", "盖": "ge",
    "繁": "po",
    "員": "yun", "员": "yun",
    "折": "she",
    "闞": "kan", "阚": "kan",
    "賈": "jia", "贾": "jia",
    "沈": "shen",
    "任": "ren",
    "華": "hua", "华": "hua",
    "燕": "yan",
    "紀": "ji", "纪": "ji",
    "繆": "miao", "缪": "miao",
    "費": "fei", "费": "fei",
    "過": "guo", "过": "guo",
    "句": "gou",
    "柏": "bai",
    "冼": "xian",
    "秘": "bi",
    "翟": "zhai",
    "於": "yu", "于": "yu",
    "晁": "chao",
    "逄": "pang",
    "郇": "xun",
    "郗": "xi",
    "荀": "xun",
    "蒯": "kuai",
    "岑": "cen",
    "滕": "teng",
    "藺": "lin", "蔺": "lin",
    "譚": "tan", "谭": "tan",
    "龔": "gong", "龚": "gong",
    "甄": "zhen",
    "粘": "nian",
    "阿": "a",
    "那": "na",
    "葉": "ye", "叶": "ye",
    "种": "chong",
    "万": "wan",
    "萬": "wan",
    "俞": "yu",
    "褚": "chu",
    "鮑": "bao", "鲍": "bao",
    "畢": "bi", "毕": "bi",
    "焦": "jiao",
    "應": "ying", "应": "ying",
    "盛": "sheng",
    "宿": "su",
    "仰": "yang",
    "隗": "wei",
    "邴": "bing",
    "酆": "feng",
    "郤": "xi",
    "都": "du",
    "召": "shao",
    "薄": "bo",
    "陸": "lu", "陆": "lu",
    "呂": "lv", "吕": "lv",
    "閻": "yan", "阎": "yan",
}

# Compound surnames (checked before single-char surnames)
SURNAME_PINYIN_MULTI = {
    "愛新覺羅": ["ai", "xin", "jue", "luo"],
    "爱新觉罗": ["ai", "xin", "jue", "luo"],
    "阿史那": ["a", "shi", "na"],
    "長孫": ["zhang", "sun"], "长孙": ["zhang", "sun"],
    "尉遲": ["yu", "chi"], "尉迟": ["yu", "chi"],
    "万俟": ["mo", "qi"], "萬俟": ["mo", "qi"],
    "澹臺": ["tan", "tai"], "澹台": ["tan", "tai"],
    "單于": ["chan", "yu"], "单于": ["chan", "yu"],
    "樂正": ["yue", "zheng"], "乐正": ["yue", "zheng"],
    "司馬": ["si", "ma"], "司马": ["si", "ma"],
    "諸葛": ["zhu", "ge"], "诸葛": ["zhu", "ge"],
    "歐陽": ["ou", "yang"], "欧阳": ["ou", "yang"],
    "皇甫": ["huang", "fu"],
    "夏侯": ["xia", "hou"],
    "上官": ["shang", "guan"],
    "慕容": ["mu", "rong"],
    "宇文": ["yu", "wen"],
    "拓跋": ["tuo", "ba"], "拓拔": ["tuo", "ba"],
    "獨孤": ["du", "gu"], "独孤": ["du", "gu"],
    "令狐": ["ling", "hu"],
    "鮮于": ["xian", "yu"], "鲜于": ["xian", "yu"],
    "赫連": ["he", "lian"], "赫连": ["he", "lian"],
    "呼延": ["hu", "yan"],
    "完顏": ["wan", "yan"], "完颜": ["wan", "yan"],
    "納蘭": ["na", "lan"], "纳兰": ["na", "lan"],
    "耶律": ["ye", "lv"],
    "百里": ["bai", "li"],
    "公孫": ["gong", "sun"], "公孙": ["gong", "sun"],
    "公冶": ["gong", "ye"],
    "公羊": ["gong", "yang"],
    "穀梁": ["gu", "liang"], "谷梁": ["gu", "liang"],
    "淳于": ["chun", "yu"],
    "鍾離": ["zhong", "li"], "钟离": ["zhong", "li"],
    "軒轅": ["xuan", "yuan"], "轩辕": ["xuan", "yuan"],
    "亓官": ["qi", "guan"],
    "左丘": ["zuo", "qiu"],
    "太史": ["tai", "shi"],
    "申屠": ["shen", "tu"],
    "司徒": ["si", "tu"],
    "司空": ["si", "kong"],
    "司寇": ["si", "kou"],
    "南宮": ["nan", "gong"], "南宫": ["nan", "gong"],
    "東郭": ["dong", "guo"], "东郭": ["dong", "guo"],
    "西門": ["xi", "men"], "西门": ["xi", "men"],
    "端木": ["duan", "mu"],
    "聞人": ["wen", "ren"], "闻人": ["wen", "ren"],
    "仲孫": ["zhong", "sun"], "仲孙": ["zhong", "sun"],
    "叔孫": ["shu", "sun"], "叔孙": ["shu", "sun"],
    "季孫": ["ji", "sun"], "季孙": ["ji", "sun"],
    "羊舌": ["yang", "she"],
    "巫馬": ["wu", "ma"], "巫马": ["wu", "ma"],
    "漆雕": ["qi", "diao"],
    "微生": ["wei", "sheng"],
    "梁丘": ["liang", "qiu"],
    "夾谷": ["jia", "gu"], "夹谷": ["jia", "gu"],
}

# Historical phrase-level pinyin overrides (applied by substring match when appropriate)
PLACE_OVERRIDES = {
    "會稽": ["kuai", "ji"], "会稽": ["kuai", "ji"],
    "番禺": ["pan", "yu"],
    "六安": ["lu", "an"],
    "六合": ["lu", "he"],
    "歙縣": ["she", "xian"], "歙县": ["she", "xian"],
    "歙州": ["she", "zhou"],
    "單縣": ["shan", "xian"], "单县": ["shan", "xian"],
    "單州": ["shan", "zhou"], "单州": ["shan", "zhou"],
    "單父": ["shan", "fu"], "单父": ["shan", "fu"],
    "長安": ["chang", "an"], "长安": ["chang", "an"],
    "長沙": ["chang", "sha"], "长沙": ["chang", "sha"],
    "長樂": ["chang", "le"], "长乐": ["chang", "le"],
    "大宛": ["da", "yuan"],
    "龜茲": ["qiu", "ci"], "龟兹": ["qiu", "ci"],
    "吐蕃": ["tu", "bo"],
    "尉犁": ["yu", "li"],
    "鉛山": ["yan", "shan"], "铅山": ["yan", "shan"],
    "監利": ["jian", "li"], "监利": ["jian", "li"],
    "臨朐": ["lin", "qu"], "临朐": ["lin", "qu"],
    "邛崍": ["qiong", "lai"], "邛崃": ["qiong", "lai"],
    "盱眙": ["xu", "yi"],
    "洪洞": ["hong", "tong"],
    "華陰": ["hua", "yin"], "华阴": ["hua", "yin"],
    "華州": ["hua", "zhou"], "华州": ["hua", "zhou"],
    "亳州": ["bo", "zhou"],
    "句容": ["ju", "rong"],
    "於潛": ["yu", "qian"], "于潜": ["yu", "qian"],
    "重慶": ["chong", "qing"], "重庆": ["chong", "qing"],
    "朝邑": ["zhao", "yi"],
    "樂安": ["le", "an"], "乐安": ["le", "an"],
    "樂平": ["le", "ping"], "乐平": ["le", "ping"],
    "樂清": ["yue", "qing"], "乐清": ["yue", "qing"],
    "泌陽": ["bi", "yang"], "泌阳": ["bi", "yang"],
    "浚縣": ["xun", "xian"], "浚县": ["xun", "xian"],
    "濬縣": ["xun", "xian"],
    "繁峙": ["fan", "shi"],
    "蔚州": ["yu", "zhou"],
    "蔚縣": ["yu", "xian"], "蔚县": ["yu", "xian"],
    "解州": ["xie", "zhou"],
    "解縣": ["xie", "xian"], "解县": ["xie", "xian"],
    "費縣": ["fei", "xian"], "费县": ["fei", "xian"],
    "阿城": ["a", "cheng"],
    "阿克蘇": ["a", "ke", "su"], "阿克苏": ["a", "ke", "su"],
    "無錫": ["wu", "xi"], "无锡": ["wu", "xi"],
    "臨海": ["lin", "hai"], "临海": ["lin", "hai"],
    "廣陵": ["guang", "ling"], "广陵": ["guang", "ling"],
    "姑蘇": ["gu", "su"], "姑苏": ["gu", "su"],
}

OFFICE_SUBSTR_OVERRIDES = {
    "給事中": ["ji", "shi", "zhong"], "给事中": ["ji", "shi", "zhong"],
    "大夫": ["da", "fu"],
    "校尉": ["xiao", "wei"],
    "校書": ["jiao", "shu"], "校书": ["jiao", "shu"],
    "長史": ["zhang", "shi"], "长史": ["zhang", "shi"],
    "都督": ["du", "du"],
    "都護": ["du", "hu"], "都护": ["du", "hu"],
    "都統": ["du", "tong"], "都统": ["du", "tong"],
    "都察院": ["du", "cha", "yuan"],
    "都指揮": ["du", "zhi", "hui"], "都指挥": ["du", "zhi", "hui"],
    "都轉運": ["du", "zhuan", "yun"], "都转运": ["du", "zhuan", "yun"],
    "都水": ["du", "shui"],
    "都勾": ["du", "gou"],
    "都虞候": ["du", "yu", "hou"],
    "國子監": ["guo", "zi", "jian"], "国子监": ["guo", "zi", "jian"],
    "秘書": ["mi", "shu"], "秘书": ["mi", "shu"],
    "秘閣": ["mi", "ge"], "秘阁": ["mi", "ge"],
    "行省": ["xing", "sheng"],
    "行臺": ["xing", "tai"], "行台": ["xing", "tai"],
    "行軍": ["xing", "jun"], "行军": ["xing", "jun"],
    "提調": ["ti", "diao"], "提调": ["ti", "diao"],
    "參知": ["can", "zhi"], "参知": ["can", "zhi"],
    "中書省": ["zhong", "shu", "sheng"], "中书省": ["zhong", "shu", "sheng"],
    "尚書省": ["shang", "shu", "sheng"], "尚书省": ["shang", "shu", "sheng"],
    "門下省": ["men", "xia", "sheng"], "门下省": ["men", "xia", "sheng"],
    "朝議": ["chao", "yi"], "朝议": ["chao", "yi"],
    "朝奉": ["chao", "feng"],
    "朝請": ["chao", "qing"], "朝请": ["chao", "qing"],
    "朝散": ["chao", "san"],
    "將作監": ["jiang", "zuo", "jian"], "将作监": ["jiang", "zuo", "jian"],
    "軍器監": ["jun", "qi", "jian"], "军器监": ["jun", "qi", "jian"],
    "司天監": ["si", "tian", "jian"], "司天监": ["si", "tian", "jian"],
    "欽天監": ["qin", "tian", "jian"], "钦天监": ["qin", "tian", "jian"],
    "太常": ["tai", "chang"],
    "太僕": ["tai", "pu"], "太仆": ["tai", "pu"],
    "少府監": ["shao", "fu", "jian"], "少府监": ["shao", "fu", "jian"],
    "轉運": ["zhuan", "yun"], "转运": ["zhuan", "yun"],
    "提舉": ["ti", "ju"], "提举": ["ti", "ju"],
    "提刑": ["ti", "xing"],
    "提學": ["ti", "xue"], "提学": ["ti", "xue"],
    "解元": ["jie", "yuan"],
    "省試": ["sheng", "shi"], "省试": ["sheng", "shi"],
}

BOOK_SUBSTR_OVERRIDES = {
    "重修": ["chong", "xiu"],
    "重刊": ["chong", "kan"],
    "重訂": ["chong", "ding"], "重订": ["chong", "ding"],
    "重刻": ["chong", "ke"],
    "重編": ["chong", "bian"], "重编": ["chong", "bian"],
    "樂府": ["yue", "fu"], "乐府": ["yue", "fu"],
    "樂志": ["yue", "zhi"], "乐志": ["yue", "zhi"],
    "樂書": ["yue", "shu"], "乐书": ["yue", "shu"],
    "禮樂": ["li", "yue"], "礼乐": ["li", "yue"],
    "雅樂": ["ya", "yue"], "雅乐": ["ya", "yue"],
    "說文": ["shuo", "wen"], "说文": ["shuo", "wen"],
    "通鑑": ["tong", "jian"], "通鉴": ["tong", "jian"],
    "春秋左傳": ["chun", "qiu", "zuo", "zhuan"], "春秋左传": ["chun", "qiu", "zuo", "zhuan"],
    "左傳": ["zuo", "zhuan"], "左传": ["zuo", "zhuan"],
    "公羊傳": ["gong", "yang", "zhuan"], "公羊传": ["gong", "yang", "zhuan"],
    "穀梁傳": ["gu", "liang", "zhuan"], "谷梁传": ["gu", "liang", "zhuan"],
    "水滸傳": ["shui", "hu", "zhuan"], "水浒传": ["shui", "hu", "zhuan"],
    "列女傳": ["lie", "nv", "zhuan"], "列女传": ["lie", "nv", "zhuan"],
    "高僧傳": ["gao", "seng", "zhuan"], "高僧传": ["gao", "seng", "zhuan"],
    "世說新語": ["shi", "shuo", "xin", "yu"], "世说新语": ["shi", "shuo", "xin", "yu"],
    "貞觀": ["zhen", "guan"], "贞观": ["zhen", "guan"],
    "乾隆": ["qian", "long"],
    "乾道": ["qian", "dao"],
    "乾興": ["qian", "xing"], "乾兴": ["qian", "xing"],
    "乾德": ["qian", "de"],
}

# Studio / hall suffixes that should NOT be concatenated with surname to synthesize "姓+号"
STUDIO_SUFFIXES = (
    "堂", "齋", "斋", "軒", "轩", "亭", "窩", "窝", "館", "馆",
    "樓", "楼", "閣", "阁", "室", "園", "园", "莊", "庄", "院",
    "署", "坊", "祠", "廟", "庙", "臺", "台", "坪", "廬", "庐",
    "社", "閣", "閣", "房", "屋", "塾", "苑", "圃", "精舍", "草堂",
    "書院", "书院", "山房", "書屋", "书屋", "居士", "先生", "道人",
    "老人", "山人", "散人", "布衣", "野老", "病叟",
)

BAD_NAME_SUBSTRS = ("未詳", "未知", "某", "失名", "佚名", "不詳", "無名", "待考", "缺失", "不載")
BAD_PAREN_MARKERS = ("妻", "母", "女", "子", "姊", "妹", "兄", "弟", "婦", "妾", "夫", "父", "孫", "氏", "未詳", "佚", "原", "即", "詳", "考")
BAD_BOOK_RE = re.compile(
    r"(資料庫|數據庫|数据库|維基|维基|權威資料|权威资料|電子化計劃|电子化计划|電子版|电子版|量化|網絡|网络|網站|网站|系統|系统|平臺|平台|線上|线上|檢索|检索)"
)

# Clean trailing volume info like ":四十卷", "：十卷", "不分卷", "（新校）"
BOOK_VOL_RE = re.compile(r"[:：]\s*[一二三四五六七八九十百千萬零〇兩两\d]*\s*卷.*$")
BOOK_BU_FEN_RE = re.compile(r"[:：]?\s*不分卷.*$")
BOOK_TRAILING_PAREN_RE = re.compile(r"\s*[（(][^）)]*[）)]\s*$")
BOOK_LEADING_REIGN_RE = re.compile(r"^[（(]([\u4e00-\u9fff]{2,4})[）)]\s*(.+)$")


def normalize_syllable(s: str) -> str:
    """Normalize a raw pinyin syllable to libime format."""
    # Remove diacritics except ü
    s = s.strip().lower()
    s = s.replace("ü", "v").replace("ǖ", "v").replace("ǘ", "v").replace("ǚ", "v").replace("ǜ", "v")
    # Strip any remaining combining marks (e.g., from NFD)
    s = "".join(
        ch for ch in unicodedata.normalize("NFD", s)
        if unicodedata.category(ch) != "Mn"
    )
    s = re.sub(r"[^a-z]", "", s)
    if s == "lue":
        s = "lve"
    elif s == "nue":
        s = "nve"
    elif s in ("jv", "qv", "xv", "yv"):
        s = s[0] + "u"
    elif s in ("jve", "qve", "xve", "yve"):
        s = s[0] + "ue"
    elif s in ("jvan", "qvan", "xvan", "yvan"):
        s = s[0] + "uan"
    elif s in ("jvn", "qvn", "xvn", "yvn"):
        s = s[0] + "un"
    return s


def load_libime_syllables() -> set[str]:
    """Supplement valid syllable list with exact syllables from system sc.dict if present."""
    syllables = set(BASE_VALID_SYLLABLES)
    sc_path = Path("/usr/share/libime/sc.dict")
    if sc_path.exists():
        try:
            with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as tf:
                tmp_path = tf.name
            subprocess.run(
                ["libime_pinyindict", "-d", str(sc_path), tmp_path],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            with open(tmp_path, encoding="utf-8") as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 2:
                        for syl in parts[1].split("'"):
                            syllables.add(syl)
            os.unlink(tmp_path)
        except Exception:
            pass
    return syllables


class PinyinEngine:
    def __init__(self, valid_syllables: set[str]):
        self.valid = valid_syllables
        self.t2s = OpenCC("t2s")
        self._het_cache: dict[str, set[str]] = {}
        self._py_cache: dict[tuple, str | None] = {}

    DRY_QIAN_CONTEXT = set("旱燥枯淨净糧粮濕湿脆涸魚鱼肉果菜草柴貝贝")

    def to_simp(self, trad: str) -> str:
        s = self.t2s.convert(trad)
        # Preserve 乾 (qián, heaven/trigram/reign/name) when OpenCC t2s over-simplifies it to 干
        if "乾" in trad and len(trad) == len(s):
            chars = list(s)
            changed = False
            for i, tch in enumerate(trad):
                if tch == "乾" and chars[i] == "干":
                    left = trad[i - 1] if i > 0 else ""
                    right = trad[i + 1] if i + 1 < len(trad) else ""
                    if left not in self.DRY_QIAN_CONTEXT and right not in self.DRY_QIAN_CONTEXT:
                        chars[i] = "乾"
                        changed = True
            if changed:
                s = "".join(chars)
        return s

    def heteronyms(self, ch: str) -> set[str]:
        res = self._het_cache.get(ch)
        if res is not None:
            return res
        raw = pypinyin_full(ch, style=Style.NORMAL, heteronym=True, errors="ignore")
        s: set[str] = set()
        if raw and raw[0]:
            for item in raw[0]:
                ns = normalize_syllable(item)
                if ns in self.valid:
                    s.add(ns)
        self._het_cache[ch] = s
        return s

    def _split_cbdb_hint(self, hint: str | None, expected_len: int) -> list[str] | None:
        if not hint:
            return None
        # Only use space-separated hints that cleanly match character length
        tokens = [normalize_syllable(t) for t in re.split(r"[\s']+", hint.strip()) if t.strip()]
        if len(tokens) == expected_len and all(t in self.valid for t in tokens):
            return tokens
        return None

    def _match_concat_hint(self, hint: str | None, trad: str, simp: str) -> list[str] | None:
        """Match concatenated CBDB romanization (e.g. 'Wei Liaoweng') against each char's heteronyms."""
        if not hint:
            return None
        flat = normalize_syllable(hint)
        n = len(simp)
        if not flat or len(flat) < n or len(flat) > n * 6:
            return None
        char_hets = [
            sorted(self.heteronyms(simp[i]) | (self.heteronyms(trad[i]) if i < len(trad) else set()), key=len, reverse=True)
            for i in range(n)
        ]
        if any(not h for h in char_hets):
            return None

        memo: dict[tuple[int, int], list[str] | None] = {}

        def dp(idx: int, pos: int) -> list[str] | None:
            if idx == n:
                return [] if pos == len(flat) else None
            key = (idx, pos)
            if key in memo:
                return memo[key]
            for h in char_hets[idx]:
                if flat.startswith(h, pos):
                    rest = dp(idx + 1, pos + len(h))
                    if rest is not None:
                        res = [h] + rest
                        memo[key] = res
                        return res
            memo[key] = None
            return None

        return dp(0, 0)

    def convert(
        self,
        trad: str,
        simp: str,
        category: str,
        cbdb_hint: str | None = None,
        surname_trad: str | None = None,
        surname_pin: str | None = None,
    ) -> str | None:
        cache_key = (trad, simp, category, cbdb_hint or "", surname_trad or "", surname_pin or "")
        if cache_key in self._py_cache:
            return self._py_cache[cache_key]

        n = len(simp)
        # Base pinyin from simplified (better phrase dictionary in pypinyin)
        raw_syls = lazy_pinyin(simp, style=Style.NORMAL, errors=lambda x: ["?"] * len(x))
        if len(raw_syls) != n:
            self._py_cache[cache_key] = None
            return None
        syls = [normalize_syllable(s) for s in raw_syls]

        # If any char failed on simplified, try traditional char
        for i, s in enumerate(syls):
            if s not in self.valid:
                alt = lazy_pinyin(trad[i], style=Style.NORMAL, errors=lambda x: ["?"])
                if alt:
                    ns = normalize_syllable(alt[0])
                    if ns in self.valid:
                        syls[i] = ns

        # Traditional character disambiguation where Simplified merged distinct readings
        if len(trad) == n:
            for i, tch in enumerate(trad):
                if tch == "乾" and simp[i] == "乾":
                    syls[i] = "qian"
                elif tch == "乾" and syls[i] == "gan":
                    syls[i] = "qian"
                elif tch == "幹" and syls[i] == "qian":
                    syls[i] = "gan"
                elif tch == "於" and i == 0 and category == "person":
                    syls[i] = "yu"

        # Apply category-specific phrase/substring overrides
        if category == "place":
            for phrase, py_list in PLACE_OVERRIDES.items():
                if len(phrase) <= n:
                    for text_src in (trad, simp):
                        idx = text_src.find(phrase)
                        if idx != -1 and idx + len(py_list) <= n:
                            syls[idx:idx + len(py_list)] = py_list
                            break
        elif category == "office":
            for phrase, py_list in OFFICE_SUBSTR_OVERRIDES.items():
                if len(phrase) <= n:
                    for text_src in (trad, simp):
                        idx = text_src.find(phrase)
                        if idx != -1 and idx + len(py_list) <= n:
                            syls[idx:idx + len(py_list)] = py_list
                            break
        elif category == "book":
            for phrase, py_list in BOOK_SUBSTR_OVERRIDES.items():
                if len(phrase) <= n:
                    for text_src in (trad, simp):
                        idx = text_src.find(phrase)
                        if idx != -1 and idx + len(py_list) <= n:
                            syls[idx:idx + len(py_list)] = py_list
                            break
            # Book titles ending in 傳/传 almost always read "zhuan" (biography/commentary)
            if trad.endswith("傳") and not trad.endswith(("流傳", "相傳", "薪傳", "心傳")):
                syls[-1] = "zhuan"
        elif category == "nianhao":
            for phrase, py_list in BOOK_SUBSTR_OVERRIDES.items():
                if len(phrase) <= n:
                    for text_src in (trad, simp):
                        idx = text_src.find(phrase)
                        if idx != -1 and idx + len(py_list) <= n:
                            syls[idx:idx + len(py_list)] = py_list
                            break

        # Cross-check CBDB pinyin hint against pypinyin heteronyms
        hint_tokens = self._split_cbdb_hint(cbdb_hint, n)
        if hint_tokens:
            for i, ht in enumerate(hint_tokens):
                hets = self.heteronyms(simp[i]) | (self.heteronyms(trad[i]) if i < len(trad) else set())
                if ht in hets:
                    if category == "office" and simp[i] in ("大", "长", "给"):
                        continue
                    syls[i] = ht
        elif category == "person" and cbdb_hint:
            # Use heteronym-verified DP match for concatenated person names like "Wei Liaoweng" / "Lou Yue" / "Hong Kuo"
            dp_tokens = self._match_concat_hint(cbdb_hint, trad, simp)
            if dp_tokens:
                syls = dp_tokens

        # Apply authoritative surname overrides for person names (and synthesized 姓+字/号)
        if category == "person":
            matched_multi = False
            for k_len in (4, 3, 2):
                if n > k_len:
                    pref_t = trad[:k_len] if len(trad) == n else ""
                    pref_s = simp[:k_len]
                    if pref_t in SURNAME_PINYIN_MULTI:
                        syls[:k_len] = SURNAME_PINYIN_MULTI[pref_t]
                        matched_multi = True
                        break
                    if pref_s in SURNAME_PINYIN_MULTI:
                        syls[:k_len] = SURNAME_PINYIN_MULTI[pref_s]
                        matched_multi = True
                        break
            if not matched_multi:
                # First check explicit single-char surname table
                if len(trad) == n and trad[0] in SURNAME_PINYIN_1:
                    syls[0] = SURNAME_PINYIN_1[trad[0]]
                elif simp[0] in SURNAME_PINYIN_1:
                    syls[0] = SURNAME_PINYIN_1[simp[0]]
                elif surname_trad and len(surname_trad) == 1 and trad.startswith(surname_trad) and surname_pin:
                    sp = normalize_syllable(surname_pin)
                    hets = self.heteronyms(simp[0]) | self.heteronyms(trad[0])
                    if sp in hets:
                        syls[0] = sp

        # Final validation: every syllable MUST be in libime's valid syllable set
        if not all(s in self.valid for s in syls):
            self._py_cache[cache_key] = None
            return None

        result = "'".join(syls)
        self._py_cache[cache_key] = result
        return result


def clean_text_basic(s: str | None) -> str:
    if not s:
        return ""
    s = s.strip()
    # Strip outer square brackets if whole string is wrapped like [文忠]
    if s.startswith("[") and s.endswith("]") and "[" not in s[1:-1] and "]" not in s[1:-1]:
        s = s[1:-1].strip()
    return s


def is_clean_cjk(s: str, min_len: int, max_len: int) -> bool:
    if not s or not (min_len <= len(s) <= max_len):
        return False
    return bool(CJK_RE.match(s))


def compute_weight(raw_score: float, max_ref: float, floor: float = -0.80, ceil: float = 1.50) -> float:
    """Map raw positive frequency/richness score to calibrated libime log10 weight."""
    if raw_score <= 0:
        return round(floor, 4)
    ratio = math.log1p(raw_score) / math.log1p(max_ref)
    ratio = max(0.0, min(1.0, ratio))
    w = floor + ratio * (ceil - floor)
    return round(w, 4)


def extract_all(db_path: str, engine: PinyinEngine):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Authority source IDs (zhwiki, Sinica Person Authority, ctext)
    auth_ids = [
        r[0] for r in cur.execute("""
            SELECT c_textid FROM TEXT_CODES
            WHERE c_title_chn LIKE '%中文維基百科%'
               OR c_title_chn LIKE '%人名權威資料%'
               OR c_title_chn LIKE '%中國哲學書電子化計劃%'
        """)
    ]
    auth_set_sql = ",".join(str(x) for x in auth_ids) if auth_ids else "-1"

    print("1/5 Querying BIOG_MAIN richness signals...")
    person_query = f"""
    WITH
      src AS (SELECT c_personid, COUNT(*) n FROM BIOG_SOURCE_DATA GROUP BY c_personid),
      auth AS (SELECT DISTINCT c_personid, 1 has_auth FROM BIOG_SOURCE_DATA WHERE c_textid IN ({auth_set_sql})),
      off AS (SELECT c_personid, COUNT(*) n FROM POSTED_TO_OFFICE_DATA GROUP BY c_personid),
      txt AS (SELECT c_personid, COUNT(*) n FROM BIOG_TEXT_DATA GROUP BY c_personid),
      ass AS (SELECT c_personid, COUNT(*) n FROM ASSOC_DATA GROUP BY c_personid),
      kin AS (SELECT c_personid, COUNT(*) n FROM KIN_DATA GROUP BY c_personid),
      ent AS (SELECT c_personid, COUNT(*) n FROM ENTRY_DATA GROUP BY c_personid),
      alt AS (SELECT c_personid, COUNT(*) n FROM ALTNAME_DATA GROUP BY c_personid)
    SELECT
      b.c_personid,
      b.c_name_chn,
      b.c_name,
      b.c_surname_chn,
      b.c_surname,
      COALESCE(src.n, 0),
      COALESCE(auth.has_auth, 0),
      COALESCE(off.n, 0),
      COALESCE(txt.n, 0),
      COALESCE(ass.n, 0),
      COALESCE(kin.n, 0),
      COALESCE(ent.n, 0),
      COALESCE(alt.n, 0)
    FROM BIOG_MAIN b
    LEFT JOIN src ON b.c_personid = src.c_personid
    LEFT JOIN auth ON b.c_personid = auth.c_personid
    LEFT JOIN off ON b.c_personid = off.c_personid
    LEFT JOIN txt ON b.c_personid = txt.c_personid
    LEFT JOIN ass ON b.c_personid = ass.c_personid
    LEFT JOIN kin ON b.c_personid = kin.c_personid
    LEFT JOIN ent ON b.c_personid = ent.c_personid
    LEFT JOIN alt ON b.c_personid = alt.c_personid
    WHERE b.c_personid > 0 AND b.c_name_chn IS NOT NULL
    """

    # Store per-category entries as dict: (word, pinyin) -> best_weight
    cat_chs: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    cat_cht: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)

    def add_entry(cat: str, trad: str, weight: float, cbdb_hint: str | None = None,
                  surname_trad: str | None = None, surname_pin: str | None = None):
        simp = engine.to_simp(trad)
        if not is_clean_cjk(simp, 2, 10):
            return
        py = engine.convert(
            trad=trad,
            simp=simp,
            category=cat,
            cbdb_hint=cbdb_hint,
            surname_trad=surname_trad,
            surname_pin=surname_pin,
        )
        if not py:
            return
        k_s = (simp, py)
        if weight > cat_chs[cat].get(k_s, -999.0):
            cat_chs[cat][k_s] = weight
        k_t = (trad, py)
        if weight > cat_cht[cat].get(k_t, -999.0):
            cat_cht[cat][k_t] = weight

    # Keep person metadata for ALTNAME_DATA pass
    person_meta: dict[int, tuple[float, str, str]] = {}
    person_agg: dict[str, tuple[float, str | None, str | None, str | None]] = {}

    for row in cur.execute(person_query):
        pid, name_chn, name_pin, sur_chn, sur_pin, n_src, has_auth, n_off, n_txt, n_ass, n_kin, n_ent, n_alt = row
        rich = (
            n_src * 2
            + has_auth * 12
            + n_off * 2
            + n_txt * 4
            + n_ass * 1
            + n_kin * 1
            + n_ent * 2
            + n_alt * 2
        )
        person_meta[pid] = (rich, sur_chn or "", sur_pin or "")

        # Curated threshold:
        # Include if rich >= 14 (which automatically includes anyone with authority source + >=1 link),
        # OR authored >=1 text (n_txt >= 1, catches literary authors like 施耐庵/羅貫中),
        # OR has_auth == 1 (Wikipedia / Sinica Authority / ctext).
        if not (rich >= 14 or n_txt >= 1 or has_auth == 1):
            continue

        raw = name_chn.strip()
        candidates: list[str] = []
        # Handle parenthetical common name like 武曌(武則天)
        m = re.match(r"^([\u4e00-\u9fff\u3400-\u4dbf]{2,6})[（(]([\u4e00-\u9fff\u3400-\u4dbf]{2,6})[）)]$", raw)
        if m:
            base, paren = m.group(1), m.group(2)
            candidates.append(base)
            if not any(mk in paren for mk in BAD_PAREN_MARKERS):
                candidates.append(paren)
        else:
            candidates.append(raw)

        for cand in candidates:
            if not is_clean_cjk(cand, 2, 6):
                continue
            if cand.endswith("氏") or any(bad in cand for bad in BAD_NAME_SUBSTRS):
                continue
            prev = person_agg.get(cand)
            if prev is None:
                person_agg[cand] = (rich, name_pin, sur_chn, sur_pin)
            else:
                # Keep max richness + small bonus for multiple notable figures with same name
                best_r = max(prev[0], rich) + min(prev[0], rich) * 0.1
                person_agg[cand] = (best_r, prev[1] or name_pin, prev[2] or sur_chn, prev[3] or sur_pin)

    print(f"   Curated person main names: {len(person_agg)}")
    for trad, (score, name_pin, sur_chn, sur_pin) in person_agg.items():
        w = compute_weight(score, max_ref=1200.0, floor=-0.65, ceil=1.50)
        add_entry("person", trad, w, cbdb_hint=name_pin, surname_trad=sur_chn, surname_pin=sur_pin)

    print("2/5 Querying ALTNAME_DATA (字、号、谥号、封爵、庙号、别名)...")
    # Types: 3=别名/曾用名, 4=字, 5=室名/別號, 6=諡號, 8=封爵, 11=賜號, 14=廟號, 15=尊號, 19=法號, 20=道號, 0=未詳(high-richness only)
    allowed_alt_types = (0, 3, 4, 5, 6, 8, 11, 14, 15, 19, 20)
    alt_query = f"""
    SELECT c_personid, c_alt_name_type_code, c_alt_name_chn, c_alt_name
    FROM ALTNAME_DATA
    WHERE c_alt_name_type_code IN ({",".join(map(str, allowed_alt_types))})
      AND c_alt_name_chn IS NOT NULL
    """
    alt_added = 0
    synth_added = 0
    for pid, tcode, alt_chn, alt_pin in cur.execute(alt_query):
        meta = person_meta.get(pid)
        if not meta:
            continue
        rich, sur_chn, sur_pin = meta
        alt_clean = clean_text_basic(alt_chn)
        if not is_clean_cjk(alt_clean, 2, 6):
            continue
        if alt_clean.endswith("氏") or any(bad in alt_clean for bad in BAD_NAME_SUBSTRS):
            continue

        # Thresholds tuned by altname type to avoid 2-char clutter
        include_standalone = False
        if tcode in (3, 5, 8, 11, 14, 15, 19, 20):
            if rich >= 22 or (len(alt_clean) >= 3 and rich >= 14):
                include_standalone = True
        elif tcode in (4, 6):  # 字 / 諡號 (mostly 2 chars)
            if rich >= 55 or (len(alt_clean) >= 3 and rich >= 25):
                include_standalone = True
        elif tcode == 0:  # 未詳 (includes 杜少陵, 詩聖, 空空道人 for very famous people)
            if rich >= 40 and len(alt_clean) >= 3:
                include_standalone = True

        if include_standalone:
            # Slightly lower weight ceiling than primary name
            w = compute_weight(rich * 0.75, max_ref=1200.0, floor=-0.75, ceil=1.20)
            is_with_surname = bool(sur_chn and alt_clean.startswith(sur_chn))
            add_entry(
                "person",
                alt_clean,
                w,
                cbdb_hint=alt_pin,
                surname_trad=sur_chn if is_with_surname else None,
                surname_pin=sur_pin if is_with_surname else None,
            )
            alt_added += 1

        # Synthesize "姓 + 字/號" for notable persons (e.g. 陶潛+淵明->陶淵明, 徐弘祖+霞客->徐霞客, 曹霑+雪芹->曹雪芹)
        if tcode in (4, 5) and rich >= 26 and sur_chn and is_clean_cjk(sur_chn, 1, 2):
            if (
                len(alt_clean) == 2
                and not alt_clean.startswith(sur_chn)
                and not alt_clean.endswith(STUDIO_SUFFIXES)
            ):
                combo = sur_chn + alt_clean
                if is_clean_cjk(combo, 3, 4):
                    w_combo = compute_weight(rich * 0.85, max_ref=1200.0, floor=-0.65, ceil=1.30)
                    combo_hint = f"{sur_pin} {alt_pin}" if (sur_pin and alt_pin) else None
                    add_entry(
                        "person",
                        combo,
                        w_combo,
                        cbdb_hint=combo_hint,
                        surname_trad=sur_chn,
                        surname_pin=sur_pin,
                    )
                    synth_added += 1
            # For very prominent figures (rich >= 80), also strip 居士/先生/道人/山人 from 4-char style names
            # to synthesize famous appellations like 蘇軾+東坡居士->蘇東坡, 王守仁+陽明先生->王陽明, 白居易+香山居士->白香山
            elif (
                tcode == 5
                and rich >= 80
                and len(sur_chn) == 1
                and len(alt_clean) == 4
                and alt_clean.endswith(("居士", "先生", "道人", "山人", "散人"))
            ):
                stem = alt_clean[:2]
                if not stem.startswith(sur_chn) and not stem.endswith(STUDIO_SUFFIXES) and stem[0] not in "一二三四五六七八九十百千萬老小大":
                    combo = sur_chn + stem
                    w_combo = compute_weight(rich * 0.80, max_ref=1200.0, floor=-0.60, ceil=1.25)
                    add_entry(
                        "person",
                        combo,
                        w_combo,
                        cbdb_hint=None,
                        surname_trad=sur_chn,
                        surname_pin=sur_pin,
                    )
                    synth_added += 1

    print(f"   Altnames processed: {alt_added}, synthesized 姓+字/號: {synth_added}")

    print("3/5 Querying OFFICE_CODES (历代官职)...")
    office_query = """
    SELECT o.c_office_id, o.c_office_chn, o.c_office_pinyin, o.c_office_chn_alt, o.c_office_pinyin_alt,
           COUNT(p.c_personid) cnt
    FROM OFFICE_CODES o
    LEFT JOIN POSTED_TO_OFFICE_DATA p ON o.c_office_id = p.c_office_id
    WHERE o.c_office_id > 0 AND o.c_office_chn IS NOT NULL
    GROUP BY o.c_office_id
    """
    office_agg: dict[str, tuple[float, str | None]] = {}
    for oid, chn, pin, chn_alt, pin_alt, cnt in cur.execute(office_query):
        # Include attested offices (cnt >= 1) OR concise 2-5 char institutional titles
        if cnt < 1 and not (chn and 2 <= len(chn.strip()) <= 5):
            continue
        names_and_pins: list[tuple[str, str | None, float]] = [(chn, pin, float(cnt))]
        if chn_alt:
            alts = [x.strip() for x in re.split(r"[;；、]", chn_alt) if x.strip()]
            p_alts = [x.strip() for x in re.split(r"[;；]", pin_alt or "")] if pin_alt else []
            # Downweight literary/poetic aliases so they don't inherit primary office frequency
            alt_cnt = min(cnt * 0.02, 50.0)
            for idx, a in enumerate(alts):
                names_and_pins.append((a, p_alts[idx] if idx < len(p_alts) else None, alt_cnt))
        for raw_name, raw_pin, eff_cnt in names_and_pins:
            name = clean_text_basic(raw_name)
            # Strip parenthetical notes like "提舉(宋)"
            name = BOOK_TRAILING_PAREN_RE.sub("", name).strip()
            if not is_clean_cjk(name, 2, 8):
                continue
            if any(bad in name for bad in BAD_NAME_SUBSTRS):
                continue
            prev = office_agg.get(name)
            if prev is None:
                office_agg[name] = (eff_cnt, raw_pin)
            else:
                office_agg[name] = (prev[0] + eff_cnt, prev[1] or raw_pin)

    print(f"   Curated office titles: {len(office_agg)}")
    for trad, (cnt, raw_pin) in office_agg.items():
        w = compute_weight(cnt + 1.0, max_ref=15000.0, floor=-0.60, ceil=1.35)
        add_entry("office", trad, w, cbdb_hint=raw_pin)

    print("4/5 Querying ADDR_CODES + DYNASTIES + NIAN_HAO (历史地名、朝代与年号)...")
    addr_query = """
    WITH usage AS (
      SELECT c_addr_id, COUNT(*) n FROM BIOG_ADDR_DATA GROUP BY c_addr_id
      UNION ALL
      SELECT c_addr_id, COUNT(*) n FROM POSTED_TO_ADDR_DATA GROUP BY c_addr_id
    ),
    usage_sum AS (
      SELECT c_addr_id, SUM(n) cnt FROM usage GROUP BY c_addr_id
    )
    SELECT a.c_addr_id, a.c_name_chn, a.c_name, COALESCE(u.cnt, 0) cnt
    FROM ADDR_CODES a
    LEFT JOIN usage_sum u ON a.c_addr_id = u.c_addr_id
    WHERE a.c_addr_id > 0 AND a.c_name_chn IS NOT NULL
    """
    addr_agg: dict[str, tuple[int, str | None]] = {}
    for aid, chn, pin, cnt in cur.execute(addr_query):
        name = clean_text_basic(chn)
        name = BOOK_TRAILING_PAREN_RE.sub("", name).strip()
        if not is_clean_cjk(name, 2, 6):
            continue
        if any(bad in name for bad in BAD_NAME_SUBSTRS):
            continue
        # Curated: keep attested places (cnt >= 1) or standard administrative units (州/府/縣/郡/道/路/衛/軍)
        if cnt < 1 and not name.endswith(("州", "府", "縣", "县", "郡", "道", "路", "衛", "卫", "軍", "军")):
            continue
        prev = addr_agg.get(name)
        if prev is None:
            addr_agg[name] = (cnt, pin)
        else:
            addr_agg[name] = (prev[0] + cnt, prev[1] or pin)

    print(f"   Curated historical places: {len(addr_agg)}")
    for trad, (cnt, raw_pin) in addr_agg.items():
        w = compute_weight(cnt + 1, max_ref=5000.0, floor=-0.65, ceil=1.25)
        add_entry("place", trad, w, cbdb_hint=raw_pin)

    # Also add DYNASTIES and NIAN_HAO into "place" (historical geography & eras)
    dy_cnt = 0
    for (dname,) in cur.execute("SELECT DISTINCT c_dynasty_chn FROM DYNASTIES WHERE c_dy > 0 AND c_dynasty_chn IS NOT NULL"):
        dname = clean_text_basic(dname)
        if is_clean_cjk(dname, 2, 5) and not any(bad in dname for bad in BAD_NAME_SUBSTRS):
            add_entry("place", dname, 0.90)
            dy_cnt += 1

    nh_cnt = 0
    for nh, pin in cur.execute("SELECT DISTINCT c_nianhao_chn, c_nianhao_pin FROM NIAN_HAO WHERE c_nianhao_id > 0 AND c_nianhao_chn IS NOT NULL"):
        nh = clean_text_basic(nh)
        if is_clean_cjk(nh, 2, 4) and not any(bad in nh for bad in BAD_NAME_SUBSTRS):
            add_entry("place", nh, 0.70, cbdb_hint=None)
            nh_cnt += 1
    print(f"   Added dynasties: {dy_cnt}, reign eras (年号): {nh_cnt}")

    print("5/5 Querying TEXT_CODES (古籍与著述书名)...")
    book_query = """
    WITH
      bt AS (SELECT c_textid, COUNT(DISTINCT c_personid) n FROM BIOG_TEXT_DATA GROUP BY c_textid),
      bs AS (SELECT c_textid, COUNT(DISTINCT c_personid) n FROM BIOG_SOURCE_DATA GROUP BY c_textid)
    SELECT t.c_textid, t.c_title_chn, t.c_title, t.c_text_type_id,
           COALESCE(bt.n, 0) n_bt, COALESCE(bs.n, 0) n_bs
    FROM TEXT_CODES t
    LEFT JOIN bt ON t.c_textid = bt.c_textid
    LEFT JOIN bs ON t.c_textid = bs.c_textid
    WHERE t.c_textid > 0 AND t.c_title_chn IS NOT NULL
    """
    book_agg: dict[str, tuple[int, str | None]] = {}
    for tid, title_chn, title_pin, ttype, n_bt, n_bs in cur.execute(book_query):
        raw_t = title_chn.strip()
        if BAD_BOOK_RE.search(raw_t):
            continue
        # Curated filter: must be linked to at least 1 author/biog OR classified as classical primary text ('01...')
        is_primary = bool(ttype and str(ttype).startswith("01"))
        if n_bt == 0 and n_bs == 0 and not is_primary:
            continue

        # Clean volume suffixes & trailing parentheticals
        cleaned = BOOK_VOL_RE.sub("", raw_t).strip()
        cleaned = BOOK_BU_FEN_RE.sub("", cleaned).strip()
        cleaned = BOOK_TRAILING_PAREN_RE.sub("", cleaned).strip()
        # Strip book-title marks 《》
        cleaned = cleaned.strip("《》〈〉「」『』")

        variants: list[str] = []
        m_reign = BOOK_LEADING_REIGN_RE.match(cleaned)
        if m_reign:
            reign, rest = m_reign.group(1), m_reign.group(2).strip()
            variants.append(reign + rest)
            if len(rest) >= 3:
                variants.append(rest)
        else:
            variants.append(cleaned)

        score = n_bt * 3 + min(n_bs, 500) + (5 if is_primary else 0)
        for v in variants:
            v = clean_text_basic(v)
            if not is_clean_cjk(v, 2, 10):
                continue
            if any(bad in v for bad in BAD_NAME_SUBSTRS):
                continue
            prev = book_agg.get(v)
            if prev is None:
                book_agg[v] = (score, title_pin)
            else:
                book_agg[v] = (max(prev[0], score) + 1, prev[1] or title_pin)

    print(f"   Curated classical books & works: {len(book_agg)}")
    for trad, (score, raw_pin) in book_agg.items():
        w = compute_weight(score, max_ref=600.0, floor=-0.70, ceil=1.30)
        add_entry("book", trad, w, cbdb_hint=raw_pin)

    conn.close()
    return cat_chs, cat_cht


def write_and_compile(entries: dict[tuple[str, str], float], txt_path: Path, dict_path: Path) -> tuple[int, int]:
    """Write libime text dictionary and compile it with libime_pinyindict."""
    txt_path.parent.mkdir(parents=True, exist_ok=True)
    # Sort deterministically by pinyin, then descending weight, then word
    sorted_items = sorted(entries.items(), key=lambda kv: (kv[0][1], -kv[1], kv[0][0]))
    with open(txt_path, "w", encoding="utf-8", newline="\n") as f:
        for (word, py), weight in sorted_items:
            f.write(f"{word} {py} {weight:.4f}\n")

    res = subprocess.run(
        ["libime_pinyindict", str(txt_path), str(dict_path)],
        capture_output=True, text=True
    )
    if res.returncode != 0:
        raise RuntimeError(f"libime_pinyindict failed for {txt_path}: {res.stderr}")
    skipped = res.stderr.count("Skipped line")
    if skipped > 0:
        print(f"   WARNING: {skipped} skipped lines in {txt_path.name}:\n{res.stderr[:500]}")
    return len(sorted_items), skipped


def merge_categories(cat_map: dict[str, dict[tuple[str, str], float]]) -> dict[tuple[str, str], float]:
    merged: dict[tuple[str, str], float] = {}
    for entries in cat_map.values():
        for k, w in entries.items():
            if w > merged.get(k, -999.0):
                merged[k] = w
    return merged


def main():
    parser = argparse.ArgumentParser(description="Build CBDB Fcitx5 Pinyin dictionaries")
    parser.add_argument("--db", required=True, help="Path to CBDB sqlite3 file")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    by_cat_dir = out_dir / "by_category"
    out_dir.mkdir(parents=True, exist_ok=True)
    by_cat_dir.mkdir(parents=True, exist_ok=True)

    print("Loading valid libime syllables...")
    valid_syls = load_libime_syllables()
    print(f"Loaded {len(valid_syls)} valid pinyin syllables.")

    engine = PinyinEngine(valid_syls)
    cat_chs, cat_cht = extract_all(args.db, engine)

    print("\nCompiling combined dictionaries...")
    all_chs = merge_categories(cat_chs)
    all_cht = merge_categories(cat_cht)

    n_chs, sk_chs = write_and_compile(all_chs, out_dir / "cbdb_chs.txt", out_dir / "cbdb_chs.dict")
    n_cht, sk_cht = write_and_compile(all_cht, out_dir / "cbdb_cht.txt", out_dir / "cbdb_cht.dict")
    print(f"  cbdb_chs: {n_chs} entries (skipped={sk_chs}), dict size={(out_dir / 'cbdb_chs.dict').stat().st_size / 1024 / 1024:.2f} MB")
    print(f"  cbdb_cht: {n_cht} entries (skipped={sk_cht}), dict size={(out_dir / 'cbdb_cht.dict').stat().st_size / 1024 / 1024:.2f} MB")

    print("\nCompiling per-category Simplified & Traditional dictionaries...")
    cat_names = {
        "person": "cbdb_persons",
        "office": "cbdb_offices",
        "place": "cbdb_places",
        "book": "cbdb_books",
    }
    for cat_key, prefix in cat_names.items():
        nc, skc = write_and_compile(
            cat_chs[cat_key],
            by_cat_dir / f"{prefix}_chs.txt",
            by_cat_dir / f"{prefix}_chs.dict",
        )
        nt, skt = write_and_compile(
            cat_cht[cat_key],
            by_cat_dir / f"{prefix}_cht.txt",
            by_cat_dir / f"{prefix}_cht.dict",
        )
        print(f"  {prefix}: chs={nc} (skipped={skc}), cht={nt} (skipped={skt})")

    print("\nDone!")


if __name__ == "__main__":
    main()
