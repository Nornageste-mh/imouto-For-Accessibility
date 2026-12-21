# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════
# Gal 无障碍辅助 Demo 快速生成工具（GalA11y Demo） · 01_speech —— 语音后端链（NVDA → SAPI → 日志）
#
# 为什么不用引擎自带 self-voicing 出声：
#   1) 引擎的 tts_voice_channels 配音守卫（tts.py `displayable()`）会在有配音时
#      直接吞掉文本；本作多数台词有配音。
#   2) 6.99 与 8.x 的 `alt` / 自语音细节不同，靠引擎出声等于把兼容性交给版本。
#   3) 双朗读：只要引擎出声、补丁也出声，同一句就会念两遍。
# 做法：**引擎自语音保持关闭**（init 时强制 False），并接管 `config.tts_function`
#      把引擎万一发出的语音只记日志、不发声 → 结构上不可能双朗读。
#
# 语音后端（NVDA → SAPI → 日志，对齐 Framework/platform/Nvda.cs 与 Speech.cs）：
#   1) 随包提供 x64 nvdaControllerClient64.dll（放游戏根目录），后端按绝对路径
#      依次在 game/、游戏根、game/a11y_platform/ 查找并加载。
#   2) 探活：testIfRunning()==0 视为在跑；非 0 时用 cancelSpeech() 做无副作用探活，
#      返回 0 即视为已连接，日志写出 testIfRunning/cancelSpeech 返回值。
#   3) 先开游戏后开 NVDA：未连接时每 2 秒重探；自动模式下周期维护会自动升级到 NVDA。
#   4) 当前后端发送失败（如 NVDA 中途退出、speakText rc!=0）时自动降级到链上其它
#      可用后端，并把降级原因写进日志；F10 手动切换后本会话不再自动升级。
# ═══════════════════════════════════════════════════════════════════════════

init -1800 python:
    # os 用 00_contract 里定义的别名 _a11y_os：引擎 00keymap 会 del os（见 00_contract 注释）。
    import codecs
    import sys as _a11y_sys
    import ctypes as _a11y_ctypes
    import subprocess as _a11y_subprocess
    import tempfile as _a11y_tempfile

    _A11Y_TTS_PREF = "auto"          # auto / nvda / sapi / log
    _A11Y_SAPI_RATE = 0          # -10 .. 10

    class A11yLogBackend(object):
        """只写日志、不出声；给无声环境与自动化测试用。"""

        name = "日志"

        def available(self):
            return True

        def speak(self, text):
            _a11y_log("朗读", u"[log] %s" % text)

        def stop(self):
            pass

    class A11yNvdaBackend(object):
        """NVDA Controller Client；32/64 位必须与游戏 python 位数一致。

        DLL 探测顺序（照抄 OurBriefEternity/5omeday 的教训，必须按绝对路径加载）：
            1) <游戏>/game/                  （config.gamedir）
            2) <游戏>/                       （config.basedir，本版 DLL 放这里）
            3) <游戏>/game/a11y_platform/    （补丁自己的目录）
            4) 裸 DLL 名（系统搜索路径，最后兜底）
        文件名为 nvdaControllerClient64.dll 或 nvdaControllerClient.dll。
        """

        name = "NVDA"
        DLL_NAMES = ("nvdaControllerClient64.dll", "nvdaControllerClient.dll")
        RETRY_INTERVAL = 2.0

        def __init__(self):
            self.dll = None
            self.dll_path = u""
            self.reason = u"未探测"
            self.ok = False
            self.tried = False
            self.checked_at = 0.0
            try:
                self._load()
            except Exception as exc:
                self.reason = u"加载异常：%s" % _a11y_u(exc)

        def _candidate_paths(self):
            bits = 64 if _a11y_sys.maxsize > 2 ** 32 else 32
            leaves = (u"nvdaControllerClient%d.dll" % bits, u"nvdaControllerClient.dll")
            dirs = []
            try:
                gamedir = getattr(renpy.config, "gamedir", None)
            except Exception:
                gamedir = None
            try:
                basedir = getattr(renpy.config, "basedir", None)
            except Exception:
                basedir = None
            for d in (gamedir, basedir, _a11y_basedir()):
                if d and d not in dirs:
                    dirs.append(d)
            try:
                if gamedir:
                    adir = _a11y_os.path.join(gamedir, "a11y_platform")
                    if adir not in dirs:
                        dirs.append(adir)
            except Exception:
                pass
            out = []
            for leaf in leaves:
                for d in dirs:
                    try:
                        p = _a11y_os.path.join(d, leaf)
                    except Exception:
                        continue
                    if p not in out:
                        out.append(p)
            return out

        def _bind(self, path):
            dll = _a11y_ctypes.WinDLL(path)
            dll.nvdaController_testIfRunning.argtypes = []
            dll.nvdaController_testIfRunning.restype = _a11y_ctypes.c_long
            dll.nvdaController_speakText.argtypes = [_a11y_ctypes.c_wchar_p]
            dll.nvdaController_speakText.restype = _a11y_ctypes.c_long
            dll.nvdaController_cancelSpeech.argtypes = []
            dll.nvdaController_cancelSpeech.restype = _a11y_ctypes.c_long
            return dll

        def _load(self):
            self.tried = True
            self.dll = None
            self.dll_path = u""
            if not _a11y_sys.platform.startswith("win"):
                self.reason = u"非 Windows"
                return False
            errors = []
            for path in self._candidate_paths():
                if not _a11y_os.path.isfile(path):
                    continue
                try:
                    self.dll = self._bind(path)
                    self.dll_path = _a11y_u(path)
                    self.reason = u"DLL 已加载：%s" % self.dll_path
                    return True
                except Exception as exc:
                    errors.append(u"%s (%s)" % (_a11y_u(path), _a11y_u(exc)))
            for leaf in self.DLL_NAMES:
                try:
                    self.dll = self._bind(leaf)
                    self.dll_path = _a11y_u(leaf)
                    self.reason = u"DLL 已加载（系统搜索路径）：%s" % self.dll_path
                    return True
                except Exception:
                    pass
            if errors:
                self.reason = u"未找到可加载的 nvdaControllerClient DLL（%s）" % u"；".join(errors[:2])
            else:
                self.reason = u"未找到 nvdaControllerClient DLL（游戏根目录 / game 目录 / game/a11y_platform）"
            return False

        def _probe(self):
            """探活。testIfRunning==0 → 在跑；非 0 → 用 cancelSpeech 无副作用探活（Framework 修正）。"""
            self.checked_at = time.time()
            if self.dll is None:
                self.ok = False
                return False
            try:
                rc = int(self.dll.nvdaController_testIfRunning())
            except Exception as exc:
                self.ok = False
                self.reason = u"testIfRunning 异常：%s" % _a11y_u(exc)
                return False
            if rc == 0:
                self.ok = True
                self.reason = u"在跑（testIfRunning=0）"
                return True
            try:
                probe = int(self.dll.nvdaController_cancelSpeech())
            except Exception as exc:
                self.ok = False
                self.reason = u"未运行（testIfRunning=%s；cancelSpeech 异常：%s）" % (rc, _a11y_u(exc))
                return False
            if probe == 0:
                self.ok = True
                self.reason = u"在跑（testIfRunning=%s，cancelSpeech=0 探活通过）" % rc
                _a11y_log("后端", u"NVDA 探活：testIfRunning=%s，cancelSpeech=0，按已连接处理" % rc)
                return True
            self.ok = False
            self.reason = u"未运行（testIfRunning=%s，cancelSpeech=%s）" % (rc, probe)
            return False

        def available(self):
            now = time.time()
            if self.dll is None:
                if (not self.tried) or (now - self.checked_at) >= self.RETRY_INTERVAL:
                    self.checked_at = now
                    self._load()
                return False
            if self.checked_at > 0.0 and (now - self.checked_at) < self.RETRY_INTERVAL:
                return bool(self.ok)
            return self._probe()

        def speak(self, text):
            if self.dll is None:
                raise RuntimeError(u"NVDA DLL 未加载")
            rc = int(self.dll.nvdaController_speakText(text))
            if rc != 0:
                self.ok = False
                self.checked_at = 0.0
                raise RuntimeError(u"nvdaController_speakText rc=%s" % rc)

        def stop(self):
            if self.dll is not None:
                try:
                    self.dll.nvdaController_cancelSpeech()
                except Exception as exc:
                    _a11y_error("nvda.cancel", exc)

    class A11ySayVbsBackend(object):
        """SAPI：写 UTF-16 临时文件 → wscript a11y_say.vbs 朗读。

        文本走文件而不是命令行，绕开 py2 下 wscript 参数的中文编码坑
        （引擎自己的 default_tts_function 用 fsencode，那是另一条已验证路径）。
        """

        name = "SAPI"

        def __init__(self):
            self.vbs = u""
            self.proc = None
            self.reason = u""
            for getter in ("gamedir", "basedir"):
                try:
                    cand = _a11y_os.path.join(getattr(renpy.config, getter), "a11y_say.vbs")
                    if _a11y_os.path.isfile(cand):
                        self.vbs = cand
                        break
                except Exception:
                    pass
            if not self.vbs:
                self.reason = u"未找到 a11y_say.vbs"
            else:
                self.reason = u"a11y_say.vbs 就绪"

        def available(self):
            return bool(self.vbs) and _a11y_sys.platform.startswith("win")

        def _kill_old(self):
            if self.proc is None:
                return
            try:
                if self.proc.poll() is None:
                    self.proc.terminate()
            except Exception:
                pass
            self.proc = None

        def speak(self, text):
            if not self.available():
                raise RuntimeError(u"SAPI 不可用：%s" % (self.reason or u"缺少 a11y_say.vbs"))
            self._kill_old()
            path = u""
            try:
                fd, path = _a11y_tempfile.mkstemp(prefix="a11y_say_", suffix=".txt")
                _a11y_os.close(fd)
                with codecs.open(path, "w", "utf-16") as f:
                    f.write(text)
                args = [u"wscript.exe", self.vbs, path, u"%d" % _A11Y_SAPI_RATE]
                if _A11Y_PY2:
                    args = [_a11y_s(a) for a in args]
                self.proc = _a11y_subprocess.Popen(args)
            except Exception as exc:
                _a11y_error("sapi.speak", exc)
                try:
                    if path and _a11y_os.path.exists(path):
                        _a11y_os.remove(path)
                except Exception:
                    pass
                raise

        def stop(self):
            self._kill_old()

    class A11ySpeech(object):
        """后端选择 + 去重 + 历史 + 失败自动降级/自动升级。所有播报都从这里出去。"""

        def __init__(self):
            self.backends = [A11yNvdaBackend(), A11ySayVbsBackend(), A11yLogBackend()]
            self.active = None
            self.last_text = u""
            self.last_time = 0.0
            self.history = []
            self.user_choice = False

        def _wanted(self):
            want = (_A11Y_TTS_PREF or u"auto").strip().lower()
            for b in self.backends:
                if want == u"nvda" and b.name == "NVDA":
                    return [b]
                if want in (u"sapi", u"vbs") and b.name == "SAPI":
                    return [b]
                if want == u"log" and b.name == "日志":
                    return [b]
            return self.backends

        def _available(self, backend):
            try:
                return bool(backend.available())
            except Exception:
                return False

        def _use(self, backend, why=u""):
            if backend is self.active:
                return
            old = self.active
            self.active = backend
            A11yHost.backend = backend
            A11yHost.backend_name = _a11y_u(backend.name)
            try:
                if old is not None:
                    old.stop()
            except Exception:
                pass
            _a11y_log("后端", u"切换到 %s%s" % (
                _a11y_u(backend.name), (u"（%s）" % why) if why else u""))

        def start(self):
            chain = []
            details = []
            for b in self._wanted():
                ok = self._available(b)
                chain.append(u"%s=%s" % (_a11y_u(b.name), ok))
                try:
                    why = getattr(b, "reason", u"")
                except Exception:
                    why = u""
                if why:
                    details.append(u"%s[%s]" % (_a11y_u(b.name), _a11y_u(why)))
                if ok and self.active is None:
                    self.active = b
            if self.active is None:
                self.active = self.backends[-1]
            A11yHost.backend = self.active
            A11yHost.backend_name = _a11y_u(self.active.name)
            _a11y_log("后端", u"链条 %s → 采用 %s" % (u" ".join(chain), A11yHost.backend_name))
            if details:
                _a11y_log("后端", u"探测详情：%s" % u"；".join(details))

        def cycle(self):
            avail = []
            for b in self._wanted():
                if self._available(b):
                    avail.append(b)
            if not avail:
                return A11yHost.backend_name
            idx = -1
            for i, b in enumerate(avail):
                if b is self.active:
                    idx = i
                    break
            self.user_choice = True
            nxt = avail[(idx + 1) % len(avail)]
            self._use(nxt, u"手动切换")
            return A11yHost.backend_name

        def tick(self):
            """周期维护（约 2s 一次）：自动模式下，启动后 NVDA 才就绪 → 自动升级到 NVDA。

            仅在未手动切换过（user_choice=False）且 _A11Y_TTS_PREF=auto 时生效。
            """
            if self.user_choice:
                return
            want = (_A11Y_TTS_PREF or u"auto").strip().lower()
            if want not in (u"", u"auto"):
                return
            try:
                cur = self.active
                if cur is not None and _a11y_u(getattr(cur, "name", u"")) == u"NVDA":
                    return
                nvda = None
                for b in self.backends:
                    if _a11y_u(getattr(b, "name", u"")) == u"NVDA":
                        nvda = b
                        break
                if nvda is None:
                    return
                if nvda.available():
                    self._use(nvda, u"检测到 NVDA 就绪，自动升级")
            except Exception as exc:
                _a11y_error("speech.tick", exc)

        def say(self, text, kind=u"读", interrupt=True, dedupe=1.2):
            st = A11yHost
            if not _a11y_speech_ok():
                return False
            text = _a11y_clean(text)
            if not text:
                return False
            now = time.time()
            if dedupe and text == self.last_text and (now - self.last_time) < dedupe:
                return False
            # 先用当前后端；它失败（例如 NVDA 中途退出、speakText rc!=0）就沿链降级。
            chain = []
            if self.active is not None:
                chain.append(self.active)
            for b in self._wanted():
                if b not in chain:
                    chain.append(b)
            spoken = False
            last_exc = None
            for b in chain:
                try:
                    if b is not self.active and not self._available(b):
                        continue
                    if interrupt:
                        try:
                            b.stop()
                        except Exception:
                            pass
                    b.speak(text)
                    spoken = True
                    if b is not self.active:
                        try:
                            if hasattr(b, "ok"):
                                b.ok = True
                        except Exception:
                            pass
                        self._use(b, u"自动降级")
                    break
                except Exception as exc:
                    last_exc = exc
                    _a11y_error(u"speech.say.%s" % _a11y_u(getattr(b, "name", u"?")), exc)
                    try:
                        if hasattr(b, "ok"):
                            b.ok = False
                            b.checked_at = 0.0
                    except Exception:
                        pass
            if not spoken and last_exc is not None:
                _a11y_error("speech.say", last_exc)
            self.last_text = text
            self.last_time = now
            self.history.append(text)
            if len(self.history) > 30:
                del self.history[:-30]
            st.last_text = text
            st.last_time = now
            _a11y_log(kind, u"backend=%s %s" % (A11yHost.backend_name, text))
            return spoken

        def repeat(self):
            # 兼容旧入口：完整重读语义见 A11yRepeat（重读缓冲区）
            rb = getattr(A11yHost, "repeat_buf", None)
            if rb is not None:
                return rb.again()
            if not self.history:
                self.say(_a11y_l("read_screen_nothing") or A11Y_T["nothing"], kind=u"重读", dedupe=0)
                return False
            self.say(self.history[-1], kind=u"重读", dedupe=0)
            return True

        def stop(self):
            if self.active is not None:
                try:
                    self.active.stop()
                except Exception:
                    pass

    class A11yRepeat(object):
        """重读缓冲区（对齐 Framework/platform/Repeat.cs 三条规则）。

        1) 玩家可能想重听的内容都要进缓冲区：有配音的台词只记不念，但按重读键要能听到；
        2) 选项这类临时内容用 push/drop 成对管理，撤销后回到台词；
        3) 重读是玩家主动请求：直接走 Speech，不经过任何去重与排队。
        重读（again）只念本缓冲区里的内容，不读界面焦点/菜单/系统提示。
        """

        def __init__(self):
            self.history = []
            self.priority = u""
            self.priority_tag = u""

        def current(self):
            if self.priority:
                return self.priority
            if self.history:
                return self.history[-1]
            return u""

        def note(self, text):
            """只进缓冲区，不播报（有配音台词 / 快进经过的台词）。"""
            text = _a11y_clean(text)
            if not text:
                return
            if self.history and self.history[-1] == text:
                return
            self.history.append(text)
            while len(self.history) > 4:
                self.history.pop(0)

        def _speak(self, text, kind, interrupt=True):
            st = A11yHost
            if st.speech is None:
                return False
            return st.speech.say(text, kind=kind, interrupt=interrupt, dedupe=0)

        def say(self, text, kind=u"朗读", interrupt=True):
            """进缓冲区并播报。"""
            text = _a11y_clean(text)
            if not text:
                return False
            self.note(text)
            return self._speak(text, kind, interrupt)

        def push(self, text, tag=u"", interrupt=True):
            """临时优先项（选项列表）：进缓冲区并播报，重读时优先于台词。"""
            text = _a11y_clean(text)
            if not text:
                return False
            self.priority = text
            self.priority_tag = tag or u""
            self.note(text)
            return self._speak(text, u"菜单", interrupt)

        def drop(self, tag=u""):
            """撤销临时优先项（选完了 / 选项屏消失）。tag 不匹配不动，防止误伤新项。"""
            if not self.priority:
                return
            if tag and self.priority_tag != tag:
                return
            self.priority = u""
            self.priority_tag = u""

        def again(self):
            """重读：只念缓冲区当前内容（优先项 → 最近一句）；空缓冲区如实说明。"""
            text = self.current()
            if not text:
                _a11y_log("重读", u"缓冲区为空")
                if A11yHost.speech is not None:
                    A11yHost.speech.say(_a11y_l("reread_empty"), kind=u"重读", interrupt=True, dedupe=0)
                return False
            _a11y_log("重读", u"[buffer] " + text)
            return self._speak(text, u"重读", True)

    # ── 接管引擎自语音：只记日志、不发声，结构上排除双朗读 ────────────────
    def _a11y_tts_function(s):
        try:
            _a11y_log("引擎自语音", _a11y_u(s))
        except Exception:
            pass
        return None

    try:
        _a11y_orig_tts = renpy.config.tts_function
        renpy.config.tts_function = _a11y_tts_function
        _a11y_log("接管", u"config.tts_function 已接管（引擎自语音只记日志）")
    except Exception as exc:
        _a11y_error("tts.takeover", exc)

    try:
        renpy.game.preferences.self_voicing = False
        _a11y_log("自语音", u"已强制 preferences.self_voicing=False")
    except Exception as exc:
        _a11y_error("tts.self_voicing", exc)

    A11yHost.speech = A11ySpeech()
    A11yHost.repeat_buf = A11yRepeat()
    A11yHost.speech.start()
