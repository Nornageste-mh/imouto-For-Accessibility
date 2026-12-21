# 附加条款与免责声明 / Additional Terms and Disclaimer

> **适用关系**：本文件是对仓库根目录 [`LICENSE`](LICENSE)（MIT 许可）的补充说明
> 与明确化，**不缩减** MIT 许可已授予的任何权利。若两者冲突，以 MIT 许可为准。
> 本文件由开源项目通用模板改写，**不构成法律意见**。

================================================================================
附加条款 / ADDITIONAL TERMS
================================================================================

1. 署名 / Attribution
---------------------

凡复制、修改、分发本软件，或以本软件为基础创作衍生作品，均须以显著方式标注：

  (a) 原始出处：https://github.com/Nornageste-mh/imouto-For-Accessibility，以及作者 Nornageste-mh；
  (b) 若发生修改，须注明「已修改」及修改要点，不得让他人误以为修改版
      出自原作者或获得原作者背书。

标注位置可为 README、项目文档、关于界面、发行说明或源码头部之一，
且须随分发物一同提供。

Any copy, modification, distribution, or derivative work must prominently
credit the origin: this repository's URL and the author Nornageste-mh. If you
changed anything, state that it was modified. Do not imply that a modified
version was produced or endorsed by the original author.

2. 非官方声明 / Unofficial Project
----------------------------------

本软件是非官方的第三方无障碍辅助项目，与本软件所适配的游戏、软件、平台
及其开发商、发行商、版权方不存在任何隶属、合作、赞助、授权或背书关系。
相关商标、作品名称与内容的全部权利归各自权利人所有。

This is an unofficial, third-party accessibility project. It is not
affiliated with, authorized by, sponsored by, or endorsed by any game,
software, platform, developer, or publisher that it is designed to work with.
All trademarks and content remain the property of their respective owners.

3. 免责与责任限制 / Disclaimer and Limitation of Liability
----------------------------------------------------------

本软件按「现状」提供，不附带任何形式的明示或默示担保。在适用法律允许的
最大范围内，作者与贡献者对因使用或无法使用本软件而产生的任何直接、间接、
附带、特殊、惩罚性或后果性损害均不承担责任。这包括但不限于：

  (a) 游戏存档损坏、丢失或无法读取，游戏无法启动、崩溃或数据异常；
  (b) 游戏账号被限制、封禁，或游戏服务条款、最终用户许可协议被认定违反；
  (c) 与游戏开发商、发行商、平台运营方或任何第三方之间产生的争议、
      索赔、诉讼、禁令或任何形式的损失；
  (d) 设备损坏、系统故障、数据丢失或其他财产损失；
  (e) 第三方组件自身的许可瑕疵、权利主张或由此引发的任何责任。

是否使用本软件由你自行决定并自行承担全部风险。你应自行确认在当地法律及
相关服务条款下使用本软件是否合规。

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND. TO THE
MAXIMUM EXTENT PERMITTED BY APPLICABLE LAW, THE AUTHORS AND CONTRIBUTORS
SHALL NOT BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY,
OR CONSEQUENTIAL DAMAGES ARISING FROM THE USE OF OR INABILITY TO USE THE
SOFTWARE. THIS INCLUDES, WITHOUT LIMITATION: SAVE DATA LOSS OR CORRUPTION;
GAME OR SOFTWARE FAILURE; ACCOUNT RESTRICTION OR BAN; ANY DISPUTE, CLAIM, OR
ACTION BY A GAME DEVELOPER, PUBLISHER, PLATFORM, OR OTHER THIRD PARTY; AND ANY
DEFECT IN THIRD-PARTY COMPONENTS. YOU USE THIS SOFTWARE AT YOUR OWN RISK.

4. 第三方组件 / Third-Party Components
--------------------------------------

本软件可能包含或依赖第三方代码。该部分不受本许可授权，其版权与许可归
各自权利人所有，并适用其各自的许可条款。分发时须保留其原始版权声明与
许可文本。

This software may include or depend on third-party code, which is licensed
under its own terms and is not covered by this license. Their copyright
notices and license texts must be preserved.

5. 本仓库第三方组件明细 / Third-Party Components in This Repository
-------------------------------------------------------------------

下表为本仓库实际涉及或依赖的第三方组件，**不受本 MIT 许可授权**，适用其各自许可：

| 组件 | 许可 | 权利人 | 说明 |
|---|---|---|---|
| NVDA Controller Client（NVDA 2026.2，x64） | LGPL-2.1-or-later | NV Access | **不在 git 仓库里**；随 Release zip 分发 `nvdaControllerClient64.dll` 原样（263,832 字节，SHA-256 `598B7EC3DC469814F571275929F676CE73834C469FBDB359A06FD4DB4E0FC866`）。也可从 NV Access 官方 `nvda_<版本>_controllerClient.zip` 的 x64 目录自取。许可原文见 `licenses/`。 |
| Windows SAPI（`SAPI.SpVoice` / `wscript.exe`） | Windows 系统组件 | Microsoft | **不随包分发**；`a11y_say.vbs` 调用玩家系统自带的 SAPI 语音。 |
| Ren'Py 引擎（8.5.3） | MIT | Ren'Py 项目 / Tom Rothamel | **不随本仓库或发布包分发**；游戏自带。本补丁只放松散 `.rpy` 覆盖层。 |
| GalA11yForge / GalA11y Demo（生成器） | MIT | © 2026 Nornageste-mh（同一作者） | 初始覆盖层由该自动 Demo 输出程序生成；**不随本仓库或发布包分发**。 |

分发本软件时，须保留上述组件的原始版权声明与许可文本。若你重新分发本项目的
构建产物，请自行确认已满足全部第三方许可的署名、附随与源码提供要求。

The components above are licensed under their own terms and are **not** covered
by this MIT license. Preserve their copyright notices and license texts when
redistributing.

6. 无游戏资源 / No Game Assets
------------------------------

本仓库与 Release 发布包**不包含任何游戏本体、游戏脚本、剧情文本、图像、音频、
存档或反编译产物**。本软件只读写玩家自己合法拥有的游戏目录中的运行时状态，
并以松散覆盖层的方式扩展读屏/键盘操作。

This repository and its release packages contain **no game assets**: no game
executables, scripts, dialogue text, images, audio, saves, or decompiled
artifacts.

7. 联系与移除 / Contact and Takedown
------------------------------------

**如您是 NANACAN、TamaMako Gaming 的成员，或本作的版权方**，认为本仓库有任何不妥，
请通过 GitHub Issues 联系我们，我们会立即配合调整或移除。

If you are a member of NANACAN or TamaMako Gaming, or a rights holder for this
game, and you object to this repository for any reason, please contact us via
GitHub Issues and we will adjust or remove it promptly.
