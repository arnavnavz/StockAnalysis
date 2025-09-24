"""Time utilities for the stock prediction system."""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
import pytz
import warnings

warnings.filterwarnings("ignore", category=UserWarning)


def get_market_hours(date: pd.Timestamp = None, timezone: str = 'US/Eastern') -> Tuple[datetime, datetime]:
    """
    Get market hours for a given date.
    
    Args:
        date: Date to get market hours for (default: today)
        timezone: Timezone for market hours
        
    Returns:
        Tuple of (market_open, market_close)
    """
    if date is None:
        date = pd.Timestamp.now(tz=timezone)
    else:
        date = pd.Timestamp(date).tz_localize(timezone)
    
    # Market hours: 9:30 AM - 4:00 PM ET
    market_open = date.replace(hour=9, minute=30, second=0, microsecond=0)
    market_close = date.replace(hour=16, minute=0, second=0, microsecond=0)
    
    return market_open, market_close


def is_market_open(date: pd.Timestamp = None, timezone: str = 'US/Eastern') -> bool:
    """
    Check if market is currently open.
    
    Args:
        date: Date to check (default: now)
        timezone: Timezone for market hours
        
    Returns:
        True if market is open, False otherwise
    """
    if date is None:
        date = pd.Timestamp.now(tz=timezone)
    else:
        date = pd.Timestamp(date).tz_localize(timezone)
    
    market_open, market_close = get_market_hours(date, timezone)
    
    return market_open <= date <= market_close


def get_next_market_open(date: pd.Timestamp = None, timezone: str = 'US/Eastern') -> datetime:
    """
    Get the next market open time.
    
    Args:
        date: Reference date (default: now)
        timezone: Timezone for market hours
        
    Returns:
        Next market open time
    """
    if date is None:
        date = pd.Timestamp.now(tz=timezone)
    else:
        date = pd.Timestamp(date).tz_localize(timezone)
    
    # If market is currently open, return next day's open
    if is_market_open(date, timezone):
        date = date + timedelta(days=1)
    
    # Skip weekends
    while date.weekday() >= 5:  # Saturday = 5, Sunday = 6
        date = date + timedelta(days=1)
    
    market_open, _ = get_market_hours(date, timezone)
    return market_open


def get_previous_market_close(date: pd.Timestamp = None, timezone: str = 'US/Eastern') -> datetime:
    """
    Get the previous market close time.
    
    Args:
        date: Reference date (default: now)
        timezone: Timezone for market hours
        
    Returns:
        Previous market close time
    """
    if date is None:
        date = pd.Timestamp.now(tz=timezone)
    else:
        date = pd.Timestamp(date).tz_localize(timezone)
    
    # If market is currently open, return today's close
    if is_market_open(date, timezone):
        _, market_close = get_market_hours(date, timezone)
        return market_close
    
    # Otherwise, go back to previous trading day
    date = date - timedelta(days=1)
    while date.weekday() >= 5:  # Skip weekends
        date = date - timedelta(days=1)
    
    _, market_close = get_market_hours(date, timezone)
    return market_close


def get_trading_days(start_date: str, end_date: str, 
                    timezone: str = 'US/Eastern') -> List[datetime]:
    """
    Get list of trading days between start and end dates.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        timezone: Timezone for dates
        
    Returns:
        List of trading days
    """
    start = pd.Timestamp(start_date).tz_localize(timezone)
    end = pd.Timestamp(end_date).tz_localize(timezone)
    
    # Generate date range
    dates = pd.date_range(start, end, freq='D')
    
    # Filter out weekends
    trading_days = [d for d in dates if d.weekday() < 5]
    
    return trading_days


def get_earnings_calendar(start_date: str, end_date: str, 
                         tickers: List[str] = None) -> pd.DataFrame:
    """
    Get earnings calendar for specified tickers and date range.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        tickers: List of ticker symbols
        
    Returns:
        DataFrame with earnings dates
    """
    # This is a placeholder implementation
    # In practice, you'd fetch from an earnings API
    
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    
    # Generate random earnings dates for demonstration
    earnings_data = []
    
    if tickers is None:
        tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA']
    
    for ticker in tickers:
        # Random earnings dates
        n_earnings = np.random.randint(1, 4)  # 1-3 earnings per ticker
        for _ in range(n_earnings):
            earnings_date = start + timedelta(days=np.random.randint(0, (end - start).days))
            earnings_data.append({
                'ticker': ticker,
                'earnings_date': earnings_date,
                'is_estimated': True
            })
    
    df_earnings = pd.DataFrame(earnings_data)
    df_earnings = df_earnings.sort_values('earnings_date')
    
    return df_earnings


def get_macro_calendar(start_date: str, end_date: str) -> pd.DataFrame:
    """
    Get macroeconomic calendar for specified date range.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        
    Returns:
        DataFrame with macro events
    """
    # This is a placeholder implementation
    # In practice, you'd fetch from a macro calendar API
    
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    
    # Common macro events
    macro_events = [
        {'event': 'CPI', 'frequency': 'monthly', 'day': 15},
        {'event': 'NFP', 'frequency': 'monthly', 'day': 1},
        {'event': 'FOMC', 'frequency': 'quarterly', 'day': 15},
        {'event': 'GDP', 'frequency': 'quarterly', 'day': 30}
    ]
    
    events_data = []
    
    for event in macro_events:
        if event['frequency'] == 'monthly':
            dates = pd.date_range(start, end, freq='MS') + timedelta(days=event['day'] - 1)
        elif event['frequency'] == 'quarterly':
            dates = pd.date_range(start, end, freq='QS') + timedelta(days=event['day'] - 1)
        
        for date in dates:
            if start <= date <= end:
                events_data.append({
                    'event': event['event'],
                    'date': date,
                    'importance': 'high' if event['event'] in ['CPI', 'NFP', 'FOMC'] else 'medium'
                })
    
    df_macro = pd.DataFrame(events_data)
    df_macro = df_macro.sort_values('date')
    
    return df_macro


def get_fomc_dates(start_date: str, end_date: str) -> List[datetime]:
    """
    Get FOMC meeting dates for specified date range.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        
    Returns:
        List of FOMC meeting dates
    """
    # FOMC typically meets 8 times per year
    # This is a simplified implementation
    
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    
    fomc_dates = []
    
    # Generate FOMC dates (typically around 15th of month)
    for year in range(start.year, end.year + 1):
        for month in [1, 3, 5, 7, 9, 11]:  # FOMC months
            fomc_date = pd.Timestamp(year, month, 15)
            if start <= fomc_date <= end:
                fomc_dates.append(fomc_date)
    
    return fomc_dates


def get_opex_dates(start_date: str, end_date: str) -> List[datetime]:
    """
    Get options expiration dates for specified date range.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        
    Returns:
        List of options expiration dates
    """
    # Options typically expire on the third Friday of each month
    
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    
    opex_dates = []
    
    # Generate options expiration dates
    for year in range(start.year, end.year + 1):
        for month in range(1, 13):
            # Third Friday of the month
            first_day = pd.Timestamp(year, month, 1)
            first_friday = first_day + timedelta(days=(4 - first_day.weekday()) % 7)
            third_friday = first_friday + timedelta(days=14)
            
            if start <= third_friday <= end:
                opex_dates.append(third_friday)
    
    return opex_dates


def get_quarter_end_dates(start_date: str, end_date: str) -> List[datetime]:
    """
    Get quarter-end dates for specified date range.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        
    Returns:
        List of quarter-end dates
    """
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    
    quarter_ends = []
    
    # Generate quarter-end dates
    for year in range(start.year, end.year + 1):
        for month in [3, 6, 9, 12]:  # Quarter-end months
            quarter_end = pd.Timestamp(year, month, 30)  # Last day of quarter
            if start <= quarter_end <= end:
                quarter_ends.append(quarter_end)
    
    return quarter_ends


def get_holidays(start_date: str, end_date: str, 
                 country: str = 'US') -> List[datetime]:
    """
    Get market holidays for specified date range.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        country: Country code for holidays
        
    Returns:
        List of market holidays
    """
    # This is a simplified implementation
    # In practice, you'd use a proper holidays library
    
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    
    holidays = []
    
    # Common US market holidays
    for year in range(start.year, end.year + 1):
        # New Year's Day
        holidays.append(pd.Timestamp(year, 1, 1))
        
        # Martin Luther King Jr. Day (third Monday in January)
        mlk_day = pd.Timestamp(year, 1, 1) + timedelta(days=(14 - pd.Timestamp(year, 1, 1).weekday()) % 7)
        holidays.append(mlk_day)
        
        # Presidents Day (third Monday in February)
        pres_day = pd.Timestamp(year, 2, 1) + timedelta(days=(14 - pd.Timestamp(year, 2, 1).weekday()) % 7)
        holidays.append(pres_day)
        
        # Good Friday (varies by year)
        # This is a simplified calculation
        easter_sunday = pd.Timestamp(year, 4, 1)  # Placeholder
        good_friday = easter_sunday - timedelta(days=2)
        holidays.append(good_friday)
        
        # Memorial Day (last Monday in May)
        memorial_day = pd.Timestamp(year, 5, 31) - timedelta(days=(pd.Timestamp(year, 5, 31).weekday() + 1) % 7)
        holidays.append(memorial_day)
        
        # Independence Day
        holidays.append(pd.Timestamp(year, 7, 4))
        
        # Labor Day (first Monday in September)
        labor_day = pd.Timestamp(year, 9, 1) + timedelta(days=(7 - pd.Timestamp(year, 9, 1).weekday()) % 7)
        holidays.append(labor_day)
        
        # Thanksgiving (fourth Thursday in November)
        thanksgiving = pd.Timestamp(year, 11, 1) + timedelta(days=(21 - pd.Timestamp(year, 11, 1).weekday()) % 7)
        holidays.append(thanksgiving)
        
        # Christmas Day
        holidays.append(pd.Timestamp(year, 12, 25))
    
    # Filter holidays within date range
    holidays = [h for h in holidays if start <= h <= end]
    
    return holidays


def is_trading_day(date: pd.Timestamp, holidays: List[datetime] = None) -> bool:
    """
    Check if a date is a trading day.
    
    Args:
        date: Date to check
        holidays: List of market holidays
        
    Returns:
        True if trading day, False otherwise
    """
    # Check if it's a weekday
    if date.weekday() >= 5:  # Saturday = 5, Sunday = 6
        return False
    
    # Check if it's a holiday
    if holidays:
        date_only = date.date()
        holiday_dates = [h.date() for h in holidays]
        if date_only in holiday_dates:
            return False
    
    return True


def get_trading_days_with_holidays(start_date: str, end_date: str,
                                 country: str = 'US') -> List[datetime]:
    """
    Get trading days excluding weekends and holidays.
    
    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        country: Country code for holidays
        
    Returns:
        List of trading days
    """
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    
    # Get holidays
    holidays = get_holidays(start_date, end_date, country)
    
    # Generate all days in range
    all_days = pd.date_range(start, end, freq='D')
    
    # Filter trading days
    trading_days = [d for d in all_days if is_trading_day(d, holidays)]
    
    return trading_days
