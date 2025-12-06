from __future__ import annotations

import argparse
import logging
from typing import Any
import sys
import json

# Configure logging
def setup_logging(level: str = None):
    logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
    )
    logger = logging.getLogger(__name__)    
    

def safe_load_json(x: Any):
    try:
        return json.loads(x)
    except Exception as e:
        logger.error({str(e)})
        return False