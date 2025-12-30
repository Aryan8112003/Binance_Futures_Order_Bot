"""
Binance Futures API client wrapper.
Handles authentication and API requests.
"""
import hmac
import hashlib
import time
import requests
from typing import Dict, Optional, Any
from urllib.parse import urlencode

from src.config import Config
from src.utils import logger, log_order_error


class BinanceFuturesClient:
    """Client for interacting with Binance Futures API."""
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """
        Initialize Binance Futures client.
        
        Args:
            api_key: Binance API key (defaults to Config.API_KEY)
            api_secret: Binance API secret (defaults to Config.API_SECRET)
        """
        self.api_key = api_key or Config.API_KEY
        self.api_secret = api_secret or Config.API_SECRET
        self.base_url = Config.get_base_url()
        
        if not self.api_key or not self.api_secret:
            raise ValueError("API key and secret must be provided")
        
        logger.info(f"Initialized Binance Futures client (Testnet: {Config.USE_TESTNET})")
    
    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """Generate HMAC SHA256 signature for authenticated requests."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with API key."""
        return {
            "X-MBX-APIKEY": self.api_key
        }
    
    def _request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None, 
                 signed: bool = False) -> Dict[str, Any]:
        """
        Make API request to Binance Futures.
        
        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint
            params: Request parameters
            signed: Whether to sign the request
            
        Returns:
            API response as dictionary
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}
        
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params['signature'] = self._generate_signature(params)
        
        try:
            if method == "GET":
                response = requests.get(url, params=params, headers=self._get_headers())
            elif method == "POST":
                response = requests.post(url, params=params, headers=self._get_headers())
            elif method == "DELETE":
                response = requests.delete(url, params=params, headers=self._get_headers())
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            error_msg = f"API request failed: {str(e)}"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    error_msg = f"{error_msg} - {error_detail}"
                except:
                    error_msg = f"{error_msg} - {e.response.text}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information."""
        return self._request("GET", "/fapi/v2/account", signed=True)
    
    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get exchange information.
        
        Args:
            symbol: Optional symbol to filter
            
        Returns:
            Exchange information
        """
        params = {}
        if symbol:
            params['symbol'] = symbol
        return self._request("GET", "/fapi/v1/exchangeInfo", params=params)
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get symbol-specific information.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Symbol information or None if not found
        """
        exchange_info = self.get_exchange_info()
        for s in exchange_info.get('symbols', []):
            if s['symbol'] == symbol.upper():
                return s
        return None
    
    def place_market_order(self, symbol: str, side: str, quantity: str, 
                          position_side: str = "BOTH") -> Dict[str, Any]:
        """
        Place a market order.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            quantity: Order quantity
            position_side: Position side (BOTH, LONG, SHORT)
            
        Returns:
            Order response
        """
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'MARKET',
            'quantity': str(quantity),
            'positionSide': position_side
        }
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
    
    def place_limit_order(self, symbol: str, side: str, quantity: str, price: str,
                         time_in_force: str = "GTC", position_side: str = "BOTH") -> Dict[str, Any]:
        """
        Place a limit order.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            quantity: Order quantity
            price: Limit price
            time_in_force: GTC, IOC, or FOK
            position_side: Position side (BOTH, LONG, SHORT)
            
        Returns:
            Order response
        """
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'LIMIT',
            'quantity': str(quantity),
            'price': str(price),
            'timeInForce': time_in_force,
            'positionSide': position_side
        }
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
    
    def place_stop_limit_order(self, symbol: str, side: str, quantity: str, price: str,
                               stop_price: str, time_in_force: str = "GTC",
                               position_side: str = "BOTH") -> Dict[str, Any]:
        """
        Place a stop-limit order.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            quantity: Order quantity
            price: Limit price
            stop_price: Stop price (trigger price)
            time_in_force: GTC, IOC, or FOK
            position_side: Position side (BOTH, LONG, SHORT)
            
        Returns:
            Order response
        """
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'STOP',
            'quantity': str(quantity),
            'price': str(price),
            'stopPrice': str(stop_price),
            'timeInForce': time_in_force,
            'positionSide': position_side
        }
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
    
    def place_oco_order(self, symbol: str, side: str, quantity: str, price: str,
                       stop_price: str, stop_limit_price: str, stop_limit_time_in_force: str = "GTC",
                       position_side: str = "BOTH") -> Dict[str, Any]:
        """
        Place an OCO (One-Cancels-the-Other) order.
        
        Args:
            symbol: Trading symbol
            side: BUY or SELL
            quantity: Order quantity
            price: Limit price (take profit)
            stop_price: Stop price
            stop_limit_price: Stop limit price
            stop_limit_time_in_force: Time in force for stop limit order
            position_side: Position side (BOTH, LONG, SHORT)
            
        Returns:
            OCO order response
        """
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'quantity': str(quantity),
            'price': str(price),
            'stopPrice': str(stop_price),
            'stopLimitPrice': str(stop_limit_price),
            'stopLimitTimeInForce': stop_limit_time_in_force,
            'positionSide': position_side
        }
        return self._request("POST", "/fapi/v1/order/oco", params=params, signed=True)
    
    def cancel_order(self, symbol: str, order_id: Optional[int] = None,
                    orig_client_order_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Cancel an order.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
            orig_client_order_id: Original client order ID
            
        Returns:
            Cancellation response
        """
        params = {'symbol': symbol.upper()}
        if order_id:
            params['orderId'] = order_id
        elif orig_client_order_id:
            params['origClientOrderId'] = orig_client_order_id
        else:
            raise ValueError("Either order_id or orig_client_order_id must be provided")
        
        return self._request("DELETE", "/fapi/v1/order", params=params, signed=True)
    
    def get_order_status(self, symbol: str, order_id: Optional[int] = None,
                        orig_client_order_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get order status.
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
            orig_client_order_id: Original client order ID
            
        Returns:
            Order status
        """
        params = {'symbol': symbol.upper()}
        if order_id:
            params['orderId'] = order_id
        elif orig_client_order_id:
            params['origClientOrderId'] = orig_client_order_id
        else:
            raise ValueError("Either order_id or orig_client_order_id must be provided")
        
        return self._request("GET", "/fapi/v1/order", params=params, signed=True)
    
    def get_current_price(self, symbol: str) -> str:
        """
        Get current market price for a symbol.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Current price as string
        """
        params = {'symbol': symbol.upper()}
        response = self._request("GET", "/fapi/v1/ticker/price", params=params)
        return response['price']

