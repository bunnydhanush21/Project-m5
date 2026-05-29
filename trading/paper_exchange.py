import logging
from trading.exchange_api import BravoExchange

logger = logging.getLogger("PaperExchange")

class PaperExchange(BravoExchange):
    def __init__(self):
        super().__init__()
