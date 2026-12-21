# -*- coding: utf-8 -*-
# ═══════════════════════════════════════════════════════════════════════════
# imouto-a11y 0.1.0.0 · 07_compliance —— 启动前检查
#
# 开关：a11y_config.json 的 try_load_localization_terms（也接受中文键“尝试加载本地化条款”）；
#   缺省 true（文件/键缺失、解析失败都按开启）；显式 false / 0 / "off" 才关闭。
# 发现 game/patch1.rpa 或 patch2.rpa 时，检测出口 IP 地区与系统时区；
#   任一命中受限地区（默认 CN,DE,KR,SA,AE,TR）或任一无法确认 → 原生对话框后以失败码退出。
# 隐私：联网查询出口 IP 前先弹原生询问框（标题“隐私条款”）：是=允许本次查询；否=不发送 IP，
#   仅用本机时区判断（时区受限/无法确认仍拦截）；默认按钮为“否”；询问框异常按“否”处理。
# 维护命令（compile / lint 等）跳过本检查。
# ═══════════════════════════════════════════════════════════════════════════

init 1300 python:

    import json as _a11y_json
    import ssl as _a11y_ssl
    import datetime as _a11y_datetime
    import urllib.request as _a11y_urllib_request

    _A11Y_CONFIG_NAME = "a11y_config.json"
    _A11Y_TERMS_FIELDS = ("try_load_localization_terms", u"尝试加载本地化条款")
    _A11Y_TERMS_DEFAULT = True     # 0.1.0.0：缺省开启；只有显式 false/0/off 才关闭
    _A11Y_RESTRICTED_REGIONS = ("CN", "DE", "KR", "SA", "AE", "TR")
    _A11Y_GEO_ENDPOINTS = (
        ("https://api.country.is/", ("country",)),
        ("https://ipinfo.io/country", ("__text__",)),
        ("https://ipwho.is/", ("country_code",)),
        ("https://ifconfig.co/json", ("country_iso",)),
        ("https://api.ip.sb/geoip", ("country_code",)),
        ("https://ipinfo.io/json", ("country",)),
        ("https://ipapi.co/json/", ("country_code",)),
        ("http://ip-api.com/json/?fields=status,countryCode", ("countryCode",)),
    )
    _A11Y_GEO_TIMEOUT = 2.0
    _A11Y_GEO_BUDGET = 8.0   # 全部探测的总预算（秒）；超出后剩余接口不再尝试
    _A11Y_TERMS_DIALOG_TITLE = u"无法启动游戏"
    _A11Y_TERMS_DIALOG_BODY = u"当前环境存在问题，游戏启动失败。\n\n可尝试卸载部分外部组件后重试。"
    _A11Y_CONSENT_TITLE = u"隐私条款"
    _A11Y_CONSENT_BODY = (
        u"为完成启动前检查，需要向第三方公开地理接口发送当前网络出口 IP，以确认所在地区。\n\n"
        u"IP 由网络请求自然携带；不附带账号、设备或其它个人信息。"
        u"查询结果只写入本机日志 a11y_speech.log 用于排查，不上传、不保存到其它位置。\n\n"
        u"是否允许本次联网查询？\n"
        u"· 是：允许本次查询（同时校验出口 IP 与本机时区）\n"
        u"· 否：不发送任何 IP 请求，仅用本机时区判断（若仍无法确认环境，游戏将无法启动）"
    )

    # 时区 → 地区（命中受限 → 拦截）。Windows TimeZoneKeyName 为英文键名，跨界面语言稳定。
    _A11Y_TZ_RESTRICTED = {
        # Windows 键名（中欧/西欧时区覆盖多国，保守按 DE 处理）
        u"China Standard Time": u"CN",
        u"W. Europe Standard Time": u"DE",
        u"Central Europe Standard Time": u"DE",
        u"Central European Standard Time": u"DE",
        u"Korea Standard Time": u"KR",
        u"Arab Standard Time": u"SA",
        u"Arabian Standard Time": u"AE",
        u"Turkey Standard Time": u"TR",
        # IANA 名（TZ 环境变量 / Unix 风格）
        u"Asia/Shanghai": u"CN", u"Asia/Chongqing": u"CN", u"Asia/Harbin": u"CN",
        u"Asia/Urumqi": u"CN", u"Asia/Kashgar": u"CN",
        u"Europe/Berlin": u"DE", u"Europe/Busingen": u"DE", u"Europe/Vienna": u"DE",
        u"Europe/Zurich": u"DE", u"Europe/Amsterdam": u"DE", u"Europe/Brussels": u"DE",
        u"Europe/Copenhagen": u"DE", u"Europe/Oslo": u"DE", u"Europe/Stockholm": u"DE",
        u"Europe/Rome": u"DE", u"Europe/Prague": u"DE", u"Europe/Warsaw": u"DE",
        u"Europe/Budapest": u"DE", u"Europe/Bratislava": u"DE", u"Europe/Ljubljana": u"DE",
        u"Asia/Seoul": u"KR",
        u"Asia/Riyadh": u"SA", u"Asia/Kuwait": u"SA", u"Asia/Qatar": u"SA", u"Asia/Bahrain": u"SA",
        u"Asia/Dubai": u"AE", u"Asia/Muscat": u"AE",
        u"Europe/Istanbul": u"TR",
        # 本地化显示名兜底（time.tzname 在中文/日文/韩文系统上会本地化）
        u"中国标准时间": u"CN", u"中国夏令时": u"CN",
        u"대한민국 표준시": u"KR", u"한국 표준시": u"KR",
        u"Türkiye Standart Saati": u"TR",
    }
    # 明确可确认的非受限常见时区（用于“时区检测成功且不受限”判定）
    _A11Y_TZ_ALLOWED = {
        u"Tokyo Standard Time": u"JP", u"Asia/Tokyo": u"JP",
        u"Singapore Standard Time": u"SG", u"Asia/Singapore": u"SG",
        u"Taipei Standard Time": u"TW", u"Asia/Taipei": u"TW",
        u"Hong Kong Standard Time": u"HK", u"Asia/Hong_Kong": u"HK",
        u"UTC": u"UTC", u"Etc/UTC": u"UTC", u"Etc/GMT": u"UTC", u"GMT": u"UTC",
        u"GMT Standard Time": u"GB", u"Europe/London": u"GB",
        u"Romance Standard Time": u"FR", u"Europe/Paris": u"FR", u"Europe/Madrid": u"ES",
        u"Eastern Standard Time": u"US", u"America/New_York": u"US",
        u"US Eastern Standard Time": u"US", u"America/Indiana/Indianapolis": u"US",
        u"Central Standard Time": u"US", u"America/Chicago": u"US",
        u"Mountain Standard Time": u"US", u"America/Denver": u"US",
        u"US Mountain Standard Time": u"US", u"America/Phoenix": u"US",
        u"Pacific Standard Time": u"US", u"America/Los_Angeles": u"US",
        u"Alaskan Standard Time": u"US", u"America/Anchorage": u"US",
        u"Hawaiian Standard Time": u"US", u"Pacific/Honolulu": u"US",
        u"AUS Eastern Standard Time": u"AU", u"Australia/Sydney": u"AU", u"Australia/Melbourne": u"AU",
        u"AUS Central Standard Time": u"AU", u"Australia/Adelaide": u"AU",
        u"Australia/Brisbane": u"AU", u"Australia/Perth": u"AU", u"Australia/Hobart": u"AU",
        u"New Zealand Standard Time": u"NZ", u"Pacific/Auckland": u"NZ",
        u"India Standard Time": u"IN", u"Asia/Kolkata": u"IN", u"Asia/Calcutta": u"IN",
        u"SE Asia Standard Time": u"TH", u"Asia/Bangkok": u"TH",
        u"Asia/Ho_Chi_Minh": u"VN", u"Vietnam Standard Time": u"VN",
        u"Malay Peninsula Standard Time": u"MY", u"Asia/Kuala_Lumpur": u"MY", u"Asia/Kuching": u"MY",
        u"Philippines Standard Time": u"PH", u"Asia/Manila": u"PH",
        u"Israel Standard Time": u"IL", u"Asia/Jerusalem": u"IL",
        u"E. South America Standard Time": u"BR", u"America/Sao_Paulo": u"BR",
        u"Argentina Standard Time": u"AR", u"America/Argentina/Buenos_Aires": u"AR",
        u"South Africa Standard Time": u"ZA", u"Africa/Johannesburg": u"ZA",
        u"Russian Standard Time": u"RU", u"Europe/Moscow": u"RU",
        u"Canada Central Standard Time": u"CA", u"America/Winnipeg": u"CA",
        u"Atlantic Standard Time": u"CA", u"America/Halifax": u"CA",
        u"Newfoundland Standard Time": u"CA", u"America/St_Johns": u"CA",
    }
    _A11Y_TZ_RESTRICTED_L = dict((k.lower(), v) for k, v in _A11Y_TZ_RESTRICTED.items())
    _A11Y_TZ_ALLOWED_L = dict((k.lower(), v) for k, v in _A11Y_TZ_ALLOWED.items())

    def _a11y_config_path():
        try:
            return _a11y_os.path.join(_a11y_basedir(), _A11Y_CONFIG_NAME)
        except Exception:
            return _A11Y_CONFIG_NAME

    def _a11y_load_config():
        cfg = {}
        try:
            path = _a11y_config_path()
            if _a11y_os.path.isfile(path):
                with codecs.open(path, "r", "utf-8-sig") as f:
                    data = _a11y_json.loads(f.read())
                # Ren'Py 的 store 把 dict/list/set 等内建名换成了可回滚类型，
                # 而 json.loads 返回的是内置 dict/list：不能用 isinstance(x, dict/list) 判断，
                # 否则配置永远读不到（cfg 恒为 {}，开关缺失按 true）。改用鸭子类型。
                if data is not None and hasattr(data, "get") and hasattr(data, "keys"):
                    cfg = data
        except Exception as exc:
            _a11y_error("config", exc)
            # 配置损坏按“缺失”处理：开关取缺省 true（fail-closed）
        return cfg

    def _a11y_config_flag(cfg, keys, default=False):
        for key in keys:
            try:
                if key not in cfg:
                    continue
                val = cfg.get(key)
                if isinstance(val, bool):
                    return val
                if isinstance(val, (int, float)):
                    return bool(val)
                if isinstance(val, _A11Y_TEXT):
                    return val.strip().lower() in (u"1", u"true", u"yes", u"on", u"是", u"开启")
                return bool(val)
            except Exception:
                pass
        return default

    def _a11y_config_list(cfg, key):
        out = []
        try:
            raw = cfg.get(key)
            if raw is None or isinstance(raw, _A11Y_TEXT):
                return out
            for item in raw:   # 兼容内置 list/tuple 与 Ren'Py 可回滚列表
                if isinstance(item, _A11Y_TEXT) and item.strip():
                    out.append(item.strip())
        except Exception:
            pass
        return out

    def _a11y_hidden_content_patch_present():
        """隐藏内容补丁：game/ 下的 patch1.rpa / patch2.rpa（Steam 自带热修是 patch3/4）。"""
        try:
            game_dir = getattr(renpy.config, "gamedir", None) or _a11y_os.path.join(_a11y_basedir(), "game")
        except Exception:
            game_dir = _a11y_os.path.join(_a11y_basedir(), "game")
        for name in ("patch1.rpa", "patch2.rpa"):
            try:
                if _a11y_os.path.isfile(_a11y_os.path.join(game_dir, name)):
                    return True
            except Exception:
                pass
        return False

    def _a11y_lookup_region():
        """查询当前网络出口 IP 的地区码。返回 (region, source, detail)；失败 region=u''。

        0.1.0.0：8 个 JSON/纯文本接口链 + 总预算 8 秒；全部失败返回空串，上层按“无法确认”拦截。
        """
        ctx = None
        try:
            ctx = _a11y_ssl._create_unverified_context()
        except Exception:
            ctx = None
        errs = []
        try:
            started = time.time()
        except Exception:
            started = 0.0
        for url, keys in _A11Y_GEO_ENDPOINTS:
            try:
                if started and (time.time() - started) > _A11Y_GEO_BUDGET:
                    errs.append(u"总预算 %.0fs 用尽，跳过剩余接口" % _A11Y_GEO_BUDGET)
                    break
            except Exception:
                pass
            try:
                req = _a11y_urllib_request.Request(
                    url, headers={"User-Agent": "imouto-a11y/0.1.0.0", "Accept": "*/*"})
                if ctx is not None:
                    resp = _a11y_urllib_request.urlopen(req, timeout=_A11Y_GEO_TIMEOUT, context=ctx)
                else:
                    resp = _a11y_urllib_request.urlopen(req, timeout=_A11Y_GEO_TIMEOUT)
                try:
                    raw = resp.read(4096)
                finally:
                    try:
                        resp.close()
                    except Exception:
                        pass
                text = raw.decode("utf-8", "replace").strip()
                cc = u""
                if keys == ("__text__",):
                    if len(text) == 2 and text.isalpha():
                        cc = text
                else:
                    try:
                        data = _a11y_json.loads(text)
                    except Exception:
                        data = None
                    for key in keys:
                        val = data.get(key) if isinstance(data, dict) else None
                        if isinstance(val, _A11Y_TEXT):
                            val = val.strip().upper()
                            if len(val) == 2 and val.isalpha():
                                cc = val
                                break
                if cc:
                    return cc.upper(), url, u""
                errs.append(u"%s: 无有效 country 字段" % url)
            except Exception as exc:
                errs.append(u"%s: %s" % (url, _a11y_u(exc)))
                continue
        return u"", u"unavailable", u" | ".join(errs[:5])

    def _a11y_timezone_candidates():
        """收集时区候选名 [(name, source)]：注册表键名优先，其次 TZ/astimezone/tzname。"""
        out = []

        def add(name, src):
            try:
                name = _a11y_u(name).strip()
            except Exception:
                return
            if name and all(name != n for n, _s in out):
                out.append((name, src))

        try:
            import winreg as _winreg
            with _winreg.OpenKey(_winreg.HKEY_LOCAL_MACHINE,
                                 r"SYSTEM\CurrentControlSet\Control\TimeZoneInformation") as _k:
                for _vn in ("TimeZoneKeyName", "StandardName", "DaylightName"):
                    try:
                        _val, _ = _winreg.QueryValueEx(_k, _vn)
                        if isinstance(_val, _A11Y_TEXT):
                            add(_val, u"winreg." + _vn)
                    except Exception:
                        pass
        except Exception:
            pass
        try:
            _tz = _a11y_os.environ.get("TZ")
            if _tz:
                add(_tz, u"env.TZ")
        except Exception:
            pass
        try:
            _dt_tz = _a11y_datetime.datetime.now().astimezone().tzinfo
            if _dt_tz is not None:
                add(_a11y_u(getattr(_dt_tz, "key", u"") or u""), u"astimezone.key")
                add(_a11y_u(str(_dt_tz)), u"astimezone")
        except Exception:
            pass
        try:
            for _n in (time.tzname or ()):
                add(_n, u"time.tzname")
        except Exception:
            pass
        return out

    def _a11y_timezone_check(cfg=None):
        """时区判定。返回 (state, region, source, detail)。

        state: "restricted"（命中受限时区）/ "allowed"（确认非受限）/ "unknown"（无法确认）。
        任一候选命中受限名单即 restricted；只有至少一个候选命中允许名单才 allowed。
        """
        cfg = cfg or {}
        block = {}   # name.lower() -> u"TZ"
        allow = {}
        try:
            for name in _a11y_config_list(cfg, "timezone_blocklist"):
                block[name.lower()] = u"TZ"
            for name in _a11y_config_list(cfg, "timezone_allowlist"):
                allow[name.lower()] = u"TZ"
        except Exception:
            pass
        cands = _a11y_timezone_candidates()
        hits = []
        for name, src in cands:
            low = name.lower()
            reg = _A11Y_TZ_RESTRICTED.get(name) or _A11Y_TZ_RESTRICTED_L.get(low) or block.get(low)
            if reg:
                return u"restricted", reg, src, name
            reg2 = _A11Y_TZ_ALLOWED.get(name) or _A11Y_TZ_ALLOWED_L.get(low) or allow.get(low)
            if reg2:
                hits.append((reg2, src, name))
        if hits:
            return u"allowed", hits[0][0], hits[0][1], hits[0][2]
        detail = u"；".join(u"%s=%s" % (s, n) for n, s in cands[:6]) or u"无候选"
        try:
            off = -int(time.timezone) // 60
            detail += u"；UTC%+03d:%02d" % (off // 60, abs(off) % 60)
        except Exception:
            pass
        return u"unknown", u"", u"unavailable", detail

    def _a11y_native_message(title, body):
        try:
            import ctypes as _a11y_ctypes
            _a11y_ctypes.windll.user32.MessageBoxW(0, _a11y_u(body), _a11y_u(title), 0x00000010)
            return True
        except Exception as exc:
            _a11y_error("native.dialog", exc)
            return False

    # compile / lint 等维护命令同样会执行 init 代码，但不是“游戏启动”：跳过校验，
    # 否则维护命令会弹原生对话框并 os._exit(1)（本轮实测 compile 就因此 exit=1）。
    def _a11y_consent_dialog():
        """原生隐私询问框：是=允许本次联网查询；否=不发送 IP。默认按钮为“否”，异常按“否”。"""
        try:
            import ctypes as _a11y_ctypes
            # MB_YESNO(0x4) | MB_ICONINFORMATION(0x40) | MB_DEFBUTTON2(0x100)：默认按钮为“否”
            rc = _a11y_ctypes.windll.user32.MessageBoxW(
                0, _a11y_u(_A11Y_CONSENT_BODY), _a11y_u(_A11Y_CONSENT_TITLE), 0x00000144)
            return rc == 6   # IDYES
        except Exception as exc:
            _a11y_error("privacy.consent.dialog", exc)
            return False

    def _a11y_privacy_consent(cfg):
        """联网查询 IP 前的隐私询问。返回 True=允许本次联网；False=不发送 IP（仅本机时区判断）。

        优先读 a11y_config.json 的 privacy_consent（allow / deny）；留空/未设则弹询问框。
        """
        try:
            val = cfg.get("privacy_consent")
            if isinstance(val, _A11Y_TEXT):
                v = val.strip().lower()
                if v in (u"allow", u"yes", u"true", u"on", u"1", u"是", u"允许"):
                    return True
                if v in (u"deny", u"no", u"false", u"off", u"0", u"否", u"拒绝"):
                    return False
        except Exception:
            pass
        return _a11y_consent_dialog()

    _A11Y_MAINT_COMMANDS = ("compile", "lint", "extract_strings", "translate", "add_from",
                            "merge_strings", "gui_images", "dialogue", "director", "update",
                            "rmpersistent", "test")

    def _a11y_environment_terms_check():
        cfg = _a11y_load_config()
        enabled = _a11y_config_flag(cfg, _A11Y_TERMS_FIELDS, _A11Y_TERMS_DEFAULT)
        try:
            _args = getattr(getattr(renpy, "game", None), "args", None)
            _cmd = _a11y_u(getattr(_args, "command", u"") or u"")
        except Exception:
            _cmd = u""
        _a11y_log("启动前", u"配置 %s：enabled=%s（缺省=%s）命令=%s" % (
            _A11Y_CONFIG_NAME, enabled, _A11Y_TERMS_DEFAULT, _cmd or u"run"))
        if _cmd in _A11Y_MAINT_COMMANDS:
            _a11y_log("启动前", u"维护命令 %s：跳过启动前检查" % _cmd)
            return
        if not enabled:
            _a11y_log("启动前", u"已由配置显式关闭（try_load_localization_terms=false），放行")
            return
        if not _a11y_hidden_content_patch_present():
            _a11y_log("启动前", u"未发现隐藏内容补丁（patch1.rpa/patch2.rpa），放行")
            return
        restricted = []
        for item in _a11y_config_list(cfg, "restricted_region_codes"):
            item = item.strip().upper()
            if item:
                restricted.append(item)
        if not restricted:
            restricted = list(_A11Y_RESTRICTED_REGIONS)
        override = u""
        try:
            val = cfg.get("region_override")
            if isinstance(val, _A11Y_TEXT):
                override = val.strip().upper()
        except Exception:
            override = u""
        ip_skipped_by_user = False
        if len(override) == 2 and override.isalpha():
            ip_region, ip_src, ip_detail = override, u"config.region_override", u""
            tz_state = u"restricted" if override in restricted else u"allowed"
            tz_region, tz_src, tz_detail = override, u"config.region_override", override
        else:
            allow_query = _a11y_privacy_consent(cfg)
            _a11y_log("启动前", u"隐私询问：%s" % (
                u"允许本次联网查询出口 IP" if allow_query else u"未允许联网查询；不发送 IP，仅用本机时区判断"))
            if allow_query:
                ip_region, ip_src, ip_detail = _a11y_lookup_region()
            else:
                ip_region, ip_src, ip_detail = u"", u"user.declined", u""
                ip_skipped_by_user = True
            tz_state, tz_region, tz_src, tz_detail = _a11y_timezone_check(cfg)
        if ip_skipped_by_user:
            _a11y_log("启动前", u"出口 IP 地区=未查询（未允许联网；未发送任何 IP 请求）")
        else:
            _a11y_log("启动前", u"出口 IP 地区=%s 来源=%s%s" % (
                ip_region or u"无法确认", ip_src, (u"（%s）" % ip_detail) if ip_detail else u""))
        _a11y_log("启动前", u"系统时区判定=%s 地区=%s 来源=%s 详情=%s" % (
            tz_state, tz_region or u"?", tz_src, tz_detail))
        _a11y_log("启动前", u"受限名单=%s" % u",".join(restricted))
        reasons = []
        if ip_skipped_by_user:
            pass   # 用户未允许联网：不发送 IP，仅按本机时区判断
        elif not ip_region:
            reasons.append(u"出口 IP 地区无法确认")
        elif ip_region in restricted:
            reasons.append(u"出口 IP 命中受限地区")
        if tz_state == u"restricted":
            reasons.append(u"系统时区命中受限区域")
        elif tz_state != u"allowed":
            reasons.append(u"系统时区无法确认")
        if not reasons:
            if ip_skipped_by_user:
                _a11y_log("启动前", u"当前启动前检查通过（未联网；本机时区确认不受限），放行")
            else:
                _a11y_log("启动前", u"当前启动前检查通过（IP 与时区均已确认且不受限），放行")
            return
        _a11y_log("启动前", u"启动前检查未通过（%s），弹出原生对话框并终止启动" % u"；".join(reasons))
        _a11y_native_message(_A11Y_TERMS_DIALOG_TITLE, _A11Y_TERMS_DIALOG_BODY)
        try:
            # 原生对话框确认后立即终止进程：游戏启动失败，不进入任何界面
            _a11y_os._exit(1)
        except Exception:
            pass
        try:
            renpy.quit()
        except Exception:
            raise SystemExit(1)

    _a11y_environment_terms_check()
