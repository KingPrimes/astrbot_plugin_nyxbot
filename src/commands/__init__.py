"""Command registration hub / 指令注册中心

Importing this module triggers all command module imports, which in turn
registers their handlers via the patched decorators in registry.py.

导入此模块会触发所有指令模块的导入，进而通过 registry.py 中
修补过的装饰器注册各自的 Handler。
"""
from __future__ import annotations


def register_all() -> None:
    """Import all command modules to trigger handler registration.

    导入所有指令模块以触发 Handler 注册。
    """
    # 每个指令文件在此导入一次即可完成注册
    from . import (
        wf_alerts,  # noqa: F401
        wf_arbitration,  # noqa: F401
        wf_calendar_seasons,  # noqa: F401
        wf_conquest,  # noqa: F401
        wf_cycle,  # noqa: F401
        wf_daily_deals,  # noqa: F401
        wf_descent,  # noqa: F401
        wf_duviri,  # noqa: F401
        wf_fissures,  # noqa: F401
        wf_help,  # noqa: F401
        wf_invasions,  # noqa: F401
        wf_lite_sortie,  # noqa: F401
        wf_market_dump,  # noqa: F401
        wf_market_lich_sister,  # noqa: F401
        wf_market_orders,  # noqa: F401
        wf_market_riven,  # noqa: F401
        wf_prime_vault_trader,  # noqa: F401
        wf_relics,  # noqa: F401
        wf_riven_analyse,  # noqa: F401
        wf_riven_market,  # noqa: F401
        wf_season_info,  # noqa: F401
        wf_sorties,  # noqa: F401
        wf_steel_path,  # noqa: F401
        wf_syndicate,  # noqa: F401
        wf_void_trader,  # noqa: F401
        wf_weekly_vault_bonus,  # noqa: F401
        wf_whisper,  # noqa: F401
    )


# 模块导入时自动注册所有指令
register_all()
