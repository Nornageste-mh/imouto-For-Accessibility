妹调教日记 无障碍覆盖层（imouto-a11y） 0.1.0.0-EXP-2
====================================================================

补丁版本 : 0.1.0.0-EXP-2
覆盖层   : Ren'Py 8.5.3 松散 .rpy 覆盖层（由自动 Demo 输出程序与 AI 共同迭代完成）
目标游戏 : 妹调教日记（imouto，Steam AppID 4286110）
语音后端 : NVDA（随包 x64 nvdaControllerClient64.dll）→ SAPI（wscript a11y_say.vbs）→ 日志

这是什么
--------
一组放在 game/ 下的松散 .rpy 文件，启动时被 Ren'Py 自动加载（磁盘优先于 .rpa），
把对话、旁白、选项菜单、界面按钮用读屏/语音念出来。**不改游戏任何原文件**，
不包含任何游戏文本或素材。

功能
----
1) 对话/旁白朗读与重读缓冲区（F5）
   - 无配音的台词与旁白自动朗读；**有配音的剧情行默认不自动朗读**，只把整句记入
     重读缓冲区（只记不念）。按 F5 重听缓冲区最近一项；F5 是补丁保留功能键
     （不与游戏原生按键重叠；若游戏 keymap 已占用 F5，登记时自动跳过并记日志）。
   - 重读键只朗读「重读缓冲区」里的内容（对话/旁白、当前选项组），不朗读界面焦点、
     菜单提示或系统提示。缓冲区为空时播报“还没有可以重读的内容”。
   - 停在选项上按 F5 重听整组选项（题目+编号选项）；选项消失后自动撤销、回到台词。
   - 退格（Backspace）不绑定、不拦截，完全归游戏原生功能。
   - 想改成“有配音也自动朗读”：把 game/a11y_platform/02_dialogue.rpy 的
     _A11Y_SPEAK_WHEN_VOICED 改为 True（重启生效；仍进缓冲区）。
   - “有配音”按当前句的逐句语音绑定判断（cs2_voice_bindings / cs2_last_voice；无配音台词为 None）；
     不看 cs2_pcm_0 是否还在播上一句——上一句语音未播完时切到无配音台词（主角/旁白）也不会漏读。
     主角与旁白没有配音，照常朗读；不按“是不是旁白”或有没有说话人区分。
     绑定指向 assets/full/audio/missing/ 下的静音占位 WAV（游戏顶替缺失语音；如大婶/俊成/同学等）
     也视为无配音、照常朗读；只有真实 OGG 绑定才按有配音跳过自动朗读。

2) 方向键、焦点与滑杆
   - 方向键交给 Ren'Py 原生焦点系统（focus.key_handler → focus_nearest）：同列/同排
     按钮、带变换的标题菜单、视口内控件按引擎规则移动；没有合适目标时不吞键。
   - 焦点在滑杆上时：横向滑杆 ←/→、纵向滑杆/滚动条 ↑/↓ 直接调值并朗读新值
     （如“音乐音量 70%”）；100 档滑杆一次 5 档、10 档一次 1 档。滑杆调节不依赖
     先按回车抓取，也不需要鼠标；另一轴仍交给原生导航。输入框内方向键透传。
   - Tab / Shift+Tab 按控件顺序循环焦点。启动时检查 config.keymap 的 focus_*/bar_*，
     若被游戏删除则按引擎默认补回（只补缺失项），并把实际绑定写进日志。

3) 控件标签跟随游戏语言
   - 游戏支持 ja / zh_cn（当前语言取 cs2_language()），切换后控件标签即时跟随，
     无需重启；剧情文本由游戏自己本地化，本补丁不改写。
   - 写死的日文 alt（主菜单等）、内部键 alt（effect_speed / return / restore_defaults …）、
     引擎英文（Save/Load slot、File page、selected）与无 alt 控件（存档位/读档位/第 N 页、
     历史页按钮、设置选项/滑杆、MFD 话数、鉴赏槽位、启动屏“继续”等）均按当前语言
     给出可读标签；覆盖层自身提示词（按钮/滑杆/选项/重读/隐私/后端等）也随语言。
   - 标签表在 game/a11y_platform/08_ui_localization.rpy（_A11Y_L10N / _A11Y_ALT_ALIASES）。

4) 隐私保护（组合键 Alt+Shift+P）
   - 按一次开启、再按一次关闭，即时生效，不写存档/不持久化（每次启动默认关闭）。遮罩是只在运行期
     按状态渲染的叠层屏幕，不写入存档/回滚记录；重启或读档后默认关闭即恢复原画面，旧版存档里
     遗留的遮罩图片会被自动清理。
   - 开启后在 master 与 transient 之间插入 a11y_privacy 层，显示矢量图片
     game/a11y_assets/privacy_cover.svg（2048×1536，Ren'Py 8.5 原生 SVG 渲染），盖住
     CG、立绘、场景画面（含额外内容补丁内的图像）；对话文本、选项、菜单在 screens 层，
     仍可见可用。
   - 鉴赏屏 cs2_picture / cs2_gallery / cs2_debug_gallery 另用 overlay 守卫屏以同一张
     矢量图整屏遮住，并显示“隐私保护已开启 / 按 Alt+Shift+P 可关闭”。
   - 边界：开启期间画面展示层整体被遮住（不只是个别图像），主菜单背景若在 master
     层也会被帘幕盖住；菜单/对话/控件 UI 不受影响；周期回调每 0.5s 兜底补回遮罩。

5) 启动前检查与隐私（“本地化条款”）
   - 补丁在启动时会检查当前环境，不修改任何游戏文件，也不会自动删除任何文件。
     当游戏目录中存在从外部下载的额外内容补丁（game/patch1.rpa 或 patch2.rpa；
     Steam 自带热修 patch3/4 不算），且当前环境属于禁止 R18 内容所属地区或无法确认时，
     游戏将无法启动并弹出提示：此时请删除该外部补丁后重试。
   - 隐私：需要查询出口 IP 时，先弹出 Windows 原生询问框「隐私条款」（默认按钮“否”：
     是=允许本次联网查询出口 IP；否=不发送任何 IP 请求，仅用本机时区判断；询问框异常按“否”）。
     询问框说明：查询会向第三方公开地理接口发送当前出口 IP（IP 由网络请求自然携带），
     不附带账号/设备/其它个人信息；结果只写入本机日志 a11y_speech.log 的 [A11y启动前] 行
     用于排查，不上传、不保存到其它位置。
   - 联网查询依次尝试 api.country.is / ipinfo.io / ipwho.is / ifconfig.co / api.ip.sb /
     ipapi.co / ip-api.com（各 2 秒超时、总预算 8 秒，取第一个有效的两位地区码）。
     本机时区判断不联网（Windows 注册表 TimeZoneKeyName → TZ → astimezone → time.tzname）。
   - 判定（fail-closed）：出口 IP 命中受限地区（中国大陆、德国、韩国、沙特阿拉伯、阿联酋、
     土耳其）、系统时区命中受限区域、同意联网但出口 IP 无法确认、系统时区无法确认——
     任一成立即拦截；未同意联网时不查 IP，仅按时区判定（受限或无法确认仍拦截）。
   - 拦截时弹出 Windows 原生对话框：“当前环境存在问题，游戏启动失败。可尝试卸载部分外部
     组件后重试。”（不出现任何国家/地区字样），点确定后进程以失败码退出，不进入任何界面。
   - 出现提示时：请删除从外部下载的补丁（game/patch1.rpa、game/patch2.rpa，或按该补丁自己的
     卸载说明卸载）后重新启动。本补丁不会修改或删除任何游戏文件。
   - imouto.py compile / lint 等维护命令会执行 init 代码但不是游戏启动：自动跳过本检查。

6) 语音后端
   - 后端链 NVDA → SAPI → 日志。随包 x64 nvdaControllerClient64.dll（NVDA 2026.2
     官方 controllerClient，LGPL-2.1，见 LICENSE-NVDA-ControllerClient.txt）。
   - 探活：testIfRunning()==0 为在跑；非 0 时用 cancelSpeech() 做无副作用探活，
     返回 0 即视为已连接；启动日志的 [A11y后端] 行带探测详情（DLL 路径、返回码）。
   - 先开游戏后开 NVDA：未连接时每 2 秒重探，自动模式下周期维护自动升级到 NVDA
     （手动按过 F10 后本会话不自动升级）。
   - NVDA 中途退出或 speakText 返回非 0：自动降级到 SAPI（再不行到日志）并记原因。
   - F10 在可用后端之间循环：NVDA → SAPI → 日志 → NVDA。

按键
----
F5         重读重读缓冲区最近一项
F8         朗读开/关（不影响游戏本身）
F9         整屏朗读
F10        切换朗读后端（NVDA / SAPI / 日志）
F11        写诊断快照到日志（含隐私开关、重读缓冲区当前内容、焦点）
Tab / Shift+Tab  焦点下一个 / 上一个
方向键     原生焦点导航；在滑杆上时调滑杆并播报新值
Alt+M / F6 打开游戏菜单
Alt+Q / F7 退出游戏
Alt+Shift+P 隐私保护开关
（退格不绑定，归游戏原生功能）

日志与开关
----------
<游戏根>/a11y_speech.log   运行日志：启动、后端链与探测详情、每一句、重读缓冲区、
                           滑杆、隐私开关、启动前检查（[A11y启动前]）、每次失败原因
<游戏根>/a11y_off.flag     手动放一个同名空文件即可静音（删掉恢复）
<游戏根>/a11y_config.json  运行配置文件（随包提供，一般无需修改）

安装
----
把发布包内容按相同相对路径复制到游戏根目录（与 imouto.exe 同一层）：
    a11y_say.vbs                -> <游戏根>/
    nvdaControllerClient64.dll  -> <游戏根>/
    LICENSE-NVDA-ControllerClient.txt -> <游戏根>/
    a11y_config.json            -> <游戏根>/
    README-A11Y.txt             -> <游戏根>/
    uninstall.ps1               -> <游戏根>/
    a11y_manifest.json          -> <游戏根>/
    game/a11y_platform/*.rpy    -> <游戏根>/game/a11y_platform/
    game/a11y_assets/privacy_cover.svg -> <游戏根>/game/a11y_assets/
若启动时弹出“当前环境存在问题，游戏启动失败”提示：请删除游戏目录中从外部下载的额外内容
补丁（game/patch1.rpa、game/patch2.rpa，或按该补丁自己的卸载说明卸载）后重试；本补丁不会
修改或删除任何游戏文件。更新/重装会覆盖 a11y_config.json 为随包默认值。

卸载
----
在游戏根目录运行：powershell -ExecutionPolicy Bypass -File .\uninstall.ps1
先按 a11y_manifest.json 逐个核对 SHA256，只删登记且未被改动的文件；再清理
game/a11y_platform 与 game/a11y_assets 下 Ren'Py 生成的 *.rpyc 与空目录；
全部清干净时一并删除 a11y_speech.log、deploy_plan.json 与脚本自身。
被改动过的文件会保留并提示；确认不再需要可加 -Force。重复运行安全。
游戏根目录的 a11y_config.json 若被改过，卸载时会保留（属用户配置）。
也可以手动删除 game/a11y_platform 整个目录、game/a11y_assets/privacy_cover.svg，
以及根目录的 a11y_say.vbs、nvdaControllerClient64.dll、LICENSE-NVDA-ControllerClient.txt、
a11y_config.json、README-A11Y.txt、uninstall.ps1、a11y_manifest.json、a11y_speech.log。

可调项（改 game/a11y_platform/*.rpy 后重启生效）
-----------------------------------------------
00_contract.rpy   A11Y_T 文案、版本号
01_speech.rpy     _A11Y_TTS_PREF（auto/nvda/sapi/log）、_A11Y_SAPI_RATE（-10..10）
                  NVDA DLL 探测目录、探活/重试间隔（RETRY_INTERVAL）
                  A11yRepeat：重读缓冲区（history 保留最近 4 条）
02_dialogue.rpy   _A11Y_SPEAK_WHEN_VOICED（默认 False：有配音只记不念）
05_keys.rpy       键位表 _A11Y_KEY_SPECS（F5/方向键/Alt+Shift+P 等）
06_privacy.rpy    遮罩层、遮罩图片名、需守卫的鉴赏屏名单
07_compliance.rpy 启动前检查（IP/时区判定、隐私询问、原生对话框文案）
08_ui_localization.rpy  控件标签表 _A11Y_L10N（zh_cn/ja）、alt 别名、界面名映射

已知限制 / 待验证边界
---------------------
- 启动前检查默认开启且 fail-closed：当游戏目录存在外部额外内容补丁且出口 IP/系统时区命中
  受限地区（或无法确认）时，启动会被拦截并退出；请按提示删除外部补丁后重试。本补丁不会
  修改或删除你的任何游戏文件。桌面原生询问框/提示框的点击观感未逐项验证。
- 控件标签覆盖主菜单/设置/语音页/存档读档/历史/鉴赏/MFD/启动屏/快捷栏；调试菜单
  （仅 --cs2-debug）与后续版本新增控件若仍出现日文或内部键，可在 08_ui_localization.rpy
  的 _A11Y_L10N/_A11Y_ALT_ALIASES 补条目或反馈界面名与原文。
- 切换语言后，正在聚焦的控件若文本未变不会自动重报；移动一次焦点即可。
- 滑杆调节、存档/读档/历史/鉴赏页与日文切换的完整体验未逐项逐界面走查；隐私遮罩
  只覆盖 master 层与已列出的鉴赏屏，若后续新增把图片画在 screens 层的界面需加守卫屏名。
- 只在 Windows、Steam 版《妹调教日记》上验证；其它版本、其它分辨率/缩放、手柄、
  Linux/Steam Deck 未测。
- 未做系统环回录音：朗读听感需以扬声器实听为准。
- 游戏若自己改写 config.say_menu_text_filter，本补丁会链式保留其返回值。

第三方
------
nvdaControllerClient64.dll 为 NV Access 出品（NVDA 2026.2 官方 controllerClient x64，
LGPL-2.1-or-later，263,832 字节，SHA-256
598B7EC3DC469814F571275929F676CE73834C469FBDB359A06FD4DB4E0FC866，未修改）；
许可原文随包（LICENSE-NVDA-ControllerClient.txt）；也可从 NV Access 官方发行包自取。
SAPI 路径使用 Windows 自带的 wscript.exe / SAPI.SpVoice，不随包分发语音引擎。
本补丁不包含任何游戏资源、剧情文本、图片、音频或解包产物。
