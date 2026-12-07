# 大明复兴 / Great Ming Restoration

A Hearts of Iron IV mod that turns the Republic of China into the Great Ming and expands Manchukuo into the Great Qing.

钢铁雄心4 模组：中华民国 → 大明，满洲国 → 大清。

![Ming tree](docs/screenshots/ming_tree.png)

## Features / 内容

### 民国 → 大明
- 116 个国策，政治 / 军事 / 经济三条主干，主干带侧枝
- 40 个末梢国策转为决议，完成对应主干后解锁
- 三套系统：朝局（皇权/士绅/军方）、财政（债务/通胀/危机）、军备（陆海空预算）
- 「考文复古」：全部文本切换为古体字
- 神机营、神机新军编制

### 满洲国 → 大清
- 原版树下方扩展 51 个国策，7 条支线 + 3 条正统支线
- 「不战而复」和平路线：傀儡日本、中日白和、直接复辟大清
- 清明争锋：正统值、正统之争、天下共主、划江而治
- 26 个后续国策转为决议

### 状态系统（按月结算）
- 正统值：4 档状态精神，70/90 两档明显跃升
- 权力平衡：皇权/军方/士林，任一方过 40 触发对应路线精神
- 军费：三军预算任一过 50 触发“偏给”，另两军吃惩罚
- 债务/通胀：过高时附加“债台高筑”“钞法败坏”
- 完成「万国来朝」解锁「藩属」决议，可吞并全部附属国并设为核心
- 神族觉醒：15 个现有国策累积神性，自动升四层神族精神
- 主动决议：背水一战、大阅、三段击总攻、宝船巡游、索取朝贡
- 北伐/南征/港澳按 1936 地图宣称，多势力各自独立宣战

### 图标
- 大明：红底黑龙 + 金徽，116 张独立图标
- 大清：黄龙旗底 + 金徽，51 张独立图标
- 互不共用，也不覆盖原版图标

## Install / 安装

1. Download the latest release (or clone this repo and copy `mod/`).
2. Put it under:
   `Documents\Paradox Interactive\Hearts of Iron IV\mod\1145`
3. Put `1145.mod` next to the folder:
   ```
   mod/
     1145.mod
     1145/descriptor.mod
     1145/common/...
   ```
4. Enable **大明复兴** in the Paradox launcher.

## Repository layout / 目录

```
mod/            the mod itself (this is what players install)
tools/          Python build / QA scripts used to generate and verify the mod
docs/           screenshots
```

## Build / 构建

The mod is generated and validated by Python scripts in `tools/`.
Paths inside the scripts are placeholders (`<WORKSPACE>`, `<HOI4_DIR>`, `<MOD_DEPLOY_DIR>`) — set them to your local paths first.

Typical flow:
```bash
python tools/dedicated_icons.py    # build focus icons
python tools/deploy.py             # sync into the game mod folder
python tools/qa_full.py            # quick QA
python tools/global_check2.py      # full consistency check
```

## Compatibility / 兼容性

- HOI4 1.20.x
- Overrides the vanilla Manchukuo tree and disables the DLC Manchukuo tree for MAN on purpose
- New game recommended

## Reference / 参考

- docs/hoi4_reference/effects.md — 原版效果、触发器、修正器提取表
- docs/hoi4_reference/modifiers.txt — 修正器白名单
- docs/hoi4_reference/effects_raw.txt — 原版脚本键名频次

## Credits / 致谢

- Art direction and reference images: the mod author
- Built with Python + Pillow

## License / 许可

- Build scripts (`tools/`): MIT
- Mod content (focus trees, events, localisation, icons, art): all rights reserved by the author.
  Free to download, play and redistribute unmodified. Commercial use is not allowed.
- Hearts of Iron IV and its assets belong to Paradox Interactive.
