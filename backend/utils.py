import re
from typing import Dict, Optional

def price_extractor(message: str) -> Dict[str, Optional[int]]:
    """
    Extract min_price and max_price from natural language message.
    Handles: "k" multiplier, "hazar/ہزار" = 1000, plain numbers.
    Examples:
    - "50k mein best phone" → max_price = 50000
    - "under 10000" → max_price = 10000
    - "15 hazar ka shirt" → max_price = 15000
    - "budget 5000 se 20000" → min_price=5000, max_price=20000
    """
    min_price = None
    max_price = None

    # Patterns for prices
    patterns = [
        # "under X", "below X", "X se kam"
        (r'(?:under|below|کم|se kam)\s*(\d+(?:\.\d+)?)\s*(k|ہزار|hazar)?', 'max'),
        # "X mein", "X ka", "X wala"
        (r'(\d+(?:\.\d+)?)\s*(k|ہزار|hazar)?\s*(?:mein|ka|wala|کا|میں)', 'max'),
        # "budget X to Y", "X se Y"
        (r'(?:budget|بجٹ)?\s*(\d+(?:\.\d+)?)\s*(k|ہزار|hazar)?\s*(?:to|se|سے|تا)\s*(\d+(?:\.\d+)?)\s*(k|ہزار|hazar)?', 'range'),
        # "up to X"
        (r'(?:up to|upto|تک)\s*(\d+(?:\.\d+)?)\s*(k|ہزار|hazar)?', 'max'),
        # "from X"
        (r'(?:from|سے)\s*(\d+(?:\.\d+)?)\s*(k|ہزار|hazar)?', 'min'),
    ]

    for pattern, price_type in patterns:
        matches = re.findall(pattern, message, re.IGNORECASE)
        for match in matches:
            if price_type == 'range':
                min_val = _parse_price_value(match[0], match[1])
                max_val = _parse_price_value(match[3], match[4])
                if min_val and max_val:
                    min_price = min_price or min_val
                    max_price = max_price or max_val
            elif price_type == 'max':
                val = _parse_price_value(match[0], match[1] if len(match) > 1 else '')
                if val:
                    max_price = max_price or val
            elif price_type == 'min':
                val = _parse_price_value(match[0], match[1] if len(match) > 1 else '')
                if val:
                    min_price = min_price or val

    return {"min_price": min_price, "max_price": max_price}

def _parse_price_value(num_str: str, multiplier: str) -> Optional[int]:
    try:
        num = float(num_str)
        if multiplier.lower() in ['k']:
            num *= 1000
        elif multiplier.lower() in ['ہزار', 'hazar']:
            num *= 1000
        return int(num)
    except ValueError:
        return None