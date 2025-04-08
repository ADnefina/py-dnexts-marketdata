# user_service.py
from typing import List, Optional

from sqlalchemy import select
from database import getSession
from entities import Prices
from models import PriceItem


class PriceService:
    def __init__(self):
        self.session = getSession()

    #   add price
    def addPrice( self, price: PriceItem ) -> bool:

        #   check if the item already exists
        existedItem = self.getPriceItem( price.symbol, price.exchange, price.timeframe, price.timestamp )
        if existedItem is not None:
            return False

        #   获取数据库会话
        session = getSession()

        #    创建新价格对象
        newPrice = Prices()
        newPrice.symbol = price.symbol
        newPrice.exchange = price.exchange
        newPrice.timeframe = price.timeframe
        newPrice.timestamp = price.timestamp
        newPrice.open = price.open
        newPrice.high = price.high
        newPrice.low = price.low
        newPrice.close = price.close
        newPrice.volume = price.volume

        #   添加到数据库会话
        session.add(newPrice)
        session.commit()

        #   关闭会话
        session.close()

        return True


    #   get price item
    def getPriceItem(
        self,
        symbol: str,
        exchange: str,
        timeframe: str,
        timestamp : int
    ) -> Optional[ Prices ] :

        #   获取数据库会话
        session = getSession()

        #
        stmt = (
            select( Prices )
            .where(
                Prices.symbol == symbol,
                Prices.exchange == exchange,
                Prices.timeframe == timeframe,
                Prices.timestamp == timestamp
            )
            .order_by( Prices.timestamp.desc() )
            .limit( 1 )
        )

        result = session.execute( stmt ).scalars().first()

        #   关闭会话
        session.close()

        #   返回查询结果
        return result
        

    #
    #   get price list
    #   @param symbol 交易对
    #   @param exchange 交易所
    #
    def getPriceList(
        self,
        symbol: str,
        exchange: str,
        timeframe: str,
        page: int = 1,
        pageSize: int = 100
    ) -> List[Prices]:
        
        offset = (page - 1) * pageSize

        #   获取数据库会话
        session = getSession()

        #   构造查询语句
        stmt = (
            select(Prices)
            .where(
                Prices.symbol == symbol,
                Prices.exchange == exchange,
                Prices.timeframe == timeframe
            )
            .order_by( Prices.timestamp.desc() )    # 可以根据需求改成升序
            .offset(offset)
            .limit(pageSize)
        )

        #   执行查询语句
        result = session.execute( stmt ).scalars().all()

        #   关闭会话
        session.close()

        #   返回查询结果
        return result


    #
    def getLatestPrice(
        self,
        symbol: str,
        exchange: str,
        timeframe: str
    ) -> Optional[ Prices ]:

        #   获取数据库会话
        session = getSession()

        #
        stmt = (
            select( Prices )
            .where(
                Prices.symbol == symbol,
                Prices.exchange == exchange,
                Prices.timeframe == timeframe
            )
            .order_by( Prices.timestamp.desc() )
            .limit( 1 )
        )

        result = session.execute( stmt ).scalars().first()

        #   关闭会话
        session.close()

        #   返回查询结果
        return result
