# -*- coding: utf-8 -*-
import io, os, shutil, zipfile

SRC = r"<USERPROFILE>\Documents\Paradox Interactive\Hearts of Iron IV\mod\1145"
WS = r"<WORKSPACE>"
PKG = os.path.join(WS, "build", "pkg3")
OUT = os.path.join(WS, "大明复兴_明清双线_1145.zip")
NAME = "大明复兴"

if os.path.isdir(PKG):
    shutil.rmtree(PKG)
MODDIR = os.path.join(PKG, "1145")
shutil.copytree(SRC, MODDIR)

mod_txt = ('version="1.0"\ntags={\n\t"Alternative History"\n\t"Historical"\n}\n'
           'name="%s"\nsupported_version="1.20.*"\npath="mod/1145"\n' % NAME)
desc_txt = ('version="1.0"\ntags={\n\t"Alternative History"\n\t"Historical"\n}\n'
            'name="%s"\nsupported_version="1.20.*"\n' % NAME)
io.open(os.path.join(PKG, "1145.mod"), "w", encoding="utf-8", newline="\n").write(mod_txt)
io.open(os.path.join(MODDIR, "descriptor.mod"), "w", encoding="utf-8", newline="\n").write(desc_txt)

readme = '''大明复兴 MOD 安装说明（明清双线版）

适用版本：钢铁雄心4 1.20.x

────────────────────────
一、安装
把压缩包里的两样东西：
  1145.mod
  1145 文件夹
一起放进：
  C:\\Users\\<你的用户名>\\Documents\\Paradox Interactive\\Hearts of Iron IV\\mod\\

正确结构：
  ...\\Hearts of Iron IV\\mod\\1145.mod
  ...\\Hearts of Iron IV\\mod\\1145\\descriptor.mod
  ...\\Hearts of Iron IV\\mod\\1145\\common\\...
  ...\\Hearts of Iron IV\\mod\\1145\\events\\...
  ...\\Hearts of Iron IV\\mod\\1145\\gfx\\...
  ...\\Hearts of Iron IV\\mod\\1145\\interface\\...
  ...\\Hearts of Iron IV\\mod\\1145\\localisation\\...

二、启用
1. 打开 Paradox 启动器
2. 所有已安装模组 → 找到「大明复兴」→ 加入播放列表并启用
3. 开始游戏
4. 如果国策图标显示问号，重启一次游戏

────────────────────────
三、玩法一：民国 → 大明
1. 选 1936 年中华民国（CHI）
2. 决议面板点「大明复兴」相关决议，或控制台 event MING.1
3. 选「恢复大明！」后国号改大明、换 116 个国策的大明树
4. 大明树分三条主干：
   - 政治主干（朝局、官僚、外交）
   - 军事主干（禁军、征战、海军、空军）
   - 经济主干（工业、扩建、星海）
   主干上挂小分支，逐级推进
5. 40 个末梢国策做成了决议，完成对应主干国策后在
   「军事国策 / 政治国策 / 经济国策」分类里解锁，每个 25 政治点
6. 三大系统在决议面板：
   - 朝局：皇权/士绅/军方三股势力平衡
   - 财政：债务与通胀，有危机事件
   - 军备：陆海空三家分预算
7. 决议「考文复古」可把全部文本切成古体字

四、玩法二：满洲国 → 大清
1. 选 1936 年满洲国（MAN）
2. 国策树上方是原版树，下方是新增支线
3. 先点原版「肃清总务厅」，然后：
   - 「独立战争」：武力路线
   - 「不战而复」：和平路线，傀儡日本、中日白和、直接复辟大清
4. 复辟后进入大清树，共 51 个国策、7 条支线：
   朝局 / 八旗 / 奉天工业 / 对日外交 / 渤海海军 / 航校 / 新政
5. 「清明争锋」3 条正统支线，配正统值决议，可对大明开战或划江而治
6. 26 个后续小国策做成了决议，完成对应支线末端后解锁

────────────────────────
五、图标
- 大明：红底黑龙 + 金徽，116 个国策各自独立
- 大清：黄龙旗底 + 金徽，51 个国策各自独立
- 两套图标互不共用，也不覆盖原版图标

六、注意
- 支持 1.20.x，其他版本不保证
- 改动较多，建议新开档
- 事件、决议文本分简繁古体三套，可随时切换

祝你玩得开心。
'''
io.open(os.path.join(PKG, "安装说明.txt"), "w", encoding="utf-8", newline="\r\n").write(readme)

if os.path.exists(OUT):
    os.remove(OUT)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for root, dirs, files in os.walk(PKG):
        for f in files:
            full = os.path.join(root, f)
            z.write(full, os.path.relpath(full, PKG))

print("zip:", OUT, round(os.path.getsize(OUT) / 1048576, 1), "MB", len(zipfile.ZipFile(OUT).namelist()), "files")
