# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════
# imouto-a11y 0.1.0.0 · 08_ui_localization —— 控件无障碍标签本地化（跟随游戏语言）
#
# 背景（真机日志）：
#   · 游戏本体支持两种语言：ja / zh_cn（localization.rpy: CS2_LANGUAGE_CODES）。
#     当前语言取 cs2_language()（persistent.cs2_language），在设置里切换后即时生效。
#   · 游戏给 Ren'Py 的 alt/tooltip 只有一部分走 cs2_ui_text()/cs2_extra_text()；
#     主菜单 5 个按钮的 alt 是写死的日文（はじめから/ロード/コンフィグ/おまけ/終了），
#     设置页选项/页脚按钮的 alt 是内部键（effect_speed / return / restore_defaults …），
#     存档页的 FileSave/FileLoad 是引擎英文（Save slot N: …），还有大量按钮没有 alt。
#     → 切到中文后，读屏念出来的控件仍是日文/内部键/英文，或“没有可读文字”。
#
# 做法：只修正“控件标签”，不动剧情文本（剧情由游戏自己本地化，日志已确认正常）：
#   1) 建立 zh_cn / ja 两份控件标签表（文案对齐游戏 ui 表与 extras_ui 表的用词）。
#   2) alt/文本别名：写死的日文、内部键、English alt（FAVORITE/PREV/NEXT、Save slot…）
#      → 当前语言标签；引擎状态后缀 “ selected” → “已选中/選択中”。
#   3) 没有 alt 的控件按 action 语义给标签（FileSave/FileLoad/FilePage、历史页按钮、
#      设置选项/滑杆、MFD 话数、鉴赏屏槽位、启动屏继续、存档模式切换等）。
#   4) 覆盖层自己的提示词（按钮/滑杆/选项/重读为空/隐私开关等）也随游戏语言。
#   5) 语言每次朗读时现取，设置里切语言后不需要重启。
# ═══════════════════════════════════════════════════════════════════════════

init -1350 python:
    import re as _a11y_re

    _A11Y_UI_LANG_CODES = ("zh_cn", "ja")

    def _a11y_ui_language():
        """当前游戏语言；只认游戏支持的语言（ja / zh_cn），其它一律回落 zh_cn。"""
        try:
            fn = getattr(renpy.store, "cs2_language", None)
            if callable(fn):
                lang = fn()
                if lang in _A11Y_UI_LANG_CODES:
                    return lang
        except Exception:
            pass
        try:
            lang = getattr(persistent, "cs2_language", None)
            if lang in _A11Y_UI_LANG_CODES:
                return lang
        except Exception:
            pass
        return "zh_cn"

    # 值：(简体中文, 日本語)
    _A11Y_L10N = {
        # ── 通用 / 菜单 ────────────────────────────────────────────────
        "start": (u"开始游戏", u"はじめから"),
        "load": (u"读取存档", u"ロード"),
        "save": (u"保存存档", u"セーブ"),
        "settings": (u"设置", u"設定"),
        "extras": (u"鉴赏模式", u"おまけ"),
        "quit": (u"退出游戏", u"終了"),
        "return": (u"返回", u"戻る"),
        "gallery": (u"CG鉴赏", u"CG鑑賞"),
        "replay": (u"场景回想", u"シーン回想"),
        "music": (u"音乐鉴赏", u"音楽鑑賞"),
        "history": (u"历史", u"履歴"),
        "voice_prefs": (u"语音音量", u"音声音量"),
        "voice_settings": (u"语音设置", u"音声設定"),
        "display_prefs": (u"显示与操作", u"表示と操作"),
        "voice_favorites": (u"语音收藏", u"音声お気に入り"),
        "save_screen": (u"保存存档", u"セーブ"),
        "load_screen": (u"读取存档", u"ロード"),
        "mfd": (u"迷你粉丝碟", u"みにふぁんでぃすく。"),
        "mfd_episode": (u"迷你粉丝碟 第%d话", u"みにふぁんでぃすく。第%d話"),
        "debug_gallery": (u"调试鉴赏", u"デバッグ鑑賞"),
        "lang.ja": (u"日语", u"日本語"),
        "lang.zh_cn": (u"简体中文", u"簡体字中国語"),
        "lang.auto": (u"自动存档页", u"オートセーブページ"),
        "no": (u"取消", u"いいえ"),
        "scroll_left": (u"向左滚动", u"左へスクロール"),
        "scroll_right": (u"向右滚动", u"右へスクロール"),
        "window_mode": (u"窗口模式", u"ウィンドウ"),
        "fullscreen_mode": (u"全屏模式", u"フルスクリーン"),
        "transition_on": (u"转场效果：开启", u"画面効果：オン"),
        "transition_off": (u"转场效果：关闭", u"画面効果：オフ"),
        # ── 快捷栏 ────────────────────────────────────────────────────
        "favorite_current": (u"收藏当前角色语音", u"現在のキャラクター音声を登録"),
        "prev_choice": (u"返回上一个选项", u"前の選択肢に戻る"),
        "next_choice": (u"快进至下一个选项", u"次の選択肢まで進む"),
        "favorite_add": (u"收藏语音", u"音声をお気に入りに登録"),
        "favorite_remove": (u"取消语音收藏", u"音声のお気に入りを解除"),
        "voice_play": (u"播放语音", u"音声を再生"),
        # ── 设置：选项名 ──────────────────────────────────────────────
        "opt.wait_voice": (u"等待语音播放结束", u"音声の再生完了を待つ"),
        "opt.instant_read": (u"已读文本立即显示", u"既読テキストを即時表示"),
        "opt.continue_auto": (u"选项后继续自动播放", u"選択後もオートを継続"),
        "opt.shadow": (u"文字阴影", u"テキストの影"),
        "opt.outline": (u"文字描边", u"テキストの縁取り"),
        "opt.effect_speed": (u"演出速度", u"演出速度"),
        "opt.effect_cut": (u"跳过演出效果", u"演出効果をカット"),
        "opt.drama": (u"语音自动播放时隐藏对话框", u"音声オート時にメッセージを隠す"),
        "opt.voice_on": (u"%s语音", u"%sの音声"),
        # ── 设置：滑杆名 ──────────────────────────────────────────────
        "set.text_speed": (u"文字速度", u"文字速度"),
        "set.auto_speed": (u"自动播放速度", u"オート再生速度"),
        "set.opacity": (u"对话框透明度", u"メッセージウィンドウの透明度"),
        "set.master": (u"主音量", u"マスター音量"),
        "set.music": (u"音乐音量", u"音楽音量"),
        "set.sound": (u"音效音量", u"効果音音量"),
        "set.duck_music": (u"语音播放时音乐音量", u"音声再生時の音楽音量"),
        "set.voice": (u"%s语音音量", u"%sの音声音量"),
        "on": (u"开启", u"オン"),
        "off": (u"关闭", u"オフ"),
        "current": (u"（当前）", u"（現在）"),
        "voice_name.0": (u"姬月", u"姫月"),
        "voice_name.1": (u"穗乃香", u"ほのか"),
        "voice_name.2": (u"雪名", u"雪名"),
        "voice_name.3": (u"猫屋敷", u"猫屋敷"),
        "voice_name.4": (u"其他", u"その他"),
        # ── 设置 / 存档 / 历史 按钮 ───────────────────────────────────
        "restore_defaults": (u"恢复默认设置", u"初期設定に戻す"),
        "display_defaults": (u"恢复显示与操作默认设置", u"表示と操作を初期設定に戻す"),
        "all_voices_on": (u"全部角色语音：开启", u"全キャラクターの音声：オン"),
        "all_voices_off": (u"全部角色语音：关闭", u"全キャラクターの音声：オフ"),
        "save_slot": (u"存档位 %d", u"セーブスロット %d"),
        "load_slot": (u"读档位 %d", u"ロードスロット %d"),
        "delete_slot": (u"删除存档位 %s", u"セーブスロット %sを削除"),
        "file_page": (u"第 %s 页", u"ページ %s"),
        "file_page_generic": (u"存档页", u"セーブページ"),
        "next_page": (u"下一页", u"次のページ"),
        "prev_page": (u"上一页", u"前のページ"),
        "save_mode": (u"存档", u"セーブ"),
        "load_mode": (u"读档", u"ロード"),
        "quickload_mode": (u"快速读档", u"クイックロード"),
        "empty": (u"空", u"空き"),
        "history_jump": (u"跳转到这句的场景", u"この台詞のシーンへ戻る"),
        "scroll_up_page": (u"向上翻页", u"上へページ送り"),
        "scroll_up": (u"向上滚动", u"上へスクロール"),
        "scroll_down": (u"向下滚动", u"下へスクロール"),
        "scroll_down_page": (u"向下翻页", u"下へページ送り"),
        "view_cg": (u"查看CG", u"CGを表示"),
        "continue": (u"继续", u"つづける"),
        "page_n": (u"第 %s 页", u"ページ %s"),
        "selected": (u"已选中", u"選択中"),
        # ── 覆盖层自己的提示词 ────────────────────────────────────────
        "role.button": (u"按钮", u"ボタン"),
        "role.slider": (u"滑杆", u"スライダー"),
        "role.scrollbar": (u"滚动条", u"スクロールバー"),
        "slider": (u"滑杆", u"スライダー"),
        "scrollbar": (u"滚动条", u"スクロールバー"),
        "no_text_button": (u"（没有可读文字，按 Tab 换一个，回车执行）",
                           u"（読み上げテキストがありません。Tab で移動、Enter で実行）"),
        "nothing_focusable": (u"当前界面没有可操作的控件", u"この画面には操作できるコントロールがありません"),
        "tooltip_prefix": (u"悬停提示：", u"ヒント："),
        "tooltip_inline": (u"，提示：", u"、ヒント："),
        "main_menu": (u"主菜单", u"タイトルメニュー"),
        "choice_hint": (u"提示：%s。选项 %d 个：%s", u"ヒント：%s。選択肢 %d 個：%s"),
        "choice_plain": (u"选项 %d 个：%s", u"選択肢 %d 個：%s"),
        "read_screen_prefix": (u"屏幕", u"画面"),
        "read_screen_nothing": (u"没有可朗读的内容", u"読み上げられる内容がありません"),
        "tts_on": (u"朗读已开启", u"読み上げをオンにしました"),
        "tts_off": (u"朗读已关闭", u"読み上げをオフにしました"),
        "backend": (u"朗读后端", u"読み上げバックエンド"),
        "backend_prefix": (u"朗读后端：%s", u"読み上げバックエンド：%s"),
        "snapshot_done": (u"已写入诊断快照", u"診断スナップショットを書き込みました"),
        "reread_empty": (u"还没有可以重读的内容", u"まだ読み返せる内容がありません"),
        "privacy_on": (u"隐私保护已开启", u"プライバシー保護をオンにしました"),
        "privacy_off": (u"隐私保护已关闭", u"プライバシー保護をオフにしました"),
        "privacy_guard_hint": (u"按 Alt+Shift+P 可关闭", u"Alt+Shift+P で閉じられます"),
        "special.input": (u"输入框", u"テキスト入力"),
        "special.confirm": (u"确认", u"確認"),
        "special.quit": (u"退出确认", u"終了確認"),
        "input_hint": (u"输入后按回车确认", u"入力後、Enter で確定"),
        "buttons_prefix": (u"按钮：", u"ボタン："),
        "buttons_hint": (u"有 %d 个按钮。按 Tab 切换，回车确认",
                         u"%d 個のボタンがあります。Tab で移動、Enter で実行"),
        "input_deleted": (u"已删除", u"削除しました"),
        "title.save": (u"保存存档", u"セーブ"),
        "title.load": (u"读取存档", u"ロード"),
        "title.preferences": (u"设置", u"設定"),
        "title.history": (u"对话回顾", u"履歴"),
        "title.about": (u"关于", u"このゲームについて"),
        "title.help": (u"帮助", u"ヘルプ"),
    }

    def _a11y_l(key):
        """取当前游戏语言下的覆盖层/控件标签；未登记的 key 返回空串。"""
        val = _A11Y_L10N.get(key)
        if not val:
            return u""
        try:
            return val[0] if _a11y_ui_language() == "zh_cn" else val[1]
        except Exception:
            return val[0]

    # 原始 alt / 内部键 / 写死日文 / 英文 alt → 标签 key
    _A11Y_ALT_ALIASES = {
        u"はじめから": "start", u"ロード": "load", u"コンフィグ": "settings",
        u"おまけ": "extras", u"終了": "quit",
        u"FAVORITE": "favorite_current", u"PREV": "prev_choice", u"NEXT": "next_choice",
        u"restore_defaults": "restore_defaults", u"return": "return",
        u"voice_settings": "voice_settings", u"display_defaults": "display_defaults",
        u"wait_voice": "opt.wait_voice", u"instant_read": "opt.instant_read",
        u"continue_auto": "opt.continue_auto", u"shadow": "opt.shadow",
        u"outline": "opt.outline", u"effect_speed": "opt.effect_speed",
        u"effect_cut": "opt.effect_cut", u"drama": "opt.drama",
        u"日本語": "lang.ja", u"简体中文": "lang.zh_cn", u"日语": "lang.ja",
        u"簡体字中国語": "lang.zh_cn",
    }

    _A11Y_SCREEN_KEYS = {
        "save": "save_screen", "load": "load_screen", "preferences": "settings",
        "cs2_display_preferences": "display_prefs", "cs2_voice_preferences": "voice_prefs",
        "cs2_voice_favorites": "voice_favorites", "cs2_extras": "extras",
        "cs2_gallery": "gallery", "cs2_replays": "replay", "cs2_music": "music",
        "cs2_mfd_menu": "mfd", "cs2_debug_gallery": "debug_gallery", "history": "history",
    }

    _A11Y_SLOT_RE = _a11y_re.compile(r"^(Save|Load|Delete) slot (\d+):\s*(.*)$")
    _A11Y_FILEPAGE_RE = _a11y_re.compile(r"^File page\s*(.*)$")
    _A11Y_MFD_LABEL_RE = _a11y_re.compile(r"^cs2_mfd_episode_(\d+)$")

    def _a11y_voice_name(idx):
        try:
            idx = int(idx)
        except Exception:
            idx = 4
        if idx < 0 or idx > 4:
            idx = 4
        return _a11y_l("voice_name.%d" % idx)

    def _a11y_setting_label(key):
        """设置项 key → 当前语言名称（滑杆/选项共用）。"""
        key = str(key or u"")
        if key.startswith("voice_on_"):
            try:
                idx = int(key.rsplit("_", 1)[1])
            except Exception:
                idx = 4
            return _a11y_l("opt.voice_on") % _a11y_voice_name(idx)
        if key.startswith("voice_"):
            try:
                idx = int(key.rsplit("_", 1)[1])
            except Exception:
                idx = 4
            return _a11y_l("set.voice") % _a11y_voice_name(idx)
        val = _a11y_l("set." + key)
        if val:
            return val
        return _a11y_l("opt." + key)

    def _a11y_localize_text(raw):
        """把游戏给出的 alt/文本翻成当前语言：状态词、别名、引擎英文槽位、游戏 ui 表。"""
        try:
            text = _a11y_clean_text(raw)
        except Exception:
            text = raw
        if not text:
            return u""
        state = u""
        # Button._tts_all 追加的引擎状态词（未翻译的英文 “selected”）
        if text.endswith(u" selected"):
            text = text[:-9].strip()
            state = _a11y_l("selected")
        out = u""
        key = _A11Y_ALT_ALIASES.get(text)
        if key:
            out = _a11y_l(key)
        if not out:
            m = _A11Y_SLOT_RE.match(text)
            if m:
                kind, num, title = m.group(1), m.group(2), _a11y_clean_text(m.group(3))
                if kind == "Save":
                    base = _a11y_l("save_slot") % int(num)
                elif kind == "Load":
                    base = _a11y_l("load_slot") % int(num)
                else:
                    base = _a11y_l("delete_slot") % num
                out = base + u"：" + (title if title else _a11y_l("empty"))
        if not out:
            m = _A11Y_FILEPAGE_RE.match(text)
            if m:
                rest = _a11y_clean_text(m.group(1))
                if rest:
                    if rest == u"auto":
                        rest = _a11y_l("file_page_generic")
                    out = _a11y_l("file_page") % rest
                else:
                    out = _a11y_l("file_page_generic")
        if not out and text in (u"Next file page.", u"Previous file page."):
            out = _a11y_l("next_page" if text.startswith(u"Next") else "prev_page")
        if not out:
            try:
                ui = cs2_language_data().get("ui", {})
                if text in ui:
                    out = cs2_ui_text(text)
            except Exception:
                pass
        if not out:
            out = text
        if state:
            out = out + u" " + state
        return out

    def _a11y_role_word(role):
        if role == u"按钮":
            return _a11y_l("role.button")
        if role == u"滑杆":
            return _a11y_l("role.slider")
        if role == u"滚动条":
            return _a11y_l("role.scrollbar")
        return role

    def _a11y_action_items(w):
        out = []
        for attr in (u"clicked", u"action", u"alternate"):
            try:
                val = getattr(w, attr, None)
            except Exception:
                val = None
            if val is None:
                continue
            if isinstance(val, (list, tuple)):
                for it in val:
                    if it is not None:
                        out.append(it)
            else:
                out.append(val)
            if out:
                break
        return out

    def _a11y_unwrap_action(act, depth=0):
        """拆开 CS2Confirm / Confirm / If 等包装，取真正执行的动作。"""
        if act is None or depth > 5:
            return None
        if isinstance(act, (list, tuple)):
            for it in act:
                r = _a11y_unwrap_action(it, depth + 1)
                if r is not None and type(r).__name__ not in (
                        "Hide", "ShowScreen", "HideScreen", "ToggleScreen", "NullAction"):
                    return r
            return None
        cls = type(act).__name__
        if cls in ("CS2Confirm", "Confirm"):
            inner = getattr(act, "yes", None)
            if inner is not None:
                return _a11y_unwrap_action(inner, depth + 1)
            return None
        if cls in ("If", "SelectedIf", "InvertSelected"):
            for attr in ("true", "child", "action", "yes"):
                inner = getattr(act, attr, None)
                if inner is not None and type(inner).__name__ not in ("NullAction", "NoneType"):
                    return _a11y_unwrap_action(inner, depth + 1)
        return act

    def _a11y_setting_option_label(key, value, raw=u""):
        """设置选项按钮的标签：名称：值（当前）。"""
        key = str(key or u"")
        try:
            cur = cs2_settings().get(key)
        except Exception:
            cur = None
        if key in ("shadow", "outline"):
            # 单按钮切换：读当前状态（回车切换）
            cur_on = bool(cur) if cur is not None else bool(value)
            return _a11y_setting_label(key) + u"：" + (_a11y_l("on") if cur_on else _a11y_l("off"))
        try:
            onoff = _a11y_l("on") if bool(value) else _a11y_l("off")
        except Exception:
            onoff = u""
        if key == "effect_speed":
            try:
                vi = max(0, min(4, int(value)))
            except Exception:
                vi = 0
            mult = (u"1", u"1.5", u"2", u"3", u"4")[vi]
            unit = u" 倍" if _a11y_ui_language() == "zh_cn" else u"倍"
            base = _a11y_setting_label(key) + u"：" + mult + unit
        else:
            base = _a11y_setting_label(key) + u"：" + onoff
        if cur is not None:
            try:
                if isinstance(cur, bool) or isinstance(value, bool):
                    same = bool(cur) == bool(value)
                else:
                    same = (int(cur) == int(value))
            except Exception:
                same = (cur == value)
            if same:
                base = base + _a11y_l("current")
        return base

    def _a11y_semantic_action_label(act, raw=u""):
        """按 action 语义给出当前语言标签，返回 (label, override)。

        override=True 表示比原始 alt 更准确（原始 alt 是内部键/英文/为空），应覆盖。
        """
        top_cls = type(act).__name__
        act = _a11y_unwrap_action(act)
        if act is None:
            return u"", False
        if raw and top_cls in ("CS2Confirm", "Confirm"):
            # 确认框按钮的 alt 是本地化的 确定/取消：语义只做兜底，不覆盖
            _lbl, _ov = _a11y_semantic_action_label(act, raw)
            return _lbl, False
        cls = type(act).__name__
        try:
            if cls in ("FileSave", "FileLoad"):
                name = getattr(act, "name", None)
                num = None
                try:
                    num = int(str(name).split("-")[-1]) if name is not None else None
                except Exception:
                    num = None
                title = u""
                m = _A11Y_SLOT_RE.match(raw or u"")
                if m:
                    if m.group(2).isdigit():
                        num = int(m.group(2))
                    title = _a11y_clean_text(m.group(3))
                if num is None:
                    return u"", False
                base = _a11y_l("save_slot" if cls == "FileSave" else "load_slot") % num
                return base + u"：" + (title if title else _a11y_l("empty")), True
            if cls == "FileDelete":
                m = _A11Y_SLOT_RE.match(raw or u"")
                if m and m.group(2).isdigit():
                    return _a11y_l("delete_slot") % m.group(2), True
                return u"", False
            if cls == "FilePage":
                page = getattr(act, "page", None)
                if page is not None:
                    page = _a11y_u(page)
                    if page == u"auto":
                        page = _a11y_l("lang.auto")
                    return _a11y_l("file_page") % page, True
                return u"", False
            if cls == "Scroll":
                direction = _a11y_u(getattr(act, "direction", u"") or u"")
                amount = getattr(act, "amount", u"")
                up = ("decrease" in direction)
                if amount == "page":
                    key = "scroll_up_page" if up else "scroll_down_page"
                else:
                    key = "scroll_up" if up else "scroll_down"
                if "horizontal" in direction:
                    key = "scroll_left" if up else "scroll_right"
                return _a11y_l(key), True
            if cls == "CS2HistoryJump":
                return _a11y_l("history_jump"), True
            if cls == "CS2HistoryClose":
                return _a11y_l("return"), True
            if cls == "CS2HistoryWheel":
                up = (getattr(act, "direction", 0) or 0) < 0
                return _a11y_l("scroll_up" if up else "scroll_down"), True
            if cls == "Show":
                screen = _a11y_u(getattr(act, "screen", u"") or u"")
                if screen == "cs2_picture":
                    return _a11y_l("view_cg"), True
                return u"", False
            if cls in ("ShowMenu", "CS2ExtraMenu"):
                screen = _a11y_u(getattr(act, "screen", u"") or u"")
                key = _A11Y_SCREEN_KEYS.get(screen)
                if key:
                    return _a11y_l(key), (not raw)
                return u"", False
            if cls == "Start":
                label = _a11y_u(getattr(act, "label", u"") or u"start")
                m = _A11Y_MFD_LABEL_RE.match(label)
                if m:
                    return _a11y_l("mfd_episode") % int(m.group(1)), True
                if label == u"start":
                    return _a11y_l("start"), True
                return u"", False
            if cls == "Return":
                if raw:
                    return u"", False
                val = getattr(act, "value", None)
                if val is True or val in ("clicked", "timeout"):
                    return _a11y_l("continue"), True
                if val is False:
                    return _a11y_l("no"), True
                return _a11y_l("return"), True
            if cls == "Quit":
                return _a11y_l("quit"), True
            if cls == "SetScreenVariable":
                name = _a11y_u(getattr(act, "name", u"") or u"")
                if name == u"page":
                    try:
                        return _a11y_l("page_n") % _a11y_u(getattr(act, "value", u"")), True
                    except Exception:
                        return u"", False
                return u"", False
            if cls == "Function":
                fn = getattr(act, "callable", None)
                fname = _a11y_u(getattr(fn, "__name__", u"") or u"")
                args = tuple(getattr(act, "args", ()) or ())
                if fname == u"cs2_set_setting" and len(args) >= 2:
                    return _a11y_setting_option_label(args[0], args[1], raw), True
                if fname == u"cs2_file_mode" and args:
                    mode = _a11y_u(args[0])
                    key = {"save": "save_mode", "load": "load_mode", "quickload": "quickload_mode"}.get(mode)
                    if key:
                        return _a11y_l(key), True
                if fname == u"cs2_replay_voice":
                    return _a11y_l("voice_play"), (not raw)
                if fname == u"cs2_toggle_voice_favorite":
                    if raw:
                        return u"", False
                    voice = args[0] if args else None
                    isfav = False
                    try:
                        isfav = bool(cs2_voice_is_favorite(voice))
                    except Exception:
                        isfav = False
                    return _a11y_l("favorite_remove" if isfav else "favorite_add"), True
                if fname == u"cs2_reset_settings":
                    return _a11y_l("restore_defaults"), (not raw)
                if fname == u"cs2_reset_display_preferences":
                    return _a11y_l("display_defaults"), (not raw)
                return u"", False
            if cls == "Preference":
                name = _a11y_u(getattr(act, "name", u"") or u"").lower()
                val = _a11y_u(getattr(act, "value", u"") or u"").lower()
                if name == "display":
                    return _a11y_l("window_mode" if val == "window" else "fullscreen_mode"), (not raw)
                if name == "transitions":
                    return _a11y_l("transition_on" if val == "all" else "transition_off"), (not raw)
                return u"", False
        except Exception:
            pass
        return u"", False

    def _a11y_semantic_label(w, raw=u""):
        """控件语义标签：返回 (label, override)。"""
        try:
            actions = _a11y_action_items(w)
        except Exception:
            actions = []
        # 语音设置页：全部开启 / 全部关闭（5 个 cs2_set_setting("voice_on_i", True/False)）
        if len(actions) >= 5:
            vals = []
            ok = True
            for a in actions:
                if type(a).__name__ != "Function":
                    ok = False
                    break
                fn = getattr(a, "callable", None)
                if getattr(fn, "__name__", u"") != u"cs2_set_setting":
                    ok = False
                    break
                args = tuple(getattr(a, "args", ()) or ())
                if len(args) < 2 or not _a11y_u(args[0]).startswith(u"voice_on_"):
                    ok = False
                    break
                vals.append(bool(args[1]))
            if ok and vals and all(v == vals[0] for v in vals):
                return _a11y_l("all_voices_on" if vals[0] else "all_voices_off"), True
        best = (u"", False)
        for act in actions:
            label, override = _a11y_semantic_action_label(act, raw)
            if label:
                if override:
                    return label, True
                if not best[0]:
                    best = (label, False)
        return best

    def _a11y_semantic_use(raw, sem, sem_override):
        """语义标签是否应覆盖原始文本：空文本，或原文是内部键/英文槽位/写死日文。

        已经本地化的 alt（如确认框的“确定/はい”）不覆盖，避免把“确定”改读成“退出游戏”。
        """
        if not sem:
            return False
        if not raw:
            return True
        if not sem_override:
            return False
        try:
            if raw in _A11Y_ALT_ALIASES:
                return True
            if _a11y_localize_text(raw) != raw:
                return True
            if raw.isdigit():
                return True
            if raw[:1] == u"×" and raw[1:].isdigit():
                return True
        except Exception:
            pass
        return False

    def _a11y_special_label(key):
        return _a11y_l("special." + key)
