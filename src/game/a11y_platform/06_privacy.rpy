# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════
# imouto-a11y 0.1.0.0-EXP-2 · 06_privacy —— 隐私保护（矢量遮罩，不落盘的运行期叠层）
#
# 设计（0.1.0.0-EXP-2 重写显隐方式）：
#   · 在 master 与 transient 之间插入独立显示层 a11y_privacy；遮罩是矢量图片
#     a11y_assets/privacy_cover.svg（2048×1536），把 CG / 立绘 / 场景画面（含
#     隐藏内容补丁内的图像）整幅盖住；对话、选项、菜单都在 screens 层，仍可见可用。
#   · 不再用 renpy.show 把遮罩图片塞进场景层：那是“写入场景状态”的做法，会被
#     Ren'Py 存进存档/回滚记录——读档后即使 privacy_on=False，旧遮罩图片仍留在
#     a11y_privacy 层（必须开关一次隐私才消失），存档界面背景也会带着它。
#     现在改为一个只按【运行期状态】A11yHost.privacy_on 渲染的屏幕
#     a11y_privacy_layer_screen：该层存在时也只在 privacy_on=True 才 add 遮罩；
#     privacy_on 每次启动重置 False（不持久化），所以读档/重启后自然显示原画面。
#   · 旧版（0.1.0.0-EXP-1 及之前）的存档若恢复出遗留的遮罩图片 displayable，
#     _a11y_privacy_sync 会把它从 a11y_privacy 层清掉（不依赖开关一次隐私）。
#   · 同步时机：Alt+Shift+P 切换时立即同步；每次 interaction 开始
#     （config.interact_callbacks）与每 0.5s 周期兜底（_a11y_privacy_tick）也同步。
#   · 隐藏内容补丁的 CG 鉴赏把图片画在 screens 层（cs2_picture / cs2_gallery /
#     cs2_debug_gallery），层间遮罩盖不到，所以另挂 overlay 守卫屏；守卫屏的
#     显隐同样只由运行期 privacy_on 决定，不写存档。
# ═══════════════════════════════════════════════════════════════════════════

init -1400 python:

    _A11Y_PRIVACY_LAYER = "a11y_privacy"
    _A11Y_PRIVACY_COVER = "a11y_privacy_cover"
    _A11Y_PRIVACY_SCREEN = "a11y_privacy_layer_screen"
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

    def _a11y_privacy_clear_legacy():
        """清掉旧版通过 renpy.show 写入场景、又被存档恢复出来的遮罩图片。

        旧版把遮罩图片当作场景对象放在 a11y_privacy 层 → 被 Ren'Py 存进存档/回滚记录，
        重启后 privacy_on=False 仍会显示，必须开关一次隐私才消失。新版不再这样做；
        这里对旧存档做一次即时清理（不依赖玩家再按一次快捷键）。
        """
        try:
            if renpy.showing(_A11Y_PRIVACY_COVER, layer=_A11Y_PRIVACY_LAYER):
                renpy.hide(_A11Y_PRIVACY_COVER, layer=_A11Y_PRIVACY_LAYER)
        except Exception:
            pass

    def _a11y_privacy_screen_present():
        try:
            return renpy.display.screen.get_screen(_A11Y_PRIVACY_SCREEN, layer=_A11Y_PRIVACY_LAYER) is not None
        except Exception:
            return False

    def _a11y_privacy_show_cover():
        """运行期显示遮罩：只在 a11y_privacy 层放一个按状态渲染的屏幕，不写场景图片。"""
        _a11y_privacy_clear_legacy()
        try:
            if not _a11y_privacy_screen_present():
                renpy.display.screen.show_screen(_A11Y_PRIVACY_SCREEN, _layer=_A11Y_PRIVACY_LAYER)
        except Exception as exc:
            _a11y_error("privacy.show", exc)

    def _a11y_privacy_hide_cover():
        """运行期隐藏遮罩：隐藏屏幕 + 清掉旧存档可能恢复出的场景图片。"""
        _a11y_privacy_clear_legacy()
        try:
            if _a11y_privacy_screen_present():
                renpy.display.screen.hide_screen(_A11Y_PRIVACY_SCREEN, layer=_A11Y_PRIVACY_LAYER)
        except Exception as exc:
            _a11y_error("privacy.hide", exc)

    def _a11y_privacy_sync():
        """把遮罩显隐同步到运行期状态 privacy_on（False → 一定隐藏并清遗留图片）。"""
        try:
            if _a11y_privacy_active():
                _a11y_privacy_show_cover()
            else:
                _a11y_privacy_hide_cover()
        except Exception as exc:
            _a11y_error("privacy.sync", exc)

    def _a11y_privacy_tick():
        """周期兜底：场景切换、读档、进出菜单、回滚后都按运行期状态重新同步。"""
        _a11y_privacy_sync()

    def _a11y_toggle_privacy():
        st = A11yHost
        try:
            st.privacy_on = not bool(getattr(st, "privacy_on", False))
            _a11y_privacy_sync()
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

screen a11y_privacy_layer_screen():
    zorder 0
    if _a11y_privacy_active():
        add "a11y_privacy_cover" xpos 0 ypos 0 xysize (2048, 1536)

screen a11y_privacy_guard():
    zorder 999
    if _a11y_privacy_active() and _a11y_privacy_guard_active():
        add "a11y_privacy_cover" xpos 0 ypos 0 xysize (2048, 1536)
        text _a11y_l("privacy_on") xalign 0.5 ypos 1392 size 42 color "#9b5968" outlines [(4, "#fffaf0", 0, 0)]
        text _a11y_l("privacy_guard_hint") xalign 0.5 ypos 1454 size 28 color "#9b5968" outlines [(3, "#fffaf0", 0, 0)]

init -1390 python:
    try:
        if _a11y_privacy_sync not in renpy.config.interact_callbacks:
            renpy.config.interact_callbacks.append(_a11y_privacy_sync)
    except Exception as exc:
        _a11y_error("privacy.interact", exc)
    try:
        if "a11y_privacy_guard" not in renpy.config.overlay_screens:
            renpy.config.overlay_screens.append("a11y_privacy_guard")
    except Exception as exc:
        _a11y_error("privacy.overlay", exc)
