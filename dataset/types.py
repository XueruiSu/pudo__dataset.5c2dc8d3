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
        if sample is None:
            return self.string
    
        if isinstance(sample, TypeEngine):
            return sample
    
        if isinstance(sample, bool):
            return self.boolean
    
        if isinstance(sample, int):
            if abs(sample) > 2147483647:  # Max value for a 32-bit integer
                return self.bigint
            return self.integer
    
        if isinstance(sample, float):
            return self.float
    
        if isinstance(sample, datetime):
            return self.datetime
    
        if isinstance(sample, date):
            return self.date
    
        if isinstance(sample, (dict, list)):
            return self.json
    
        # Default to string for everything else
        return self.string