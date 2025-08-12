from enum import Enum

class SubscriptionStatus(str,Enum):
    active="active"
    cancelled="cancelled"
    expired="expired"