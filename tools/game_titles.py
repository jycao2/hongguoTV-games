#!/usr/bin/env python3
"""ROM 短名 →（中文游戏名，英文原名）映射；同时用于搜索（英文保留在 desc 中）。"""
import re

TITLES = {
    # CPS1
    "1941": ("1941：反击战", "1941: Counter Attack"),
    "3wonders": ("三大奇迹", "Three Wonders"),
    "captcomm": ("名将", "Captain Commando"),
    "cawing": ("航母战机", "Carrier Air Wing"),
    "cworld2j": ("卡普空世界2", "Adventure Quiz Capcom World 2"),
    "ffight": ("快打旋风", "Final Fight"),
    "forgottn": ("遗忘世界", "Forgotten Worlds"),
    "ghouls": ("大魔界村", "Ghouls'n Ghosts"),
    "knights": ("圆桌骑士", "Knights of the Round"),
    "kod": ("龙王战士", "The King of Dragons"),
    "megaman": ("洛克人：力量之战", "Mega Man: The Power Battle"),
    "mercs": ("雇佣兵", "Mercs"),
    "msword": ("魔法剑", "Magic Sword: Heroic Fantasy"),
    "mtwins": ("双生小子", "Mega Twins / Chiki Chiki Boys"),
    "nemo": ("尼莫船长", "Nemo"),
    "pang3": ("泡泡龙3", "Pang! 3"),
    "pnickj": ("甜点拼图", "Pnickies"),
    "qad": ("龙之问答", "Quiz & Dragons"),
    "qtono2": ("殿下野望问答2", "Quiz Tonosama no Yabou 2"),
    "strider": ("疾风忍者", "Strider"),
    "unsquad": ("联合国战队", "U.N. Squadron"),
    "varth": ("瓦尔士：雷霆行动", "Varth: Operation Thunderstorm"),
    "willow": ("威洛", "Willow"),
    # CPS2
    "csclub": ("卡普空运动俱乐部", "Capcom Sports Club"),
    "ecofghtr": ("生态战士", "Eco Fighters"),
    "megaman2": ("洛克人2：力量战士", "Mega Man 2: The Power Fighters"),
    "mpangj": ("强力泡泡", "Mighty! Pang"),
    "qndream": ("七彩梦问答", "Quiz Nanairo Dreams"),
    "spf2t": ("超级街霸方块2", "Super Puzzle Fighter II Turbo"),
    # NeoGeo
    "androdun": ("银河战机", "Andro Dunos"),
    "bakatono": ("笨蛋殿下麻将", "Bakatonosama Mahjong Manyuuki"),
    "bjourney": ("蓝之旅程", "Blue's Journey / Raguy"),
    "crsword": ("双剑战士", "Crossed Swords"),
    "diggerma": ("挖土人", "Digger Man"),
    "eightman": ("八号机器人", "Eight Man"),
    "flipshot": ("空战翻转", "Battle Flip Shot"),
    "gururin": ("咕噜琳", "Gururin"),
    "joyjoy": ("欢乐益智", "Puzzled / Joy Joy Kid"),
    "kof94": ("拳皇 '94", "The King of Fighters '94"),
    "kof95": ("拳皇 '95", "The King of Fighters '95"),
    "kof96": ("拳皇 '96", "The King of Fighters '96"),
    "kof97": ("拳皇 '97", "The King of Fighters '97"),
    "kof98": ("拳皇 '98", "The King of Fighters '98 - Dream Match Never Ends"),
    "lbowling": ("联盟保龄球", "League Bowling"),
    "legendos": ("明日之丈传说", "Legend of Success Joe / Ashita no Joe Densetsu"),
    "lresort": ("末日战机", "Last Resort"),
    "mahretsu": ("麻将狂烈传", "Mahjong Kyo Retsuden"),
    "minasan": ("大家好大富翁", "Minasan no Okagesamadesu! Dai Sugoroku Taikai"),
    "neogeo": ("NeoGeo 系统 BIOS", "Neo Geo MVS system"),
    "neomrdo": ("新挖宝先生", "Neo Mr. Do!"),
    "neonopon": ("新面板消消乐", "Neo No Panepon"),
    "neopong": ("新乒乓", "Neo Pong"),
    "panicbom": ("恐慌炸弹", "Panic Bomber"),
    "pbobblen": ("泡泡龙", "Puzzle Bobble / Bust-A-Move"),
    "puzzledp": ("拼图碰碰", "Puzzle De Pon!"),
    "quizdais": ("问答大搜查线", "Quiz Daisousa Sen"),
    "trally": ("狂飙拉力赛", "Thrash Rally"),
    "vliner": ("银河快线", "V-Liner"),
}


# FC/NES 中文 ROM：id → (中文标题, 英文原名)
FC_META = {
    "fc_supermario": ("超级马里奥兄弟", "Super Mario Bros."),
    "fc_contra": ("魂斗罗", "Contra"),
    "fc_supercontra": ("超级魂斗罗", "Super Contra"),
    "fc_tank": ("坦克大战", "Battle City"),
    "fc_doubledragon": ("双截龙", "Double Dragon"),
    "fc_1942": ("1942", "1942"),
    "fc_1944": ("1944", "1944"),
    "fc_chipndale": ("松鼠大作战", "Chip 'n Dale Rescue Rangers"),
    "fc_castlevania": ("恶魔城", "Castlevania"),
    "fc_megaman2": ("洛克人2：威利博士之谜", "Mega Man 2"),
    "fc_bomberman": ("炸弹人", "Bomberman"),
    "fc_tenshigokoku2": ("吞食天地2：诸葛孔明传", "Destiny of an Emperor II"),
    "fc_sanguozhi2": ("三国志2：霸王的大陆", "Sangokushi II: Haou no Tairiku"),
    "fc_goonies": ("七宝奇谋", "The Goonies II"),
}


def lookup(stem):
    """返回 (中文名, 描述)；未收录时回退到短名规范化标题。"""
    entry = TITLES.get(stem.lower())
    if entry:
        return entry[0], entry[1]
    return title_of(stem), ""


def title_of(stem):
    words = re.split(r"[_\-.]+", stem)
    return " ".join(w[:1].upper() + w[1:] for w in words if w)
