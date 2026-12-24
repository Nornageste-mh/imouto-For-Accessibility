# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════
# Gal 无障碍辅助 Demo 快速生成工具（GalA11y Demo） · 02_dialogue —— 对话朗读（say 钩子）
#
# 挂载点：`config.say_menu_text_filter`
#   - 6.99.12：renpy/ast.py:603-604（say 前）、:1443-1444（menu 项）
#   - 8.6    ：renpy/ast.py:971-972（say 前）、:1787-1788（menu 项）
#   ✔ 每个 say 都经过；✘ 拿不到说话人（ast.py 在 filter 之后才写 _last_say_who）
#
# 因此本文件只做两件事：
#   1) 把文本**原样返回**（红线：不许改游戏显示）；
#   2) 记下"待播报"，由 04_focus.rpy 的周期回调在下一拍补齐说话人再朗读。
#
# 说话人来源：store._last_say_who 是**源码表达式字符串**（如 "yuri_"），
#   要再 getattr(store, ...) 取 Character 对象。注意 **不能直接读 .name**：
#   DDLC 用 DynamicCharacter("s_name")，.name 只是表达式 "s_name"；必须走
#   unicode(character)（6.99/py2）或 str(character)（8.x/py3），让引擎先
#   py_eval + substitute 得到显示名（Sayori）。
#
# imouto-a11y 0.1.0.0（重读缓冲区 / 有配音只记不念）：
#   · 默认 `_A11Y_SPEAK_WHEN_VOICED = False`：有配音的剧情行**不自动朗读**，
#     但仍写入重读缓冲区（只记不念）；按 F5 可重听（唯一朗读通路）。
#   · 本作有配音的台词在 cs2_pcm_0 通道播放，逐句语音绑定写在 cs2_voice_bindings
#     （cs2_say_prepare 每句把当前绑定写进 cs2_last_voice；无配音台词为 None）。
#     “有配音”必须按【当前这一句的逐句绑定】判断；不能看 cs2_pcm_0 是否仍在播——
#     上一句语音还没播完就切到无配音台词（主角/旁白）时通道仍在播旧语音，
#     会把无配音台词误判成“有配音”而跳过朗读。
#   · 0.1.0.0-EXP-1：游戏用 assets/full/audio/missing/pcm_*.wav（0.1 秒全静音占位）
#     顶替缺失语音，但 voice_bindings 里仍登记这些路径（410 句、39 场景，主要是大婶/俊成/
#     同学/路人/MFD 等小角色；him 13 句、nek 1 句）。绑定指向这类占位 = 实际没有真人语音，
#     按无配音照常朗读；只有真实 OGG 绑定才算“有配音”。
#   · 台词播报统一走 A11yRepeat（见 01_speech.rpy）：先入缓冲区再播报。
# ═══════════════════════════════════════════════════════════════════════════

init -1700 python:

    # 有配音时是否仍然自动朗读文本。
    # False（默认，0.1.0.0 起）=有配音就不自动念，只写入重读缓冲区；
    # True=始终朗读（读屏用户优先），仍会进缓冲区。
    _A11Y_SPEAK_WHEN_VOICED = False
    _A11Y_VOICE_CHANNELS = ("voice", "cs2_pcm_0")

    def _a11y_voice_path_is_placeholder(path):
        """该语音绑定是否是游戏顶替“缺失语音”的静音占位。

        游戏资源里 assets/full/audio/missing/ 下的 pcm_*.wav 全是同一个 844 字节、
        0.1 秒、8kHz 单声道 8bit 全静音（样本全 0x80）的占位文件；voice_bindings 仍登记
        它们（patch2 的 voice_bindings.json 里 410 条），cs2_say_prepare 也照常写入
        cs2_last_voice。这种句子实际听不到任何人声 → 视为无配音，照常朗读。
        """
        try:
            s = _a11y_u(path).replace("\\", "/").strip().lower()
            if not s:
                return True
            if "/audio/missing/" in s:
                return True
            base = s.rsplit("/", 1)[-1]
            if base.startswith("pcm_") and base.endswith(".wav"):
                return True
            return False
        except Exception:
            return False

    def _a11y_voice_playing():
        """本句是否有配音。

        本作语音不走引擎默认 voice 通道，而是 cs2_pcm_0（mixer=voice）；
        cs2_say_prepare(scene, index) 每句把逐句语音绑定写进
        store.cs2_last_voice（无配音为 None），绑定表在 store.cs2_voice_bindings。
        判定【以当前句的逐句绑定为准】，不看 cs2_pcm_0 是否还在播上一句——
        上一句语音未播完时切到无配音台词（主角/旁白）会被误判为“有配音”而漏读。
        0.1.0.0-EXP-1：绑定指向 assets/full/audio/missing/ 下的静音占位 WAV
        （pcm_*.wav，顶替缺失语音）时也算“无配音”，照常朗读。
        只有拿不到当前句信息（如非剧情界面/引擎早期）时才回退看通道。
        """
        try:
            st = renpy.store
        except Exception:
            st = None
        try:
            dlg = getattr(st, "cs2_dialogue", None)
            if dlg is not None:
                scene, index = dlg[0], dlg[1]
                vb = getattr(st, "cs2_voice_bindings", None)
                if vb is not None and hasattr(vb, "get"):
                    row = vb.get(scene)
                    if row is None or not hasattr(row, "get"):
                        return False
                    bound = row.get(str(index)) or row.get(index)
                    if not bound:
                        return False
                    if _a11y_voice_path_is_placeholder(bound):
                        return False   # 缺失语音的静音占位 → 实际无配音，照常朗读
                    return True
                # 绑定表不可用：cs2_say_prepare 写入的 cs2_last_voice 就是当前句绑定
                lv = getattr(st, "cs2_last_voice", None)
                return bool(lv) and not _a11y_voice_path_is_placeholder(lv)
        except Exception:
            pass
        # 回退：拿不到当前句信息时才看通道/最近绑定
        for _ch in _A11Y_VOICE_CHANNELS:
            try:
                _playing = renpy.audio.music.get_playing(_ch)
                if _playing and not _a11y_voice_path_is_placeholder(_playing):
                    return True
            except Exception:
                pass
        try:
            _lv = getattr(st, "cs2_last_voice", None)
            if _lv and not _a11y_voice_path_is_placeholder(_lv):
                return True
        except Exception:
            pass
        return False

    def _a11y_character_display_name(obj):
        """让 Character 自己把名字求值成显示名。

        6.99（Python 2）的 Character.__unicode__：dynamic 时先 py_eval(self.name)
        再 substitute；8.x（Python 3）的 __str__ 语义相同（8.5 起还允许 name
        是 callable）。直接读 .name 只能拿到源码表达式 "s_name"，所以必须先
        走引擎的求值入口；任何失败都返回空，由调用方决定回退或按旁白处理。
        """
        try:
            if _A11Y_PY2:
                return _a11y_u(unicode(obj))
            return _a11y_u(str(obj))
        except TypeError:
            return u""
        except Exception:
            return u""

    def _a11y_speaker_name():
        """尽力从 _last_say_who 解析显示名；解析不了就返回空（当成旁白）。"""
        try:
            w = getattr(renpy.store, "_last_say_who", None)
        except Exception:
            return u""
        if w is None:
            return u""
        obj = None
        if isinstance(w, _A11Y_TEXT):
            expr = w.strip()
            if not expr or expr in (u"None", u"none"):
                return u""
            if len(expr) >= 2 and expr[0] in (u"'", u'"') and expr[-1] == expr[0]:
                return _a11y_clean(expr[1:-1])
            try:
                obj = getattr(renpy.store, expr, None)
            except Exception:
                obj = None
            if obj is None:
                return u""
        else:
            obj = w
        # 字符串形式的 who（expression 求值成字符串）：直接当名字
        if isinstance(obj, _A11Y_TEXT) or isinstance(obj, str):
            return _a11y_clean(_a11y_u(obj))
        # 只有 Ren'Py Character 才有 name + dynamic 这对属性
        try:
            is_character = hasattr(obj, "name") and hasattr(obj, "dynamic")
        except Exception:
            is_character = False
        if is_character:
            # 1) 交给引擎求值（DynamicCharacter 的 .name 是表达式）
            nm = _a11y_character_display_name(obj)
            if nm:
                nm = _a11y_clean(nm)
                # Character(_(u"Yuri")) 这类翻译包壳
                if nm.startswith(u"_(") and nm.endswith(u")"):
                    nm = nm[2:-1].strip()
                if nm.startswith(u"_(") and nm.endswith(u")"):
                    nm = nm[2:-1].strip()
                return nm
            # 2) 求值失败：dynamic 角色的 .name 只是源码表达式，宁可不报名字，
            #    也不能把 "s_name" 念给用户。
            try:
                if getattr(obj, "dynamic", False):
                    return u""
            except Exception:
                pass
        # 3) 非 Character（老式对象）或静态角色求值失败：退回 .name 字面量
        try:
            nm = getattr(obj, "name", None)
        except Exception:
            return u""
        if nm is None:
            return u""
        if callable(nm):
            try:
                nm = nm()
            except Exception:
                return u""
        nm = _a11y_clean(nm)
        # Character(_(u"Yuri")) 这类翻译包壳
        if nm.startswith(u"_(") and nm.endswith(u")"):
            nm = nm[2:-1].strip()
        if nm.startswith(u"_(") and nm.endswith(u")"):
            nm = nm[2:-1].strip()
        return nm

    def _a11y_prepare_speech_text(raw):
        """把 say 文本整理成可朗读的一句话：先替换变量，再清标签。"""
        s = _a11y_u(raw)
        if not s:
            return u""
        try:
            s = renpy.substitute(s)
        except Exception:
            pass
        return _a11y_clean(s)

    def _a11y_predicting():
        """引擎预测阶段（非真实显示）返回 True —— 预测也会经过 say filter。

        6.99/7.x 的 Say.predict 会调用 config.say_menu_text_filter；若把预测文本
        也记成"待播报"，待机时会提前念出后面的台词、并在真正显示时重复。
        """
        try:
            p = getattr(renpy.display, "predict", None)
            return bool(p is not None and getattr(p, "predicting", False))
        except Exception:
            return False

    def _a11y_note_text(raw):
        """filter 每被调用一次就记一条"待播报"（不在这里发声）。"""
        st = A11yHost
        try:
            if _a11y_predicting():
                return
            text = _a11y_prepare_speech_text(raw)
            if not text:
                return
            st.pending_text = text
            st.pending_seq += 1
            st.pending_time = time.time()
        except Exception as exc:
            _a11y_error("dialogue.note", exc)

    def _a11y_say_filter(s):
        """必须原样返回；游戏自己的 filter 若存在，先链式调用并保留其结果。"""
        out = s
        try:
            orig = _A11Y_ORIG_SAY_FILTER
        except Exception:
            orig = None
        if orig is not None:
            try:
                got = orig(s)
                if got is not None:
                    out = got
            except Exception as exc:
                _a11y_error("dialogue.orig_filter", exc)
        try:
            _a11y_note_text(out)
        except Exception:
            pass
        return out

    try:
        _A11Y_ORIG_SAY_FILTER = renpy.config.say_menu_text_filter
    except Exception:
        _A11Y_ORIG_SAY_FILTER = None
    renpy.config.say_menu_text_filter = _a11y_say_filter
    _a11y_log("挂载", u"config.say_menu_text_filter 已挂载（原 filter=%s）" % (
        _A11Y_ORIG_SAY_FILTER is not None))

    def _a11y_choice_screen():
        # 6.99 无 renpy.get_screen 导出 —— 统一走 00_contract 的兼容层
        return _a11y_get_screen("choice")

    def _a11y_dialogue_tick():
        """周期回调：把最近一次 say 说出来（含说话人前缀）。

        与菜单的关系：choice 屏在场时，菜单标签也会经过 say filter；此时不念，
        把序号标记为已处理，交给 03_menu.rpy 整体播报，避免"半句台词 + 选项"抢读。
        """
        st = A11yHost
        if st.pending_seq <= st.spoken_seq:
            return
        if not _a11y_speech_ok():
            st.spoken_seq = st.pending_seq
            return
        if _a11y_choice_screen() is not None:
            st.spoken_seq = st.pending_seq
            return
        if time.time() - st.pending_time < 0.04:
            return
        st.spoken_seq = st.pending_seq
        text = st.pending_text
        if not text:
            return
        who = _a11y_speaker_name()
        line = (u"%s: %s" % (who, text)) if who else text
        st.last_line = line
        rpt = getattr(st, "repeat_buf", None)
        voiced = _a11y_voice_playing()
        speak_now = not (voiced and not _A11Y_SPEAK_WHEN_VOICED)
        if not speak_now:
            # 有配音：默认不自动朗读，但整句必须进入重读缓冲区（只记不念）
            if rpt is not None:
                rpt.note(line)
            _a11y_log("跳过", u"有配音，只记不念并进入重读缓冲区：%s" % line)
            return
        if rpt is not None:
            rpt.say(line, kind=u"对话", interrupt=True)
            return
        speech = st.speech
        if speech is not None:
            speech.say(line, kind=u"对话", interrupt=True, dedupe=0)
