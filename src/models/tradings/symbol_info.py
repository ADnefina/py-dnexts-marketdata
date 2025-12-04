from dataclasses import dataclass


@dataclass
class SymbolInfo:

    price_precision: int
    quantity_precision: int

    lot_size_max_qty: float  #   最大可下单数量
    lot_size_min_qty: float  # 最小可下单数量
    lot_size_step_size: float  #   数量增减步长（必须是 stepSize 的整数倍）


def is_valid_symbol_info(obj) -> bool:
    if not isinstance(obj, SymbolInfo):
        return False
    if not isinstance(obj.price_precision, int):
        return False
    if not isinstance(obj.quantity_precision, int):
        return False
    if not isinstance(obj.lot_size_max_qty, (float, int)):
        return False
    if not isinstance(obj.lot_size_min_qty, (float, int)):
        return False
    if not isinstance(obj.lot_size_step_size, (float, int)):
        return False

    return True
