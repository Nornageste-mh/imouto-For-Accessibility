# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════
# imouto-a11y 0.1.0.0 · 06_privacy —— 隐私保护（矢量遮罩）
#
# 设计：
#   · 在 master 与 transient 之间插入独立显示层 a11y_privacy，把当前
#     CG / 立绘 / 场景画面（含隐藏内容补丁内的图像）整幅盖住；对话文本、
#     选项、菜单都在 screens 层，仍然可见、可用、可朗读。
#   · 遮罩是矢量图片 a11y_assets/privacy_cover.svg（2x 渲染、任意缩放不糊）。
#   · 隐藏内容补丁的 CG 鉴赏把图片画在 screens 层（cs2_picture / cs2_gallery /
#     cs2_debug_gallery），层间遮罩盖不到，所以另挂一个 overlay 守卫屏，
#     这些屏出现时用同一张矢量图整屏遮住。
#   · 组合键 Alt+Shift+P 开/关，运行期即时生效，不写存档、不持久化。
# ═══════════════════════════════════════════════════════════════════════════

init -1400 python:

    _A11Y_PRIVACY_LAYER = "a11y_privacy"
    _A11Y_PRIVACY_COVER = "a11y_privacy_cover"
    _A11Y_PRIVACY_GUARD_SCREENS = ("cs2_picture", "cs2_gallery", "cs2_debug_gallery")

    try:
        if _A11Y_PRIVACY_LAYER not in renpy.config.layers:
            _a11y_layers = list(renpy.config.layers)
            if "master" in _a11y_layers:
                _a11y_layers.insert(_a11y_layers.index("master") + 1, _A11Y_PRIVACY_LAYER)
            else:
                _a11y_layers.insert(0, _A11Y_PRIVACY_LAYER)
            renpy.config.layers[:] = _a11y_layers
        _a11y_log("隐私", u"显示层顺序：%s" % u" → ".join(renpy.config.layers))
    except Exception as exc:
        _a11y_error("privacy.layers", exc)

    try:
        renpy.image(_A11Y_PRIVACY_COVER, "a11y_assets/privacy_cover.svg")
    except Exception as exc:
        _a11y_error("privacy.image", exc)

    try:
        A11yHost.privacy_on = False
    except Exception:
        pass

    def _a11y_privacy_active():
        try:
            return bool(getattr(A11yHost, "privacy_on", False))
        except Exception:
            return False

    def _a11y_privacy_show_cover():
        try:
            shown = False
            try:
                shown = bool(renpy.showing(_A11Y_PRIVACY_COVER, layer=_A11Y_PRIVACY_LAYER))
            except Exception:
                shown = False
            if not shown:
                renpy.show(_A11Y_PRIVACY_COVER, layer=_A11Y_PRIVACY_LAYER)
        except Exception as exc:
            _a11y_error("privacy.show", exc)

    def _a11y_privacy_hide_cover():
        try:
            renpy.hide(_A11Y_PRIVACY_COVER, layer=_A11Y_PRIVACY_LAYER)
        except Exception as exc:
            _a11y_error("privacy.hide", exc)

    def _a11y_privacy_tick():
        """周期兜底：场景切换、读档、进出菜单后重新把遮罩放回显示层。"""
        if _a11y_privacy_active():
            _a11y_privacy_show_cover()

    def _a11y_toggle_privacy():
        st = A11yHost
        try:
            st.privacy_on = not bool(getattr(st, "privacy_on", False))
            if st.privacy_on:
                _a11y_privacy_show_cover()
            else:
                _a11y_privacy_hide_cover()
            try:
                renpy.restart_interaction()
            except Exception:
                pass
            _a11y_log("隐私", u"privacy_on=%s" % st.privacy_on)
            if st.speech is not None and _a11y_speech_ok():
                st.speech.say(_a11y_l("privacy_on") if st.privacy_on else _a11y_l("privacy_off"),
                              kind=u"隐私", interrupt=True, dedupe=0)
        except Exception as exc:
            _a11y_error("privacy.toggle", exc)
        # 不 return True：Keymap 把非 None 返回值当作事件结果（True=结束 interaction →
        # 剧情推进一句）；capture Keymap 会在返回 None 后自己抛 IgnoreEvent 吞键。
        return None

    def _a11y_privacy_guard_active():
        if not _a11y_privacy_active():
            return False
        for _sn in _A11Y_PRIVACY_GUARD_SCREENS:
            try:
                if _a11y_get_screen(_sn) is not None:
                    return True
            except Exception:
                pass
        return False

screen a11y_privacy_guard():
    zorder 999
    if _a11y_privacy_active() and _a11y_privacy_guard_active():
        add "a11y_privacy_cover" xpos 0 ypos 0 xysize (2048, 1536)
        text _a11y_l("privacy_on") xalign 0.5 ypos 1392 size 42 color "#9b5968" outlines [(4, "#fffaf0", 0, 0)]
        text _a11y_l("privacy_guard_hint") xalign 0.5 ypos 1454 size 28 color "#9b5968" outlines [(3, "#fffaf0", 0, 0)]

init -1390 python:
    try:
        if "a11y_privacy_guard" not in renpy.config.overlay_screens:
            renpy.config.overlay_screens.append("a11y_privacy_guard")
    except Exception as exc:
        _a11y_error("privacy.overlay", exc)
