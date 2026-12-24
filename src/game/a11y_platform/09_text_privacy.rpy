# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════
# imouto-a11y 0.1.0.1 · 09_text_privacy —— 隐私保护（文字打码，只影响画面）
#
# 只改“屏幕显示”：通过 config.replace_text 在 Text 显示组件拆出的 TEXT 记号上做替换。
# 不改 AST 的 say/menu 文本、不改存档/历史数据、不改朗读原文（读屏仍照常朗读）。
# 运行期状态是 A11yHost.privacy_on（Alt+Shift+P），每次启动重置 False、不持久化。
#
# 两种模式（a11y_config.json 的 privacy_text_mode）：
#   all    —— 全部打码（默认）：所有非空白字符显示为 ■，保留空白/换行。
#   tokens —— 关键词打码（SHA-256 黑名单）：
#             敏感词的“原文”不放进代码或安装包；黑名单文件每行只存一个 64 位十六进制
#             SHA-256 摘要。运行时把文字切成词（拉丁/数字按整词，CJK 按连续文字段生成
#             1..MAX_NGRAM 长的候选切分），对候选做 NFKC + casefold 归一化后算 SHA-256，
#             命中黑名单就把该候选覆盖到的字符显示成 ■。哈希文件缺失/为空时按“全部打码”
#             fail-closed，避免因为没配置词表而泄露文字。
#             黑名单文件路径：a11y_config.json 的 privacy_token_hash_file（默认
#             a11y_sensitive_tokens.txt，相对于游戏根目录；也可写绝对路径）。
#             文件格式：UTF-8，每行 64 位十六进制 SHA-256；空行与 # 开头注释忽略。
#
# 说明：这里是“隐私遮盖”，不是内容审核；哈希摘要不可逆但可被字典比对，词表文件请自行
#       保管，不要提交到公开仓库或随包分发。
# ═══════════════════════════════════════════════════════════════════════════

init 1400 python:
    import hashlib as _a11y_hashlib
    import unicodedata as _a11y_unicodedata

    _A11Y_PRIVACY_MASK_CHAR = u"\u25a0"
    _A11Y_PRIVACY_TEXT_MODES = ("all", "tokens")
    _A11Y_PRIVACY_MAX_NGRAM = 24
    _A11Y_PRIVACY_HASH_FILE_DEFAULT = "a11y_sensitive_tokens.txt"
    _A11Y_PRIVACY_TEXT_MODE = "all"
    _A11Y_PRIVACY_TOKEN_HASHES = set()
    _A11Y_PRIVACY_TEXT_CACHE = {}
    _A11Y_PRIVACY_HASH_FILE = ""

    def _a11y_privacy_digest(token):
        """把候选词归一化后算 SHA-256；返回小写十六进制。"""
        norm = _a11y_unicodedata.normalize("NFKC", token).casefold()
        return _a11y_hashlib.sha256(norm.encode("utf-8")).hexdigest()

    def _a11y_privacy_hex64(s):
        s = _a11y_u(s or u"").strip().lower()
        if len(s) != 64:
            return u""
        for ch in s:
            if ch not in u"0123456789abcdef":
                return u""
        return s

    def _a11y_privacy_load_token_hashes(path):
        """只读取 SHA-256 摘要；永远不读取、不保存、不打印任何关键词原文。"""
        hashes = set()
        try:
            if not path:
                path = _a11y_os.path.join(_a11y_basedir(), _A11Y_PRIVACY_HASH_FILE_DEFAULT)
            elif not _a11y_os.path.isabs(path):
                path = _a11y_os.path.join(_a11y_basedir(), path)
            if not _a11y_os.path.isfile(path):
                return hashes
            with codecs.open(path, "r", "utf-8-sig") as f:
                for line in f:
                    text = _a11y_u(line).strip()
                    if not text or text.startswith(u"#"):
                        continue
                    digest = _a11y_privacy_hex64(text)
                    if digest:
                        hashes.add(digest)
        except Exception as exc:
            _a11y_error("privacy.text.hashes", exc)
        return hashes

    def _a11y_privacy_init_text():
        """读取文字打码配置；任何缺失/非法值都回落到最严格的‘全部打码’。"""
        global _A11Y_PRIVACY_TEXT_MODE, _A11Y_PRIVACY_TOKEN_HASHES, _A11Y_PRIVACY_HASH_FILE
        mode = "all"
        path = ""
        try:
            cfg = _a11y_load_config()
            raw_mode = cfg.get("privacy_text_mode") if hasattr(cfg, "get") else None
            if isinstance(raw_mode, _A11Y_TEXT):
                raw_mode = raw_mode.strip().lower()
                if raw_mode in _A11Y_PRIVACY_TEXT_MODES:
                    mode = raw_mode
            raw_path = cfg.get("privacy_token_hash_file") if hasattr(cfg, "get") else None
            if isinstance(raw_path, _A11Y_TEXT) and raw_path.strip():
                path = raw_path.strip()
        except Exception as exc:
            _a11y_error("privacy.text.config", exc)
        _A11Y_PRIVACY_TEXT_MODE = mode
        _A11Y_PRIVACY_HASH_FILE = path
        _A11Y_PRIVACY_TOKEN_HASHES = set()
        if mode == "tokens":
            _A11Y_PRIVACY_TOKEN_HASHES = _a11y_privacy_load_token_hashes(path)
            if not _A11Y_PRIVACY_TOKEN_HASHES:
                _a11y_log("隐私文字", u"tokens 模式的黑名单为空，按全部打码处理（fail-closed）")
        _a11y_log("隐私文字", u"mode=%s hashes=%d" % (mode, len(_A11Y_PRIVACY_TOKEN_HASHES)))

    def _a11y_privacy_is_cjk(ch):
        cp = ord(ch)
        return (
            0x3040 <= cp <= 0x30FF or      # 平假名 / 片假名
            0x3400 <= cp <= 0x4DBF or      # CJK 扩展 A
            0x4E00 <= cp <= 0x9FFF or      # CJK 基本区
            0xAC00 <= cp <= 0xD7AF or      # 韩文音节
            0xF900 <= cp <= 0xFAFF or      # CJK 兼容表意
            0x20000 <= cp <= 0x2FA1F       # CJK 扩展 B..F / 兼容补充
        )

    def _a11y_privacy_mask_all(text):
        ch = _A11Y_PRIVACY_MASK_CHAR
        return u"".join((c if c.isspace() else ch) for c in text)

    def _a11y_privacy_mask_tokens(text):
        """按词/候选切分后查哈希黑名单；只遮命中的 token，空白和标点保持原样。"""
        masks = [False] * len(text)
        hashes = _A11Y_PRIVACY_TOKEN_HASHES
        n = len(text)
        i = 0
        while i < n:
            c = text[i]
            if _a11y_privacy_is_cjk(c):
                j = i
                while j < n and _a11y_privacy_is_cjk(text[j]):
                    j += 1
                run = text[i:j]
                rn = len(run)
                for start in range(rn):
                    upto = min(rn - start, _A11Y_PRIVACY_MAX_NGRAM)
                    for length in range(1, upto + 1):
                        if _a11y_privacy_digest(run[start:start + length]) in hashes:
                            for k in range(start, start + length):
                                masks[i + k] = True
                i = j
                continue
            if c.isalnum() or c == u"_":
                j = i + 1
                while j < n:
                    d = text[j]
                    if _a11y_privacy_is_cjk(d) or not (d.isalnum() or d == u"_"):
                        break
                    j += 1
                if _a11y_privacy_digest(text[i:j]) in hashes:
                    for k in range(i, j):
                        masks[k] = True
                i = j
                continue
            i += 1
        if not any(masks):
            return text
        ch = _A11Y_PRIVACY_MASK_CHAR
        return u"".join((ch if masks[k] else text[k]) for k in range(n))

    def _a11y_privacy_mask_text(text):
        """对一段显示文字打码；仅在三项条件同时满足时生效：privacy_on、模式、词表。"""
        try:
            s = _a11y_u(text)
            if not s:
                return s
            if not bool(getattr(A11yHost, "privacy_on", False)):
                return s
            if _A11Y_PRIVACY_TEXT_MODE == "tokens" and _A11Y_PRIVACY_TOKEN_HASHES:
                hit = _A11Y_PRIVACY_TEXT_CACHE.get(s)
                if hit is None:
                    hit = _a11y_privacy_mask_tokens(s)
                    if len(_A11Y_PRIVACY_TEXT_CACHE) >= 4096:
                        _A11Y_PRIVACY_TEXT_CACHE.clear()
                    _A11Y_PRIVACY_TEXT_CACHE[s] = hit
                return hit
            return _a11y_privacy_mask_all(s)
        except Exception as exc:
            _a11y_error("privacy.text.mask", exc)
            return _a11y_u(text)

    try:
        _A11Y_ORIG_REPLACE_TEXT = renpy.config.replace_text
    except Exception:
        _A11Y_ORIG_REPLACE_TEXT = None

    def _a11y_privacy_replace_text(text):
        """挂到 config.replace_text：只返回遮盖后的显示串，原文仍保留给朗读/历史。"""
        out = text
        try:
            if _A11Y_ORIG_REPLACE_TEXT is not None:
                got = _A11Y_ORIG_REPLACE_TEXT(text)
                if got is not None:
                    out = got
        except Exception as exc:
            _a11y_error("privacy.text.orig_replace", exc)
        try:
            return _a11y_privacy_mask_text(out)
        except Exception:
            return out

    renpy.config.replace_text = _a11y_privacy_replace_text
    _a11y_privacy_init_text()
