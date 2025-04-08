from decimal import Decimal
from typing import List
from typing import Optional
from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy import BigInteger, Column, ForeignKey, Numeric
from sqlalchemy import String
from sqlalchemy import UniqueConstraint
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column



from entities import Base


class Prices( Base ):
        __tablename__ = "prices"
        __table_args__ = (
                UniqueConstraint( 'symbol', 'exchange', 'timeframe', 'timestamp', name='uix_symbol_exchange_timeframe_timestamp' ),
        )

        id: Mapped[int] = mapped_column( primary_key = True )

        #       symbol
        symbol: Mapped[str]= mapped_column(String(16))
        exchange: Mapped[str] = mapped_column(String(16))

        #       1d, 4h, 1h, 30m, 15m, 5m, 1m
        timeframe: Mapped[str] = mapped_column(String(16))

        #       timestamp
        timestamp: Mapped[int] = mapped_column(BigInteger)

        #       10 位数字，小数点后保留 2 位
        open: Mapped[Decimal] = mapped_column(Numeric(10, 2))
        high: Mapped[Decimal] = mapped_column(Numeric(10, 2))
        low: Mapped[Decimal] = mapped_column(Numeric(10, 2))
        close: Mapped[Decimal] = mapped_column(Numeric(10, 2))
        volume: Mapped[Decimal] = mapped_column(Numeric(10, 2))

        created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
        updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

        def __repr__(self) -> str:
                return (
                        f"Prices("
                        f"id={self.id!r}, "
                        f"symbol={self.symbol!r}, "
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
