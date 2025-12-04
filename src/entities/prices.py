from decimal import Decimal
from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy import BigInteger, Numeric
from sqlalchemy import String
from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from entities.base import Base
from entities.commons.registry import mapper_registry


@mapper_registry.mapped_as_dataclass
class Prices:
    __tablename__ = "prices"
    __table_args__ = (
        UniqueConstraint(
            "pair",
            "exchange",
            "timeframe",
            "timestamp",
            name="uix_pair_exchange_timeframe_timestamp",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    #       pair
    pair: Mapped[str] = mapped_column(String(16))
    exchange: Mapped[str] = mapped_column(String(16))

    #       1d, 4h, 1h, 30m, 15m, 5m, 1m
    timeframe: Mapped[str] = mapped_column(String(16))

    #       timestamp
    timestamp: Mapped[int] = mapped_column(BigInteger)
    open_timestamp: Mapped[int] = mapped_column(BigInteger)
    close_timestamp: Mapped[int] = mapped_column(BigInteger)
    open_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    close_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    #       10 位数字，小数点后保留 2 位
    open: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    high: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    low: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    close: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    volume: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    #
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        default=func.now(),
        init=False,  # 🥚 不放到 dataclass __init__ 参数里，配合 @mapper_registry.mapped_as_dataclass
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
        default=func.now(),
        init=False,  # 🥚 不放到 dataclass __init__ 参数里，配合 @mapper_registry.mapped_as_dataclass
    )

    def __repr__(self) -> str:
        return (
            f"Prices("
            f"id={self.id!r}, "
            f"pair={self.pair!r}, "
            f"exchange={self.exchange!r}, "
            f"timeframe={self.timeframe!r}, "
            f"timestamp={self.timestamp!r}, "
            f"open={self.open!r}, "
            f"high={self.high!r}, "
            f"low={self.low!r}, "
            f"close={self.close!r}, "
            f"volume={self.volume!r}, "
            f")"
        )
