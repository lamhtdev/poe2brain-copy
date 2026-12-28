# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 lifan-builds. poe2brain; Section 7 attribution terms in ATTRIBUTION.md.
from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from poe2brain.cli import app
from poe2brain.config import GameRealm, get_preferred_language, set_game_realm
from poe2brain.mcp import common, core_tools, knowledge_tools


def test_mcp_lang_defaults_none_and_cn_auto_zh_cn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("POE2BRAIN_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.delenv("POE2BRAIN_LANG", raising=False)
    assert get_preferred_language() == "en"

    init_cn = knowledge_tools.poe2_init(GameRealm.CN)
    assert init_cn == {"game_realm": "cn", "language": "zh-CN"}
    assert get_preferred_language() == "zh-CN"

    init_tw = knowledge_tools.poe2_init(GameRealm.CN, lang="zh-TW")
    assert init_tw == {"game_realm": "cn", "language": "zh-TW"}
    assert get_preferred_language() == "zh-TW"

    monkeypatch.setenv("POE2BRAIN_LANG", "en")
    assert get_preferred_language() == "en"

    monkeypatch.delenv("POE2BRAIN_LANG", raising=False)
    knowledge_tools.poe2_init(GameRealm.CN, lang="zh-CN")
    localized = common._safe_tool_call(
        lambda: {"ascendancy_name": "Deadeye", "main_skill": "Spark"}
    )
    assert localized["names_zh"]["ascendancy"]["Deadeye"] == "锐眼"
    assert localized["names_zh"]["skill"]["Spark"] == "电球"


def test_runtime_notices_mcp_and_cli_json(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir(parents=True)
    monkeypatch.setenv("POE2BRAIN_CACHE_DIR", str(cache_dir))
    monkeypatch.delenv("POE2BRAIN_LANG", raising=False)

    runner = CliRunner()

    mech_mcp = knowledge_tools.poe2_explain_mechanic("block")
    assert "_runtime_notices" in mech_mcp
    assert any(n["code"] == "game_realm_unset" for n in mech_mcp["_runtime_notices"])

    mech_cli = runner.invoke(app, ["wiki", "mechanic", "block", "--json"])
    assert mech_cli.exit_code == 0, mech_cli.output
    mech_cli_json = json.loads(mech_cli.stdout)
    assert any(n["code"] == "game_realm_unset" for n in mech_cli_json["_runtime_notices"])

    assert "_runtime_notices" not in core_tools.poe2_status()
    ver_cli = runner.invoke(app, ["version", "--json"])
    assert ver_cli.exit_code == 0
    assert "_runtime_notices" not in json.loads(ver_cli.stdout)

    init_res = knowledge_tools.poe2_init(GameRealm.INTERNATIONAL)
    assert "_runtime_notices" not in init_res
    clean_mcp = knowledge_tools.poe2_explain_mechanic("block")
    assert "_runtime_notices" not in clean_mcp
    clean_cli = runner.invoke(app, ["wiki", "mechanic", "block", "--json"])
    assert clean_cli.exit_code == 0
    assert "_runtime_notices" not in json.loads(clean_cli.stdout)

    set_game_realm(GameRealm.INTERNATIONAL)
    (cache_dir / "update_check.json").write_text(
        json.dumps(
            {
                "checked_ts": 9_999_999_999.0,
                "checked_at": "2026-12-01T00:00:00Z",
                "latest_version": "1.1.0",
                "latest_poe2_patch": "1.1.0",
                "live_poe2_patch": "1.1.0",
            }
        ),
        encoding="utf-8",
    )
    stale_mcp = knowledge_tools.poe2_explain_mechanic("block")
    notices = stale_mcp.get("_runtime_notices") or []
    patch_notice = next(n for n in notices if n["code"] == "patch_outdated")
    assert patch_notice["live_patch"] == "1.1.0"
    assert patch_notice["upgrade_command"]
    assert patch_notice["mcp_reload_hint"]

    stale_cli = runner.invoke(app, ["wiki", "mechanic", "block", "--json"])
    assert stale_cli.exit_code == 0
    cli_notices = json.loads(stale_cli.stdout).get("_runtime_notices") or []
    assert any(n["code"] == "patch_outdated" for n in cli_notices)
    assert "_runtime_notices" not in core_tools.poe2_status()
