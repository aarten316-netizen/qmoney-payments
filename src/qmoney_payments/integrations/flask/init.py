"""
Flask integration for QMoney Payments
"""

from .app import QMoneyExtension, create_qmoney_blueprint

__all__ = [
    'QMoneyExtension',
    'create_qmoney_blueprint',
]

__version__ = '1.0.0'