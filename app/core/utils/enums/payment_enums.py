from enum import Enum

class PlanCode(str, Enum):
    MONTHLY = "MONTHLY"
    ANNUAL = "ANNUAL"
    LIFETIME = "LIFETIME"

class BillingType(str, Enum):
    RECURRING = "RECURRING"
    ONE_TIME = "ONE_TIME"

class BillingInterval(str, Enum):
    MONTH = "MONTH"
    YEAR = "YEAR"

class SubscriptionStatus(str, Enum):
    PENDING = "PENDING"          
    ACTIVE = "ACTIVE"            
    PAST_DUE = "PAST_DUE"        
    CANCELED = "CANCELED"        
    EXPIRED = "EXPIRED"          

class PaymentStatus(str, Enum):
    CREATED = "CREATED"          
    PENDING = "PENDING"          
    PROCESSING = "PROCESSING"    
    SUCCEEDED = "SUCCEEDED"      
    FAILED = "FAILED"            
    REFUNDED = "REFUNDED"        
    CANCELED = "CANCELED"        

class PaymentGateway(str, Enum):
    MEPS = "MEPS"
    STRIPE = "STRIPE"
    PAYPAL = "PAYPAL"
    NETWORK = "NETWORK"
