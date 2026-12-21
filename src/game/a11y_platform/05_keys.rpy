# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════
# Gal 无障碍辅助 Demo 快速生成工具（GalA11y Demo） · 05_keys —— 按键登记
#
# 两条硬事实（实测，踩过坑）：
#   1) `config.underlay` 在 renpy/common/00keymap.rpy 里被 **整体赋值**
#      `config.underlay = [ _default_keymap ]`（init -1100），早于它的登记会被冲掉
#      → 本文件必须用 **init 1200**，且 append 而不是替换。
#   2) `renpy.Keymap` 的值是**无参调用**（behavior.py Keymap.event → run(action)），
#      处理函数不能声明 (self, ev)，也不能读 ev。
#   3) 键名先过引擎 compile_event(spec, True) 试解析；解析不了的静默永不匹配，
#      必须记日志丢弃而不是假装登记成功。
#
# 键位（imouto-a11y 0.1.0.0）：
#   F5  重读重读缓冲区最近一项（0.1.0.0 由退格改回 F5：退格与游戏原生按键冲突）
#   F8  朗读开/关（不影响游戏本身）
#   F9  整屏朗读
#   F10 切换朗读后端
#   F11 诊断快照（写日志，不念长文本）
#   Tab / Shift+Tab 焦点下一个 / 上一个
#   方向键 原生焦点导航（透传给引擎 focus_nearest）；焦点在滑杆上时左右（横向）/
#          上下（纵向）直接调滑杆并播报新值
#   Alt+M / F6 打开游戏菜单；Alt+Q / F7 退出游戏
#   Alt+Shift+P 隐私保护开关（矢量遮罩）
#
# 重要：方向键放在一个 capture=False 的 Keymap 里，处理函数
#   “接管就返回 True，不接管就返回 None”，这样输入框里的方向键、退格
#   仍能透传给游戏（旧版 capture=True 会把所有键一律吞掉）。
#   F5 重读键不在此列：它是补丁保留功能键，不与游戏原生键重叠；登记在 capture
#   Keymap，若游戏 keymap 已占用 F5 则自动跳过并写日志（不抢游戏原生键）。
# ═══════════════════════════════════════════════════════════════════════════

init 1200 python:

    def _a11y_text_input_active():
        """当前焦点是否在文字输入框（输入框里 Backspace/方向键要留给打字）。"""
        try:
            cur = renpy.display.focus.get_focused()
        except Exception:
            cur = None
        if cur is None:
            return False
        for obj in (cur, getattr(cur, "widget", cur)):
            if obj is None:
                continue
            try:
                cls = _a11y_u(type(obj).__name__)
            except Exception:
                cls = u""
            if u"Input" in cls:
                return True
            try:
                import renpy.display.behavior as _a11y_beh
                if isinstance(obj, _a11y_beh.Input):
                    return True
            except Exception:
                pass
            try:
                if getattr(obj, "editable", False) is True and hasattr(obj, "content"):
                    return True
            except Exception:
                pass
        return False

    def _a11y_key_reread():
        """F5：重读重读缓冲区最近一项（只念缓冲区里的内容）。

        0.1.0.0：从退格（K_BACKSPACE）改回 F5。退格是游戏/引擎的输入与回退键，
        会与游戏原生按键冲突；F5 是本补丁保留功能键（主键位表里避开引擎 F1–F4/F7/F8
        与游戏常用键）。登记在 capture Keymap 且占用即跳过，不抢游戏原生键。
        """
        try:
            rb = getattr(A11yHost, "repeat_buf", None)
            if rb is not None:
                rb.again()
            elif A11yHost.speech is not None:
                A11yHost.speech.repeat()
        except Exception as exc:
            _a11y_error("key.reread", exc)
        # 不要 return True：Ren'Py 的 Keymap.event 会把非 None 返回值当作事件结果返回，
        # True 会结束当前 interaction —— 在剧情里等于“推进一句”。capture Keymap 在处理
        # 函数返回 None 后会自己抛 IgnoreEvent 吞掉按键，因此这里什么都不返回。
        return None

    def _a11y_key_toggle():
        st = A11yHost
        try:
            if st.enabled:
                st.speech.say(_a11y_l("tts_off"), kind=u"开关", dedupe=0)
                st.enabled = False
            else:
                st.enabled = True
                st.speech.say(_a11y_l("tts_on"), kind=u"开关", dedupe=0)
            _a11y_log("开关", u"朗读 enabled=%s" % st.enabled)
        except Exception as exc:
            _a11y_error("key.toggle", exc)

    def _a11y_key_read_screen():
        try:
            _a11y_read_screen()
        except Exception as exc:
            _a11y_error("key.read_screen", exc)

    def _a11y_key_cycle_backend():
        try:
            name = A11yHost.speech.cycle()
            A11yHost.speech.say(_a11y_l("backend_prefix") % name, kind=u"开关", dedupe=0)
        except Exception as exc:
            _a11y_error("key.backend", exc)

    def _a11y_key_snapshot():
        try:
            st = A11yHost
            msgs = [u"snapshot patch=%s build=%s game=%s" % (
                _a11y_u(_A11Y_PATCH_VERSION), _a11y_u(_A11Y_BUILD), _a11y_u(_A11Y_GAME_NAME)),
                u"enabled=%s backend=%s flag=%s errors=%s" % (
                    st.enabled, st.backend_name, st.disabled_by_flag, st.errors)]
            try:
                msgs.append(u"privacy_on=%s" % bool(getattr(st, "privacy_on", False)))
            except Exception:
                pass
            try:
                rb = getattr(st, "repeat_buf", None)
                msgs.append(u"repeat_buffer=%r" % (rb.current() if rb is not None else u""))
            except Exception:
                pass
            try:
                msgs.append(u"focus=" + repr(st.focus_text))
            except Exception:
                pass
            try:
                msgs.append(u"last=" + repr(st.last_text))
            except Exception:
                pass
            try:
                msgs.append(u"screen=%s choice=%s" % (
                    _a11y_get_screen("say") is not None,
                    _a11y_choice_screen() is not None))
            except Exception:
                pass
            _a11y_log("快照", u" | ".join(msgs))
            if st.speech is not None:
                st.speech.say(_a11y_l("snapshot_done"), kind=u"开关", dedupe=0)
        except Exception as exc:
            _a11y_error("key.snapshot", exc)

    # ─── 键盘焦点导航（0.2.45 P1 / 0.1.0.0 滑杆适配）─────────────────────
    # 有的作品（真机实测）主菜单没有默认焦点，
    # 且游戏的 config.keymap 里 direction/Tab 不生效；覆盖层用一个
    # 跨版本安全的自实现：直接在 focus_list 上按顺序/空间位置移动焦点，
    # 不依赖 focus_ordered / focus_nearest 的参数差异。
    def _a11y_focus_candidates():
        out = []
        try:
            fl = renpy.display.focus.focus_list
        except Exception:
            return out
        for f in list(fl):
            try:
                x = getattr(f, "x", None)
                if x is None or x is False:
                    continue
                if getattr(f, "arg", None) is not None:
                    continue
                w = getattr(f, "widget", None) or f
                try:
                    if not w.style.keyboard_focus:
                        continue
                except Exception:
                    pass
                out.append(f)
            except Exception:
                continue
        return out

    def _a11y_focus_target_set(f):
        try:
            renpy.display.focus.change_focus(f)
        except Exception as exc:
            _a11y_error("key.focus", exc)
            return False
        try:
            renpy.restart_interaction()
        except Exception:
            pass
        return True

    def _a11y_say_nothing_focusable():
        if not _a11y_speech_ok():
            return
        try:
            if A11yHost.speech is not None:
                A11yHost.speech.say(_a11y_l("nothing_focusable"), kind=u"焦点", dedupe=0)
        except Exception:
            pass

    def _a11y_key_focus_cycle(delta):
        try:
            cands = _a11y_focus_candidates()
            if not cands:
                _a11y_say_nothing_focusable()
                return
            cur = renpy.display.focus.get_focused()
            idx = -1
            for i, f in enumerate(cands):
                if getattr(f, "widget", f) is cur:
                    idx = i
                    break
            if idx < 0:
                target = cands[0] if delta > 0 else cands[-1]
            else:
                target = cands[(idx + delta) % len(cands)]
            _a11y_focus_target_set(target)
        except Exception as exc:
            _a11y_error("key.focus_cycle", exc)

    def _a11y_focused_bar():
        """当前焦点控件若是滑杆/滚动条（Bar），返回其 widget，否则 None。"""
        try:
            cur = renpy.display.focus.get_focused()
        except Exception:
            cur = None
        if cur is None:
            return None
        w = getattr(cur, "widget", cur)
        try:
            adj = getattr(w, "adjustment", None)
            if adj is None:
                return None
            if not (hasattr(adj, "change") and hasattr(adj, "range") and hasattr(adj, "value")):
                return None
            cls = _a11y_u(type(w).__name__)
            if u"Bar" in cls or u"Scroll" in cls:
                return w
            # 鸭子类型兜底：有 value/调整器且不是按钮
            try:
                if getattr(w, "value", None) is not None and not hasattr(w, "clicked"):
                    return w
            except Exception:
                pass
        except Exception:
            pass
        return None

    def _a11y_adjust_bar(bar, dx, dy):
        """调整滑杆值并播报（不依赖 Enter 抓取；横向滑杆用左右，纵向用上下）。

        返回 True 表示本方向键已被滑杆消费；返回 False 表示该方向仍应移动焦点。
        """
        try:
            adj = getattr(bar, "adjustment", None)
            if adj is None:
                return False
            rng = float(getattr(adj, "range", 0) or 0)
            old = float(getattr(adj, "value", 0) or 0)
            step = float(getattr(adj, "step", 1) or 1)
        except Exception:
            return False
        if rng <= 0:
            return False
        try:
            vertical = bool(getattr(getattr(bar, "style", None), "bar_vertical", False))
        except Exception:
            vertical = False
        delta = 0.0
        if vertical:
            if dy > 0:
                delta = step
            elif dy < 0:
                delta = -step
        else:
            if dx > 0:
                delta = step
            elif dx < 0:
                delta = -step
        if delta == 0.0:
            return False
        if rng >= 50.0:
            # 100 档滑杆一次走 5 档（引擎默认 step=1 要按很久）
            delta = max(delta, round(rng / 20.0))
        new = old + delta
        if new < 0.0:
            new = 0.0
        elif new > rng:
            new = rng
        if new != old:
            try:
                if isinstance(getattr(adj, "range", 0), int):
                    new = int(round(new))
                adj.change(new)
            except Exception as exc:
                _a11y_error("key.bar", exc)
                return True
        st = A11yHost
        msg = u""
        try:
            msg = _a11y_bar_label(bar) or u""
        except Exception:
            msg = u""
        if not msg:
            msg = _a11y_l("slider")
        try:
            pct = int(round(float(getattr(adj, "value", new) or 0) * 100.0 / rng))
            if u"%" not in msg:
                msg = u"%s %d%%" % (msg, pct)
        except Exception:
            pass
        try:
            st.focus_key = (id(bar), _a11y_control_text(bar))
            st.focus_text = msg
            st.focus_time = time.time()
        except Exception:
            pass
        try:
            if st.speech is not None and _a11y_speech_ok():
                st.speech.say(msg, kind=u"滑杆", interrupt=True, dedupe=0)
        except Exception as exc:
            _a11y_error("key.bar.say", exc)
        _a11y_log("滑杆", u"%s -> %s" % (_a11y_u(type(bar).__name__), msg))
        return True

    def _a11y_key_focus_move(dx, dy):
        """方向键：输入框透传；滑杆直接调值；其余交给 Ren'Py 原生焦点系统。

        0.1.0.0：删除自写的“按中心点打分”空间导航，改为透传（返回 None）给引擎
        的 focus.key_handler（focus_nearest：按控件矩形与方向条件选目标，能正确
        处理同列/同排、变换、视口与禁用控件）。旧自写算法会把“右”判到正上方
        偏右的按钮上，并在没有合适目标时吞掉按键，真机表现为控件乱跳/到不了。
        capture=False 的 Keymap：返回 None=交给游戏/引擎；滑杆消费时不能 return True
        （True 会被当作事件结果 → 结束 interaction，菜单会被关掉），要显式抛
        IgnoreEvent 来“只吞事件、不结束交互”（与引擎自己处理方向键的方式一致）。
        """
        if _a11y_text_input_active():
            return None
        handled = False
        try:
            bar = _a11y_focused_bar()
            if bar is not None and _a11y_adjust_bar(bar, dx, dy):
                handled = True
        except Exception as exc:
            _a11y_error("key.focus_move", exc)
        if handled:
            raise renpy.display.core.IgnoreEvent()
        return None

    def _a11y_key_open_menu():
        """键盘打开游戏菜单（存档/读档/设置都在这里）。

        注意：_invoke_game_menu()/call_in_new_context 用 Ren'Py 的控制流异常
        （RestartException/_noisy_return）结束当前交互，**不能** try/except 吞掉，
        否则菜单永远打不开（实测被吞后日志只剩“打开游戏菜单失败：_noisy_return”）。
        """
        fn = globals().get("_invoke_game_menu")
        if fn is None:
            fn = getattr(store, "_invoke_game_menu", None)
        if fn is not None:
            fn()
            return
        renpy.call_in_new_context("_game_menu")

    def _a11y_key_quit():
        """键盘退出（带游戏原生确认框）。同样不能吞控制流异常。"""
        act = None
        try:
            act = Quit(confirm=True)
        except Exception:
            act = None
        if act is not None:
            renpy.run(act)
            return
        try:
            renpy.quit()
        except Exception as exc:
            _a11y_error("key.quit", exc)

    try:
        from renpy.display.behavior import compile_event as _a11y_compile_event
    except Exception:
        _a11y_compile_event = None

    # 防御：游戏自己的 init 0 脚本可能重设这两个钩子，init 1200 再确认一次
    try:
        if renpy.config.say_menu_text_filter is not _a11y_say_filter:
            _a11y_log("挂载", u"say filter 被游戏覆盖过，重新挂回")
            renpy.config.say_menu_text_filter = _a11y_say_filter
    except Exception as exc:
        _a11y_error("keys.refilter", exc)
    try:
        if renpy.config.tts_function is not _a11y_tts_function:
            _a11y_log("挂载", u"tts_function 被游戏覆盖过，重新挂回")
            renpy.config.tts_function = _a11y_tts_function
    except Exception as exc:
        _a11y_error("keys.retts", exc)

    # 0.1.0.0：方向键导航改为透传给 Ren'Py 原生焦点系统（focus.key_handler → focus_nearest）。
    # 原生导航依赖 config.keymap 的 focus_* / bar_* 绑定（引擎 00keymap 默认就有）。
    # 若游戏脚本删过它们，方向键透传后也无人处理——这里只补缺失项，不改游戏已有绑定。
    _A11Y_NATIVE_KEY_DEFAULTS = {
        "focus_left": ["anyrepeat_K_LEFT", "anyrepeat_KP_LEFT"],
        "focus_right": ["anyrepeat_K_RIGHT", "anyrepeat_KP_RIGHT"],
        "focus_up": ["anyrepeat_K_UP", "anyrepeat_KP_UP"],
        "focus_down": ["anyrepeat_K_DOWN", "anyrepeat_KP_DOWN"],
        "bar_left": ["anyrepeat_K_LEFT", "anyrepeat_KP_LEFT"],
        "bar_right": ["anyrepeat_K_RIGHT", "anyrepeat_KP_RIGHT"],
        "bar_up": ["anyrepeat_K_UP", "anyrepeat_KP_UP"],
        "bar_down": ["anyrepeat_K_DOWN", "anyrepeat_KP_DOWN"],
        "bar_activate": ["mousedown_1", "K_RETURN", "K_KP_ENTER", "K_SELECT"],
        "bar_deactivate": ["mouseup_1", "K_RETURN", "K_KP_ENTER", "K_SELECT"],
    }
    try:
        _a11y_km = renpy.config.keymap
        for _act, _keys in _A11Y_NATIVE_KEY_DEFAULTS.items():
            if not _a11y_km.get(_act):
                _a11y_km[_act] = list(_keys)
                _a11y_log("键位", u"原生键 %s 缺失，按引擎默认补回" % _act)
        _a11y_log("键位", u"原生焦点键 left=%s right=%s up=%s down=%s（方向键导航透传给引擎 focus_nearest）" % (
            _a11y_km.get("focus_left"), _a11y_km.get("focus_right"),
            _a11y_km.get("focus_up"), _a11y_km.get("focus_down")))
    except Exception as exc:
        _a11y_error("keys.focusmap", exc)

    # (动作名, 键名, 说明, 处理函数, 游戏占用时是否跳过, 所属 Keymap)
    # 所属 Keymap："capture"=一律消费的全局键；"pass"=不接管时透传给游戏（输入框/滑杆）
    _A11Y_KEY_SPECS = [
        ("A11yReread", "K_F5", u"重读重读缓冲区最近一项", _a11y_key_reread, True, "capture"),
        ("A11yToggle", "K_F8", u"朗读开关", _a11y_key_toggle, True, "capture"),
        ("A11yReadScreen", "K_F9", u"整屏朗读", _a11y_key_read_screen, True, "capture"),
        ("A11yBackend", "K_F10", u"切换后端", _a11y_key_cycle_backend, True, "capture"),
        ("A11ySnapshot", "K_F11", u"诊断快照", _a11y_key_snapshot, True, "capture"),
        # 0.2.45 P1：键盘焦点与菜单/退出
        ("A11yFocusNext", "K_TAB", u"焦点下一个",
         lambda: _a11y_key_focus_cycle(1), False, "capture"),
        ("A11yFocusPrev", "shift_K_TAB", u"焦点上一个",
         lambda: _a11y_key_focus_cycle(-1), False, "capture"),
        # 0.1.0.0：方向键在滑杆上调节滑杆、在输入框里透传、其余时候移动焦点
        ("A11yFocusLeft", "K_LEFT", u"焦点左 / 滑杆左",
         lambda: _a11y_key_focus_move(-1, 0), False, "pass"),
        ("A11yFocusRight", "K_RIGHT", u"焦点右 / 滑杆右",
         lambda: _a11y_key_focus_move(1, 0), False, "pass"),
        ("A11yFocusUp", "K_UP", u"焦点上 / 滑杆上",
         lambda: _a11y_key_focus_move(0, -1), False, "pass"),
        ("A11yFocusDown", "K_DOWN", u"焦点下 / 滑杆下",
         lambda: _a11y_key_focus_move(0, 1), False, "pass"),
        ("A11yMenu", "alt_K_m", u"打开游戏菜单", _a11y_key_open_menu, True, "capture"),
        # 实测：有的作品把 Esc 和 Alt+字母都吞掉/收不到，F 键最可靠（F11 已验证能到）。
        ("A11yMenuF6", "K_F6", u"打开游戏菜单（F6）", _a11y_key_open_menu, True, "capture"),
        ("A11yQuit", "alt_K_q", u"退出游戏", _a11y_key_quit, True, "capture"),
        ("A11yQuitF7", "K_F7", u"退出游戏（F7）", _a11y_key_quit, True, "capture"),
        # 0.1.0.0：隐私保护开关（矢量遮罩），见 06_privacy.rpy
        ("A11yPrivacy", "alt_shift_K_p", u"隐私保护开关", _a11y_toggle_privacy, False, "capture"),
    ]

    # 0.2.92：运行期占用键复核——若游戏本身已在 config.keymap 里占用某功能键，则自动跳过该键，绝不抢占游戏原生键位。
    _a11y_game_occupied = {}
    try:
        for _gact, _gkeys in list(renpy.config.keymap.items()):
            if not _gact or str(_gact).startswith("A11y"):
                continue
            if isinstance(_gkeys, (list, tuple, set)):
                for _gk in _gkeys:
                    if isinstance(_gk, basestring if 'basestring' in dir(__builtins__) else str):
                        _a11y_game_occupied[_gk] = _gact
    except Exception:
        pass

    _a11y_keymap = {}
    _a11y_keymap_pass = {}
    for _item in _A11Y_KEY_SPECS:
        _name, _spec, _desc, _fn = _item[0], _item[1], _item[2], _item[3]
        _skip_if_occupied = _item[4] if len(_item) > 4 else True
        _group = _item[5] if len(_item) > 5 else "capture"
        if not _spec:
            _a11y_log("键位", u"跳过 %s（%s）：规划阶段因游戏占用键冲突已留空" % (_a11y_u(_name), _desc))
            continue
        if _skip_if_occupied and _spec in _a11y_game_occupied:
            _a11y_log("键位", u"跳过 %s = %s（%s）：已被游戏动作 %s 占用" % (
                _a11y_u(_name), _a11y_u(_spec), _desc, _a11y_u(_a11y_game_occupied[_spec])))
            continue
        try:
            if _a11y_compile_event is not None:
                _a11y_compile_event(_spec, True)
            renpy.config.keymap[_name] = [_spec]
            if _group == "pass":
                _a11y_keymap_pass[_name] = _fn
            else:
                _a11y_keymap[_name] = _fn
            _a11y_log("键位", u"登记 %s = %s（%s，%s）" % (
                _a11y_u(_name), _a11y_u(_spec), _desc, u"透传" if _group == "pass" else u"拦截"))
        except Exception as exc:
            _a11y_log("键位", u"丢弃 %s = %s：引擎不认这个键名（%s）" % (
                _a11y_u(_name), _a11y_u(_spec), _a11y_u(exc)))

    # 0.2.45：有的作品把 Esc 从 game_menu 里删了，键盘用户就再也打不开菜单。
    # 通用修复：只要引擎还有 game_menu 这个动作，就保证 Esc 至少触发它。
    try:
        _a11y_gm = renpy.config.keymap.get("game_menu")
        if _a11y_gm is not None and "K_ESCAPE" not in list(_a11y_gm):
            renpy.config.keymap["game_menu"] = list(_a11y_gm) + ["K_ESCAPE"]
            _a11y_log("键位", u"已把 Esc 补回 game_menu")
    except Exception as _a11y_exc:
        _a11y_log("键位", u"补回 Esc 失败：%s" % _a11y_u(_a11y_exc))

    try:
        if not isinstance(renpy.config.underlay, list):
            renpy.config.underlay = []
        if _a11y_keymap:
            renpy.config.underlay.append(renpy.Keymap(**_a11y_keymap))
        if _a11y_keymap_pass:
            # capture=False：处理函数返回 None 的事件继续流向输入框/焦点系统
            renpy.config.underlay.append(renpy.Keymap(capture=False, **_a11y_keymap_pass))
        _a11y_log("键位", u"config.underlay 已追加 Keymap（init 1200，拦截 %d 个、透传 %d 个动作）" % (
            len(_a11y_keymap), len(_a11y_keymap_pass)))
    except Exception as exc:
        _a11y_error("keys.underlay", exc)
