from datetime import datetime, date

from sqlalchemy import Integer, UnicodeText, Float, BigInteger
from sqlalchemy import String, Boolean, Date, DateTime, Unicode, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import TypeEngine, _Binary

MYSQL_LENGTH_TYPES = (String, _Binary)


class Types(object):
    """A holder class for easy access to SQLAlchemy type names."""

    integer = Integer
    string = Unicode
    text = UnicodeText
    float = Float
    bigint = BigInteger
    boolean = Boolean
    date = Date
    datetime = DateTime

    def __init__(self, is_postgres=None):
        self.json = JSONB if is_postgres else JSON

    def guess(self, sample):
        """Given a single sample, guess the column type for the field.

        If the sample is an instance of an SQLAlchemy type, the type will be
        used instead.
        """
        # If sample is already a SQLAlchemy type, return it
        if isinstance(sample, TypeEngine):
            return sample
    
        # Check for None - return string as default
        if sample is None:
            return self.string
    
        # Check bool before int (bool is subclass of int in Python)
        if isinstance(sample, bool):
            return self.boolean
    
        # Check for integer types
        if isinstance(sample, int):
            # Use bigint for very large integers
            if abs(sample) > 2147483647:  # Max value for 32-bit integer
                return self.bigint
            return self.integer
    
        # Check for float
        if isinstance(sample, float):
            return self.float
    
        # Check datetime before date (datetime is subclass of date)
        if isinstance(sample, datetime):
            return self.datetime
    
        if isinstance(sample, date):
            return self.date
    
        # Check for dict or list (JSON types)
        if isinstance(sample, (dict, list)):
            return self.json
    
        # Check for string
        if isinstance(sample, str):
            return self.string
    
        # Default to string for unknown types
        return self.string
