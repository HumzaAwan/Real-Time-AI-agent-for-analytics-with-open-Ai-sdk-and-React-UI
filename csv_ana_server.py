# =============================================================================
# TRIP ANALYTICS SERVER WITH LLM-POWERED DATE PARSING
# =============================================================================
# 
# This system now uses the LLM server for natural language date parsing instead
# of complex regex patterns. The LLM understands queries like:
# - "last 2 weeks", "past month", "month of June", "Q1 2024"
# - "last quarter", "last 45 days", "this year"
# - And converts them to proper YYYY-MM-DD format automatically
#
# Benefits:
# - More natural language understanding
# - No need to maintain complex regex patterns
# - Better context awareness for relative dates
# - Easier to extend with new date formats
# =============================================================================

import requests
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio
from datetime import datetime, timedelta
import json
import os
import re
import warnings
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import threading
import queue
warnings.filterwarnings('ignore')
HAS_SEABORN = False

# For server mode - save charts and auto-open them
import uuid
# import subprocess  # Removed - no longer needed for auto-opening charts
CHARTS_DIR = "charts"
if not os.path.exists(CHARTS_DIR):
    os.makedirs(CHARTS_DIR)

# Global counter for unique figure numbering
_figure_counter = 0

def get_next_figure_number():
    """Get next unique figure number to prevent chart conflicts"""
    global _figure_counter
    _figure_counter += 1
    return _figure_counter

def save_chart(fig, chart_name):
    """Save Plotly figure to PNG and return filename"""
    chart_id = str(uuid.uuid4())[:8]
    filename = f"{chart_name}_{chart_id}.png"
    filepath = os.path.join(CHARTS_DIR, filename)
    
    # Update workflow to generating graph stage
    update_workflow_stage('generating_graph', 90)
    
    # Save using kaleido with enhanced quality
    pio.write_image(fig, filepath, format='png', scale=2, width=fig.layout.width, height=fig.layout.height)
    
    # Update workflow to displaying graph stage
    update_workflow_stage('displaying_graph', 100)
    
    print(f"📊 Chart saved: {filename}")
    print(f"🔗 React client can access at: http://localhost:5001/chart/{filename}")
    
    return filename

def parse_date_range(query_text):
    """Parse date range from user query with enhanced pattern matching"""
    query_lower = query_text.lower()
    today = datetime.now().date()
    
    # Specific date range patterns (YYYY-MM-DD to YYYY-MM-DD format)
    date_range_pattern = r'(\d{4}-\d{2}-\d{2})\s*to\s*(\d{4}-\d{2}-\d{2})'
    date_range_match = re.search(date_range_pattern, query_text)
    
    if date_range_match:
        start_str, end_str = date_range_match.groups()
        try:
            start_date = datetime.strptime(start_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_str, '%Y-%m-%d').date()
            return start_date, end_date, 'custom'
        except ValueError:
            pass
    
    # Enhanced relative date patterns with flexible matching
    
    # "Last X weeks" pattern (e.g., "last 2 weeks", "past 3 weeks")
    weeks_pattern = r'(?:last|past|previous)\s+(\d+)\s+weeks?'
    weeks_match = re.search(weeks_pattern, query_lower)
    if weeks_match:
        num_weeks = int(weeks_match.group(1))
        end_date = today - timedelta(days=1)
        start_date = end_date - timedelta(weeks=num_weeks)
        return start_date, end_date, 'weekly'
    
    # "Last X months" pattern (e.g., "last 3 months", "past 2 months")
    months_pattern = r'(?:last|past|previous)\s+(\d+)\s+months?'
    months_match = re.search(months_pattern, query_lower)
    if months_match:
        num_months = int(months_match.group(1))
        # Approximate months as 30 days each
        end_date = today - timedelta(days=1)
        start_date = end_date - timedelta(days=num_months * 30)
        return start_date, end_date, 'monthly'
    
    # "Last X years" pattern (e.g., "last 2 years", "past 3 years")
    years_pattern = r'(?:last|past|previous)\s+(\d+)\s+years?'
    years_match = re.search(years_pattern, query_lower)
    if years_match:
        num_years = int(years_match.group(1))
        end_date = today - timedelta(days=1)
        start_date = datetime(today.year - num_years, today.month, today.day).date()
        return start_date, end_date, 'yearly'
    
    # "Last X days" pattern (e.g., "last 30 days", "past 14 days")
    days_pattern = r'(?:last|past|previous)\s+(\d+)\s+days?'
    days_match = re.search(days_pattern, query_lower)
    if days_match:
        num_days = int(days_match.group(1))
        end_date = today - timedelta(days=1)
        start_date = end_date - timedelta(days=num_days - 1)
        
        # Determine period type based on number of days
        if num_days <= 10:
            period_type = 'daily'
        elif num_days <= 35:
            period_type = 'weekly'
        elif num_days <= 400:
            period_type = 'monthly'
        else:
            period_type = 'yearly'
        
        return start_date, end_date, period_type
    
    # Specific month patterns (e.g., "month of June", "June 2024", "last June")
    month_names = {
        'january': 1, 'jan': 1, 'february': 2, 'feb': 2, 'march': 3, 'mar': 3,
        'april': 4, 'apr': 4, 'may': 5, 'june': 6, 'july': 7, 'august': 8, 'aug': 8,
        'september': 9, 'sep': 9, 'october': 10, 'oct': 10, 'november': 11, 'nov': 11,
        'december': 12, 'dec': 12
    }
    
    # Pattern: "month of [Month]" or "[Month] [Year]" or "last [Month]"
    for month_name, month_num in month_names.items():
        # "month of June" pattern
        month_of_pattern = rf'month\s+of\s+{month_name}'
        if re.search(month_of_pattern, query_lower):
            # Default to current year if no year specified
            year = today.year
            start_date = datetime(year, month_num, 1).date()
            if month_num == 12:
                end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
            else:
                end_date = datetime(year, month_num + 1, 1).date() - timedelta(days=1)
            return start_date, end_date, 'monthly'
        
        # "[Month] [Year]" pattern (e.g., "June 2024")
        month_year_pattern = rf'{month_name}\s+(\d{{4}})'
        month_year_match = re.search(month_year_pattern, query_lower)
        if month_year_match:
            year = int(month_year_match.group(1))
            start_date = datetime(year, month_num, 1).date()
            if month_num == 12:
                end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
            else:
                end_date = datetime(year, month_num + 1, 1).date() - timedelta(days=1)
            return start_date, end_date, 'monthly'
        
        # "last [Month]" pattern (e.g., "last June")
        last_month_pattern = rf'last\s+{month_name}'
        if re.search(last_month_pattern, query_lower):
            # Find the most recent occurrence of this month
            if today.month > month_num:
                year = today.year
            else:
                year = today.year - 1
            
            start_date = datetime(year, month_num, 1).date()
            if month_num == 12:
                end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
            else:
                end_date = datetime(year, month_num + 1, 1).date() - timedelta(days=1)
            return start_date, end_date, 'monthly'
    
    # Quarter patterns (e.g., "Q1 2024", "last quarter", "Q3")
    quarter_pattern = r'q(\d)\s*(\d{4})?'
    quarter_match = re.search(quarter_pattern, query_lower)
    if quarter_match:
        quarter = int(quarter_match.group(1))
        year = int(quarter_match.group(2)) if quarter_match.group(2) else today.year
        
        # Calculate quarter start and end months
        start_month = (quarter - 1) * 3 + 1
        end_month = start_month + 2
        
        start_date = datetime(year, start_month, 1).date()
        if end_month == 12:
            end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            end_date = datetime(year, end_month + 1, 1).date() - timedelta(days=1)
        return start_date, end_date, 'monthly'
    
    # "Last quarter" pattern
    if re.search(r'last\s+quarter', query_lower):
        current_quarter = (today.month - 1) // 3 + 1
        if current_quarter == 1:
            year = today.year - 1
            quarter = 4
        else:
            year = today.year
            quarter = current_quarter - 1
        
        start_month = (quarter - 1) * 3 + 1
        end_month = start_month + 2
        
        start_date = datetime(year, start_month, 1).date()
        if end_month == 12:
            end_date = datetime(year + 1, 1, 1).date() - timedelta(days=1)
        else:
            end_date = datetime(year, end_month + 1, 1).date() - timedelta(days=1)
        return start_date, end_date, 'monthly'
    
    # Simple relative patterns (fallback)
    if any(word in query_lower for word in ['last week', 'past week', 'previous week']):
        # Last week means previous 7 days ending yesterday
        end_date = today - timedelta(days=1)
        start_date = end_date - timedelta(days=6)
        return start_date, end_date, 'weekly'
    
    elif any(word in query_lower for word in ['this week', 'current week']):
        # This week means from Monday to today
        days_since_monday = today.weekday()
        start_date = today - timedelta(days=days_since_monday)
        end_date = today
        return start_date, end_date, 'weekly'
    
    elif any(word in query_lower for word in ['last month', 'past month', 'previous month']):
        # Last month means full previous calendar month
        if today.month == 1:
            start_date = datetime(today.year - 1, 12, 1).date()
            end_date = datetime(today.year, 1, 1).date() - timedelta(days=1)
        else:
            start_date = datetime(today.year, today.month - 1, 1).date()
            end_date = datetime(today.year, today.month, 1).date() - timedelta(days=1)
        return start_date, end_date, 'monthly'
    
    elif any(word in query_lower for word in ['this month', 'current month']):
        # This month means from 1st of current month to today
        start_date = datetime(today.year, today.month, 1).date()
        end_date = today
        return start_date, end_date, 'monthly'
    
    elif any(word in query_lower for word in ['last year', 'past year', 'previous year']):
        # Last year means full previous calendar year
        start_date = datetime(today.year - 1, 1, 1).date()
        end_date = datetime(today.year - 1, 12, 31).date()
        return start_date, end_date, 'yearly'
    
    elif any(word in query_lower for word in ['this year', 'current year']):
        # This year means from Jan 1 to today
        start_date = datetime(today.year, 1, 1).date()
        end_date = today
        return start_date, end_date, 'yearly'
    
    # No date range found
    return None, None, None

def get_x_axis_labels(date_range, period_type):
    """Get appropriate X-axis labels based on period type"""
    start_date, end_date = date_range
    
    if period_type == 'daily':
        # Show individual days
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        return [date.strftime('%Y-%m-%d') for date in dates]
    
    elif period_type == 'weekly':
        # Show days of week or weeks
        total_days = (end_date - start_date).days + 1
        if total_days <= 7:
            # Show day names
            dates = pd.date_range(start=start_date, end=end_date, freq='D')
            return [date.strftime('%a %m/%d') for date in dates]
        else:
            # Show weeks
            weeks = pd.date_range(start=start_date, end=end_date, freq='W-MON')
            return [f"Week {week.strftime('%m/%d')}" for week in weeks]
    
    elif period_type == 'monthly':
        # Show weeks or months
        total_days = (end_date - start_date).days + 1
        if total_days <= 35:
            # Show weeks
            weeks = pd.date_range(start=start_date, end=end_date, freq='W-MON')
            return [f"Week {week.strftime('%m/%d')}" for week in weeks]
        else:
            # Show months
            months = pd.date_range(start=start_date, end=end_date, freq='MS')
            return [month.strftime('%Y-%m') for month in months]
    
    elif period_type == 'yearly':
        # Show months or years
        total_days = (end_date - start_date).days + 1
        if total_days <= 400:
            # Show months
            months = pd.date_range(start=start_date, end=end_date, freq='MS')
            return [month.strftime('%Y-%m') for month in months]
        else:
            # Show years
            years = pd.date_range(start=start_date, end=end_date, freq='YS')
            return [year.strftime('%Y') for year in years]
    
    # Default fallback
    return ['Data']

def get_fallback_response():
    """Provide helpful response when LLM doesn't use trip analytics tools"""
    return """🤔 I'm not sure what you mean. Let me help you with your trip data!

🚗 **Here's what I can analyze for you:**

📊 **Basic Trip Analysis:**
• "How many trips were completed this week?"
• "What's our completion rate for the last 2 months?"
• "Show me trip cancellations from month of June"
• "What's the average trip time for the past 45 days?"
• "How are our on-time pickups for Q1 2024?"

📈 **Advanced Analytics:**
• "How do our daily numbers compare for last week?" (Performance benchmarking)

• "What's the relationship between our metrics for last quarter?" (Comprehensive summary)

📅 **Natural Language Date Support:**
The system now understands conversational date expressions naturally!

**Relative Dates:**
• "Show me last week's data" or "last 2 weeks"
• "Analyze past month performance" or "last 3 months"
• "Compare this year vs last year" or "last 2 years"
• "Last 30 days trip analysis" or "past 45 days"

**Specific Periods:**
• "Month of June analysis" or "June 2024"
• "Q1 2024 on-time pickup analysis"
• "Last quarter performance trends"
• "Show me this week's data"

**Exact Ranges:**
• "Show data from 2024-01-01 to 2024-03-31"
• "Analyze trips from 2024-12-01 to 2024-12-07"

✨ **No more complex date formatting needed!** Just speak naturally:
• "What happened last week?"
• "How did we perform in June?"
• "Show me the last quarter trends"
• "Analyze the past 2 months"

🎯 **The LLM understands natural language and automatically converts it to proper date ranges!**

📋 Type 'help' for all commands or 'list open plots' to see current charts."""

class TripAnalyticsTools:
    def __init__(self, csv_file_path):
        """Initialize with CSV data"""
        print(f"Loading trip data from: {csv_file_path}")
        try:
            self.df = pd.read_csv(csv_file_path)
            print(f"Successfully loaded {len(self.df)} trips from CSV")
            
            # Check column names and map them to expected format
            print(f"CSV columns: {list(self.df.columns)}")
            
            # Map your CSV columns to expected format
            column_mapping = {
                'trip_date': 'Date',
                'trip_status': 'Status',
                'scheduled_pickup_time': 'Scheduled_Pickup',
                'actual_pickup_time': 'Actual_Pickup',
                'dropoff_time': 'Dropoff_Time'
            }
            
            # Rename columns to match expected format
            self.df = self.df.rename(columns=column_mapping)
            
            # Convert date column to datetime
            self.df['Date'] = pd.to_datetime(self.df['Date'])
            
            # Calculate trip time and on-time pickup status
            self.df['Scheduled_Pickup'] = pd.to_datetime(self.df['Scheduled_Pickup'])
            self.df['Actual_Pickup'] = pd.to_datetime(self.df['Actual_Pickup'])
            self.df['Dropoff_Time'] = pd.to_datetime(self.df['Dropoff_Time'])
            
            # Calculate trip duration in minutes
            self.df['Trip_Time'] = (self.df['Dropoff_Time'] - self.df['Actual_Pickup']).dt.total_seconds() / 60
            
            # Calculate on-time pickup (within 5 minutes of scheduled time)
            pickup_diff = (self.df['Actual_Pickup'] - self.df['Scheduled_Pickup']).dt.total_seconds() / 60
            self.df['On_Time_Pickup'] = pickup_diff.apply(lambda x: 'Yes' if abs(x) <= 5 else 'No')
            
            # Standardize status values
            self.df['Status'] = self.df['Status'].str.title()  # completed -> Completed
            
            # Get the date range
            start_date = self.df['Date'].min()
            end_date = self.df['Date'].max()
            date_range = (end_date - start_date).days + 1
            
            print(f"Data spans {date_range} days with actual data")
            print("Calculated Trip_Time and On_Time_Pickup columns")
            
        except Exception as e:
            print(f"Error loading CSV: {e}")
            raise
    
    def filter_data_by_date_range(self, start_date, end_date):
        """Filter dataframe by date range"""
        if start_date is None or end_date is None:
            return self.df
        
        # Convert dates to pandas timestamps for comparison
        start_ts = pd.Timestamp(start_date)
        end_ts = pd.Timestamp(end_date)
        
        # Filter the dataframe
        filtered_df = self.df[
            (self.df['Date'] >= start_ts) & 
            (self.df['Date'] <= end_ts)
        ].copy()
        
        print(f"Filtered data from {start_date} to {end_date}: {len(filtered_df)} trips")
        return filtered_df
    
    def get_grouping_freq_and_labels(self, filtered_df, period_type):
        """Get appropriate grouping frequency and labels based on period type and data range"""
        if len(filtered_df) == 0:
            return 'D', []
        
        start_date = filtered_df['Date'].min().date()
        end_date = filtered_df['Date'].max().date()
        total_days = (end_date - start_date).days + 1
        
        # Enhanced dynamic grouping logic
        if total_days <= 7:
            # 1 week or less: use days with day names
            freq = 'D'
            dates = pd.date_range(start=start_date, end=end_date, freq='D')
            labels = [date.strftime('%a %m/%d') for date in dates]
            return freq, labels
        
        elif total_days <= 35:  # ~1 month
            # 1-5 weeks: use weeks
            freq = 'W-MON'
            weeks = pd.date_range(start=start_date, end=end_date, freq='W-MON')
            labels = [f"Week {week.strftime('%m/%d')}" for week in weeks]
            return freq, labels
        
        elif total_days <= 400:  # ~1 year
            # 1-12 months: use months
            freq = 'MS'
            months = pd.date_range(start=start_date, end=end_date, freq='MS')
            labels = [month.strftime('%b %Y') for month in months]
            return freq, labels
        
        else:
            # More than 1 year: use years
            freq = 'YS'
            years = pd.date_range(start=start_date, end=end_date, freq='YS')
            labels = [year.strftime('%Y') for year in years]
            return freq, labels
    
    def should_use_line_chart(self, filtered_df, period_type):
        """Determine if line chart should be used instead of bar chart for better visualization"""
        total_days = (filtered_df['Date'].max().date() - filtered_df['Date'].min().date()).days + 1
        
        # Enhanced chart type selection logic
        if total_days <= 7:
            # 1 week or less: use bar charts (clear daily comparison)
            return False
        elif total_days <= 21:  # ~3 weeks
            # 1-3 weeks: use bar charts (weekly patterns visible)
            return False
        elif total_days <= 35:  # ~1 month
            # 3-5 weeks: use line charts (trends become more important)
            return True
        else:
            # More than 1 month: definitely use line charts (trends and patterns)
            return True
    
    def get_summary(self, filtered_df=None):
        """Get comprehensive trip summary for filtered data with enhanced insights"""
        if filtered_df is None:
            filtered_df = self.df
            
        total_trips = len(filtered_df)
        completed_trips = len(filtered_df[filtered_df['Status'] == 'Completed'])
        cancelled_trips = len(filtered_df[filtered_df['Status'] == 'Cancelled'])
        completion_rate = (completed_trips / total_trips * 100) if total_trips > 0 else 0
        
        # Trip time analysis for completed trips only
        completed_df = filtered_df[filtered_df['Status'] == 'Completed']
        if len(completed_df) > 0:
            avg_trip_time = completed_df['Trip_Time'].mean()
            min_trip_time = completed_df['Trip_Time'].min()
            max_trip_time = completed_df['Trip_Time'].max()
            trip_time_std = completed_df['Trip_Time'].std()
        else:
            avg_trip_time = min_trip_time = max_trip_time = trip_time_std = 0
        
        # On-time pickup analysis
        if len(completed_df) > 0:
            on_time_count = len(completed_df[completed_df['On_Time_Pickup'] == 'Yes'])
            on_time_rate = (on_time_count / len(completed_df) * 100)
        else:
            on_time_count = 0
            on_time_rate = 0
        
        # Date range analysis
        if len(filtered_df) > 0:
            start_date = filtered_df['Date'].min().date()
            end_date = filtered_df['Date'].max().date()
            total_days = (end_date - start_date).days + 1
            
            # Daily averages
            avg_daily_trips = total_trips / total_days if total_days > 0 else 0
            avg_daily_completed = completed_trips / total_days if total_days > 0 else 0
            avg_daily_cancelled = cancelled_trips / total_days if total_days > 0 else 0
        else:
            start_date = end_date = None
            total_days = avg_daily_trips = avg_daily_completed = avg_daily_cancelled = 0
        
        # Performance insights
        performance_score = 0
        if total_trips > 0:
            # Composite performance score (0-100)
            completion_weight = 0.4
            ontime_weight = 0.4
            efficiency_weight = 0.2
            
            # Normalize trip time (lower is better, assume 60 min is baseline)
            efficiency_score = max(0, 100 - (avg_trip_time / 60 * 100)) if avg_trip_time > 0 else 100
            
            performance_score = (
                (completion_rate * completion_weight) +
                (on_time_rate * ontime_weight) +
                (efficiency_score * efficiency_weight)
            )
        
        return {
            'total_trips': total_trips,
            'completed_trips': completed_trips,
            'cancelled_trips': cancelled_trips,
            'completion_rate': completion_rate,
            'avg_trip_time': avg_trip_time,
            'min_trip_time': min_trip_time,
            'max_trip_time': max_trip_time,
            'trip_time_std': trip_time_std,
            'on_time_count': on_time_count,
            'on_time_rate': on_time_rate,
            'start_date': start_date,
            'end_date': end_date,
            'total_days': total_days,
            'avg_daily_trips': avg_daily_trips,
            'avg_daily_completed': avg_daily_completed,
            'avg_daily_cancelled': avg_daily_cancelled,
            'performance_score': performance_score
        }
    
    def get_weekly_summary(self):
        """Get comprehensive weekly trip summary (backward compatibility)"""
        return self.get_summary()
    

    def create_summary_plot(self, start_date=None, end_date=None, period_type='weekly'):
        """
        Main chart on top, pie bottom-left (labels outside), KPI board bottom-right.
        Colors/gradients/background preserved.
        """
        # Updated Colors
        COLORS = {
            'completed': '#3b82f6',  # Blue for Completed
            'cancelled': '#60a5fa',  # Light Blue for Cancelled
        }
        
        GRADIENT_COLORS = {
            'completed': 'rgba(16, 185, 129, 0.25)',  # Updated with the new primary color
            'cancelled': 'rgba(245, 158, 11, 0.25)',
        }

        # --- Data prep ---
        df = self.filter_data_by_date_range(start_date, end_date)
        if len(df) == 0:
            print("No data found for the specified date range")
            return None

        freq, _ = self.get_grouping_freq_and_labels(df, period_type)
        if freq == 'D':
            grouped = df.groupby(df['Date'].dt.date)
        elif freq == 'W-MON':
            grouped = df.groupby(pd.Grouper(key='Date', freq='W-MON'))
        elif freq == 'MS':
            grouped = df.groupby(pd.Grouper(key='Date', freq='MS'))
        else:
            grouped = df.groupby(pd.Grouper(key='Date', freq='YS'))

        daily_stats = grouped.agg({
            'Status': ['count',
                    lambda x: (x == 'Completed').sum(),
                    lambda x: (x == 'Cancelled').sum()]
        }).round(2)
        daily_stats.columns = ['Total', 'Completed', 'Cancelled']
        daily_stats = daily_stats[daily_stats['Total'] > 0]
        if len(daily_stats) == 0:
            print("No data found after grouping")
            return None

        # Labels + title
        if freq == 'D':
            x_labels = [pd.Timestamp(i).strftime('%a %m/%d') for i in daily_stats.index]
            xlabel, title = 'Date', 'Daily Trip Performance'
        elif freq == 'W-MON':
            x_labels = [f"Week {pd.Timestamp(i).strftime('%m/%d')}" for i in daily_stats.index]
            xlabel, title = 'Week', 'Weekly Trip Performance'
        elif freq == 'MS':
            x_labels = [pd.Timestamp(i).strftime('%b %Y') for i in daily_stats.index]
            xlabel, title = 'Month', 'Monthly Trip Performance'
        else:
            x_labels = [pd.Timestamp(i).strftime('%Y') for i in daily_stats.index]
            xlabel, title = 'Year', 'Annual Trip Performance'

        use_line_chart = self.should_use_line_chart(df, period_type)

        # --- Layout canvas ---
        fig = make_subplots(
            rows=2, cols=2,
            specs=[[{"colspan": 2, "type": "xy"}, None],
                [{"type": "domain"}, {"type": "xy"}]],
            row_heights=[0.60, 0.40],
            column_widths=[0.44, 0.56],
            vertical_spacing=0.08,
            horizontal_spacing=0.08,
            subplot_titles=["", "Trip Completion Breakdown", "Performance Summary"]
        )

        # --- Main chart ---
        completed_text = [str(int(v)) if v > 0 else '' for v in daily_stats['Completed']]
        cancelled_text = [str(int(v)) if v > 0 else '' for v in daily_stats['Cancelled']]

        if use_line_chart:
            fig.add_trace(go.Scatter(
                x=x_labels, y=daily_stats['Completed'],
                mode='lines+markers+text', name='Completed',
                text=completed_text, textposition='top center',
                textfont=dict(color='#f9fafb', size=12, family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
                line=dict(color=COLORS['completed'], width=4),
                marker=dict(size=9, color=COLORS['completed'], line=dict(color='#ffffff', width=2)),
                hovertemplate='<b>Completed:</b> %{y} trips<extra></extra>',
                cliponaxis=False
            ), row=1, col=1)

            fig.add_trace(go.Scatter(
                x=x_labels, y=daily_stats['Cancelled'],
                mode='lines+markers+text', name='Cancelled',
                text=cancelled_text, textposition='top center',
                textfont=dict(color='#f9fafb', size=12, family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
                line=dict(color=COLORS['cancelled'], width=4),
                marker=dict(size=9, color=COLORS['cancelled'], line=dict(color='#ffffff', width=2), symbol='square'),
                hovertemplate='<b>Cancelled:</b> %{y} trips<extra></extra>',
                cliponaxis=False
            ), row=1, col=1)
        else:
            fig.add_trace(go.Bar(
                x=x_labels, y=daily_stats['Completed'], name='Completed',
                marker=dict(color=COLORS['completed'], opacity=0.95, line=dict(color='#ffffff', width=1.2)),
                text=completed_text, textposition='inside',
                textfont=dict(color='#ffffff', size=12, family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
                hovertemplate='<b>Completed:</b> %{y} trips<extra></extra>'
            ), row=1, col=1)
            fig.add_trace(go.Bar(
                x=x_labels, y=daily_stats['Cancelled'], name='Cancelled',
                marker=dict(color=COLORS['cancelled'], opacity=0.95, line=dict(color='#ffffff', width=1.2)),
                text=cancelled_text, textposition='inside',
                textfont=dict(color='#ffffff', size=12, family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
                hovertemplate='<b>Cancelled:</b> %{y} trips<extra></extra>'
            ), row=1, col=1)
            fig.update_layout(barmode='stack')

        # --- Pie (labels outside) ---
        completed_sum = float(daily_stats['Completed'].sum())
        cancelled_sum = float(daily_stats['Cancelled'].sum())

        fig.add_trace(go.Pie(
            labels=[f"Completed ({int(completed_sum)})", f"Cancelled ({int(cancelled_sum)})"],
            values=[completed_sum, cancelled_sum],
            hole=0.52,
            pull=[0.03, 0.03],
            sort=False, direction='clockwise',
            marker=dict(colors=[COLORS['completed'], COLORS['cancelled']],
                        line=dict(color='#ffffff', width=2.5)),
            textinfo='label+percent',
            textposition='outside',                 # <-- outside labels
            textfont=dict(color='#f9fafb', size=12, family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            showlegend=False,
            hovertemplate='<b>%{label}</b><br>%{value} trips (%{percent})<extra></extra>'
        ), row=2, col=1)

        # --- KPI Board (normalized 0..100 coords) ---
        fig.update_xaxes(visible=False, range=[0, 100], row=2, col=2)
        fig.update_yaxes(visible=False, range=[0, 100], row=2, col=2)

        # Transparent card background for Performance Summary
        fig.add_shape(
            type="rect", x0=2, y0=2, x1=98, y1=98,
            xref="x2", yref="y2",
            line=dict(color='rgba(0, 0, 0, 0)', width=1.8),
            fillcolor='rgba(0, 0, 0, 0)',  # Transparent background
            layer='below', row=2, col=2
        )

        summary = self.get_summary(df)
        date_str = f"{start_date} → {end_date}" if start_date and end_date else "All Data"

        total_trips      = summary.get('total_trips', 0)
        completed_trips  = summary.get('completed_trips', 0)
        cancelled_trips  = summary.get('cancelled_trips', 0)
        completion_rate  = float(summary.get('completion_rate', 0.0))
        on_time_rate     = float(summary.get('on_time_rate', 0.0))
        avg_trip_time    = float(summary.get('avg_trip_time', 0.0))
        min_trip_time    = float(summary.get('min_trip_time', 0.0))
        max_trip_time    = float(summary.get('max_trip_time', 0.0))
        total_days       = int(summary.get('total_days', 0))
        avg_daily_trips  = float(summary.get('avg_daily_trips', 0.0))
        perf_score       = float(summary.get('performance_score', 0.0))

        perf_text = ("Excellent" if perf_score >= 80 else
                    "Good"      if perf_score >= 60 else
                    "Fair"      if perf_score >= 40 else
                    "Needs Improvement")

        # Header (increased font size)
        fig.add_annotation(
            x=8, y=92, xref="x2", yref="y2",
            xanchor='left', yanchor='top',
            text=f"<b style='font-size:18px;color:#f9fafb;'>PERFORMANCE SUMMARY</b>"
                f"<br><span style='color:#e2e8f0;font-size:14px;'>{date_str}"
                f"{' (' + str(total_days) + ' days)' if total_days else ''}</span>",
            showarrow=False, align='left',
            font=dict(color='#f1f5f9', size=14, family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            row=2, col=2
        )

        # Left column stats (updated colors for better readability)
        # Left column stats (updated colors for better readability)
        # Left column stats (brighter and distinct colors)
        stats_left = (
            f"<b style='color:#f1f5f9;'>Trip Stats</b><br>"
            f"• Total: <b style='color:#f9fafb;'>{total_trips}</b><br>"
            f"• Completed: <b style='color:#10b981;'>{completed_trips}</b> ({completion_rate:.1f}%)<br>"  # Bright green for Completed
            f"• Cancelled: <b style='color:#ef4444;'>{cancelled_trips}</b><br>"  # Bright red for Cancelled
            f"• Daily Avg: <b style='color:#f59e0b;'>{avg_daily_trips:.1f}</b>"  # Bright yellow for Daily Avg
        )
        fig.add_annotation(
            x=8, y=78, xref="x2", yref="y2",
            xanchor='left', yanchor='top',
            text=stats_left, showarrow=False, align='left',
            font=dict(color='#f1f5f9', size=14, family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            row=2, col=2
        )

        # Right column stats (brighter and distinct colors)
        stats_right = (
            f"<b style='color:#f1f5f9;'>Timing</b><br>"
            f"• Avg Trip: <b style='color:#f97316;'>{avg_trip_time:.1f} min</b><br>"  # Bright orange for Avg Trip Time
            f"• Range: {min_trip_time:.1f}–{max_trip_time:.1f} min<br>"
            f"• On-Time: <b style='color:#22c55e;'>{on_time_rate:.1f}%</b><br>"  # Bright green for On-Time Rate
            f"<b style='color:#f1f5f9;'>Score</b>: "
            f"<span style='color:{COLORS['completed'] if perf_score >= 70 else '#ef4444'};font-weight:bold;'>"
            f"{perf_text} ({perf_score:.1f}/100)</span>"  # Bright red for low scores, green for high scores
        )
        fig.add_annotation(
            x=54, y=78, xref="x2", yref="y2",
            xanchor='left', yanchor='top',
            text=stats_right, showarrow=False, align='left',
            font=dict(color='#f1f5f9', size=14, family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            row=2, col=2
        )



        # --- Global layout (force no black text) ---
        # --- Layout canvas ---
        fig.update_layout(
            title=dict(
                text=title,
                font=dict(size=22, color='#f9fafb',
                        family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
                x=0.5, xanchor='center', y=0.98, yanchor='top',
                pad=dict(t=12, b=20)
            ),
            legend=dict(
                orientation='h', yanchor='bottom', y=1.03,
                xanchor='center', x=0.5,
                bgcolor='rgba(0,0,0,0)',
                font=dict(size=12, color='#f9fafb',
                        family="Inter, -apple-system, BlinkMacSystemFont, sans-serif")
            ),
            hovermode='x unified',
            hoverlabel=dict(
                bgcolor='rgba(15,23,42,0.95)',
                font_size=12, font_color='#f9fafb',
                font_family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(255,255,255,0.05)',  # Transparent plot background
            width=1500, height=950,
            margin=dict(l=90, r=80, t=100, b=80),   # Increased bottom margin for better spacing
            font=dict(color='#f9fafb',  # Global default font color (no black)
                    family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            uniformtext_minsize=10
        )

        # Recolor subplot title annotations (created by make_subplots)
        if hasattr(fig.layout, "annotations"):
            for ann in fig.layout.annotations:
                if ann.text in ("Trip Completion Breakdown", "Performance Summary"):
                    ann.font = dict(color='#e2e8f0', size=16,
                                    family="Inter, -apple-system, BlinkMacSystemFont, sans-serif")

        # Axes styling (added padding)
        fig.update_xaxes(
            title_text=xlabel,
            title_font=dict(size=16, color='#f9fafb',
                            family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            title_standoff=18,
            tickfont=dict(size=12, color='#cbd5e1',
                        family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            tickangle=45 if len(x_labels) > 8 else 0,
            gridcolor='rgba(255,255,255,0.05)',
            linecolor='rgba(255,255,255,0.4)',
            categoryorder='array', categoryarray=x_labels,
            automargin=True,
            range=[-0.5, len(x_labels) - 0.5],  # Adjusted the range of x-axis to avoid label overlap with the plot border
            row=1, col=1
        )

        fig.update_yaxes(
            title_text='Number of Trips',
            title_font=dict(size=16, color='#f9fafb',
                            family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            title_standoff=22,
            tickfont=dict(size=12, color='#cbd5e1',
                        family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            gridcolor='rgba(255,255,255,0.05)',
            linecolor='rgba(255,255,255,0.4)',
            mirror=True, showline=True, ticks='outside', ticklen=7, tickwidth=1.4,
            rangemode='tozero', automargin=True,
            zeroline=True, zerolinecolor='rgba(255,255,255,0.25)', zerolinewidth=1.2,
            range=[0, max(1.0, daily_stats[['Completed', 'Cancelled']].sum().max() * 0.5)],  # Increased to 1.4 for more headroom
            row=1, col=1
        )

        # Frame + subtle main-panel tint
        fig.add_shape(
            type="rect",
            x0=0.008, y0=0.008, x1=0.992, y1=0.992,
            xref="paper", yref="paper",
            line=dict(color='rgba(0,0,0,0)', width=2.2),
            fillcolor='rgba(0,0,0,0)', layer='below'
        )
        fig.add_shape(
            type="rect", x0=0, y0=0, x1=1, y1=1,
            xref="x domain", yref="y domain",
            fillcolor='rgba(0,0,0,0)', line=dict(width=0),
            layer='below', row=1, col=1
        )


        chart_name = "line_summary" if use_line_chart else "bar_summary"
        return save_chart(fig, f"{period_type}_{chart_name}")





    def create_trip_time_plot(self, start_date=None, end_date=None, period_type='weekly'):
        """
        Average trip time analysis with clean transparent background and consistent styling.
        """
        # Filter the data
        filtered_df = self.filter_data_by_date_range(start_date, end_date)
        completed_df = filtered_df[filtered_df['Status'] == 'Completed']
        if len(completed_df) == 0:
            print("No completed trips to analyze for the specified date range")
            return None

        # Grouping the data based on period type
        freq, _ = self.get_grouping_freq_and_labels(completed_df, period_type)
        if freq == 'D':
            time_stats = completed_df.groupby(completed_df['Date'].dt.date)['Trip_Time'].agg(['mean', 'count']).round(2)
            xlabel, title = 'Date', 'Daily Average Trip Time Analysis'
        elif freq == 'W-MON':
            time_stats = completed_df.groupby(pd.Grouper(key='Date', freq='W-MON'))['Trip_Time'].agg(['mean', 'count']).round(2)
            xlabel, title = 'Week', 'Weekly Average Trip Time Analysis'
        elif freq == 'MS':
            time_stats = completed_df.groupby(pd.Grouper(key='Date', freq='MS'))['Trip_Time'].agg(['mean', 'count']).round(2)
            xlabel, title = 'Month', 'Monthly Average Trip Time Analysis'
        else:
            time_stats = completed_df.groupby(pd.Grouper(key='Date', freq='YS'))['Trip_Time'].agg(['mean', 'count']).round(2)
            xlabel, title = 'Year', 'Yearly Average Trip Time Analysis'

        # Remove empty periods
        time_stats = time_stats[time_stats['count'] > 0]
        if len(time_stats) == 0:
            print("No data found after grouping")
            return None

        # Labels for the x-axis
        if freq == 'D':
            x_labels = [pd.Timestamp(i).strftime('%a %m/%d') for i in time_stats.index]
        elif freq == 'W-MON':
            x_labels = [f"Week {pd.Timestamp(i).strftime('%m/%d')}" for i in time_stats.index]
        elif freq == 'MS':
            x_labels = [pd.Timestamp(i).strftime('%b %Y') for i in time_stats.index]
        else:
            x_labels = [pd.Timestamp(i).strftime('%Y') for i in time_stats.index]

        use_line_chart = self.should_use_line_chart(completed_df, period_type)

        # Color Scheme - consistent with on-time pickup plot
        success_color = '#3b82f6'  # Blue (Primary Color)
        line_color = '#60a5fa'  # Light Blue for secondary lines
        max_time = float(time_stats['mean'].max())

        # Layout canvas
        fig = make_subplots(
            rows=1, cols=1,
            specs=[[{"type": "xy"}]],
            subplot_titles=[title]
        )

        # Plot line chart or bar chart based on `use_line_chart`
        if use_line_chart:
            fig.add_trace(go.Scatter(
                x=x_labels, y=time_stats['mean'],
                mode='lines+markers+text',
                text=[f"{v:.1f} min ({int(c)} trips)" for v, c in zip(time_stats['mean'], time_stats['count'])],
                textposition='top center',
                textfont=dict(size=12, color='#f9fafb'),
                line=dict(color=line_color, width=3),
                marker=dict(size=8, color=line_color),
                name='Avg Trip Time',
                hovertemplate='<b>Avg Time:</b> %{y:.1f} min<extra></extra>'
            ), row=1, col=1)
        else:
            fig.add_trace(go.Bar(
                x=x_labels, y=time_stats['mean'], name='Avg Trip Time',
                marker_color=success_color,
                text=[f"{v:.1f} min ({int(c)} trips)" for v, c in zip(time_stats['mean'], time_stats['count'])],
                textposition='outside',
                textfont=dict(size=12, color='#f9fafb'),
                hovertemplate='<b>Avg Time:</b> %{y:.1f} min<extra></extra>'
            ), row=1, col=1)

        # Update axes
        fig.update_xaxes(title_text=xlabel, tickangle=45 if len(x_labels) > 7 else 0, row=1, col=1)
        fig.update_yaxes(title_text='Average Trip Time (minutes)', range=[0, max_time * 1.25], row=1, col=1)

        # Final layout improvements - Clean transparent background with subtle grid lines
        fig.update_layout(
            title=title,
            hoverlabel=dict(
                bgcolor='rgba(15,23,42,0.9)',
                font_size=12,
                font_family="Inter, -apple-system, BlinkMacSystemFont, sans-serif",
                font_color='#f9fafb'
            ),
            plot_bgcolor='rgba(0,0,0,0)',            # Fully transparent plot background
            paper_bgcolor='rgba(0,0,0,0)',           # Fully transparent paper background
            width=1200, 
            height=700,
            margin=dict(l=70, r=50, t=90, b=70),
            font=dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", color='#f9fafb')  # White text
        )

        # Light subtle grid lines with low opacity - consistent with on-time pickup plot
        fig.update_xaxes(
            showgrid=True, 
            gridcolor='rgba(255,255,255,0.05)',  # Very subtle grid lines
            zeroline=False,
            ticklen=6,
            tickwidth=1.2,
            tickfont=dict(size=12, color='#f9fafb', family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            title_font=dict(size=16, color='#f9fafb'),
            title_standoff=18,
            row=1, col=1
        )
        fig.update_yaxes(
            showgrid=True, 
            gridcolor='rgba(255,255,255,0.05)',  # Very subtle grid lines
            zeroline=False,
            ticklen=6,
            tickwidth=1.2,
            tickfont=dict(size=12, color='#f9fafb', family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),
            title_font=dict(size=16, color='#f9fafb'),
            title_standoff=22,
            range=[0, max_time * 1.25],
            row=1, col=1
        )

        # Final adjustments
        chart_type = "line_time" if use_line_chart else "bar_time"
        chart_filename = save_chart(fig, f"{period_type}_{chart_type}_analysis")
        return chart_filename


    def create_on_time_pickup_plot(self, start_date=None, end_date=None, period_type='weekly'):
        """Create on-time pickup dashboard using Plotly with dual axes and improved styling."""
        
        # Filter data by date range
        filtered_df = self.filter_data_by_date_range(start_date, end_date)
        completed_df = filtered_df[filtered_df['Status'] == 'Completed']
        
        if len(completed_df) == 0:
            print("No completed trips to analyze for the specified date range")
            return None
        
        # Get appropriate grouping frequency and labels
        freq, x_labels = self.get_grouping_freq_and_labels(completed_df, period_type)
        
        # Group data by the appropriate frequency
        if freq == 'D':
            # Group by day
            grouped_data = completed_df.groupby(completed_df['Date'].dt.date).agg({
                'On_Time_Pickup': [
                    lambda x: (x == 'Yes').sum() / len(x) * 100,  # percentage
                    'count'  # total count
                ]
            }).round(2)
        elif freq == 'W-MON':
            # Group by week
            grouped_data = completed_df.groupby(pd.Grouper(key='Date', freq='W-MON')).agg({
                'On_Time_Pickup': [
                    lambda x: (x == 'Yes').sum() / len(x) * 100,  # percentage
                    'count'  # total count
                ]
            }).round(2)
        elif freq == 'MS':
            # Group by month
            grouped_data = completed_df.groupby(pd.Grouper(key='Date', freq='MS')).agg({
                'On_Time_Pickup': [
                    lambda x: (x == 'Yes').sum() / len(x) * 100,  # percentage
                    'count'  # total count
                ]
            }).round(2)
        else:
            # Group by year
            grouped_data = completed_df.groupby(pd.Grouper(key='Date', freq='YS')).agg({
                'On_Time_Pickup': [
                    lambda x: (x == 'Yes').sum() / len(x) * 100,  # percentage
                    'count'  # total count
                ]
            }).round(2)
        
        # Flatten column names
        grouped_data.columns = ['on_time_rate', 'total_trips']
        
        # Remove empty periods
        grouped_data = grouped_data[grouped_data['total_trips'] > 0]
        
        if len(grouped_data) == 0:
            print("No data found after grouping")
            return None
        
        # Create X-axis labels based on frequency
        x_pos = range(len(grouped_data))
        if freq == 'D':
            x_labels = [date.strftime('%a %m/%d') for date in grouped_data.index]
        elif freq == 'W-MON':
            x_labels = [f"Week {date.strftime('%m/%d')}" for date in grouped_data.index]
        elif freq == 'MS':
            x_labels = [date.strftime('%b %Y') for date in grouped_data.index]
        else:
            x_labels = [date.strftime('%Y') for date in grouped_data.index]
        
        # Color Scheme
        success_color = '#3b82f6'  # Blue (Primary Color)
        line_color = '#60a5fa'  # Light Blue for secondary lines
        max_rate = float(grouped_data['on_time_rate'].max())

        # Create Plotly subplot
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        # Bar chart for On-Time Rate
        fig.add_trace(go.Bar(x=x_labels, y=grouped_data['on_time_rate'], name='On-Time Rate',
                            marker_color=success_color,
                            text=[f"{v:.1f}%" for v in grouped_data['on_time_rate']], 
                            textposition='outside', textfont=dict(size=12, color='#f9fafb')),
                    secondary_y=False)

        # Secondary y-axis for trip count (lines and markers)
        fig.add_trace(go.Scatter(x=x_labels, y=grouped_data['total_trips'], name='Trip Volume',
                                mode='lines+markers', 
                                line=dict(color=line_color, width=3),
                                marker=dict(size=8, color=line_color)), secondary_y=True)

        # Axes and titles
        fig.update_yaxes(range=[0, min(110, max_rate + 15)], title_text='On-Time Pickup Rate (%)', secondary_y=False)
        if period_type == 'daily' or freq == 'D':
            xlabel = 'Date'
            title = 'Daily On-Time Pickup Performance Dashboard'
        elif period_type == 'weekly' or freq == 'W-MON':
            xlabel = 'Week'
            title = 'Weekly On-Time Pickup Performance Dashboard'
        elif period_type == 'monthly' or freq == 'MS':
            xlabel = 'Month'
            title = 'Monthly On-Time Pickup Performance Dashboard'
        else:
            xlabel = 'Year'
            title = 'Yearly On-Time Pickup Performance Dashboard'
        
        fig.update_xaxes(title_text=xlabel, tickangle=45 if len(x_labels) > 7 else 0)
        fig.update_yaxes(title_text='Number of Trips', secondary_y=True)
        
        # Final layout improvements - Clean transparent background with no grid lines
        fig.update_layout(
            title=title,
            legend_title_text='Performance Metrics',
            plot_bgcolor='rgba(0,0,0,0)',            # Fully transparent plot background
            paper_bgcolor='rgba(0,0,0,0)',           # Fully transparent paper background
            font=dict(color='#f9fafb', family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),  # White text
            width=1200,
            height=700,
            # Light subtle grid lines with low opacity
            xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', zeroline=False),  # Very subtle grid lines
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', zeroline=False),  # Very subtle grid lines
            # Also add subtle grid lines to secondary y-axis
            yaxis2=dict(showgrid=False, zeroline=False),  # Keep secondary axis clean to avoid overlap
        )

        chart_filename = save_chart(fig, "on_time_pickup_analysis")
        return chart_filename

    
    def create_performance_benchmarking_chart(self, start_date=None, end_date=None, period_type='weekly'):
        """Create performance benchmarking dashboard with Plotly subplots."""
        # Filter data by date range
        filtered_df = self.filter_data_by_date_range(start_date, end_date)
        completed_df = filtered_df[filtered_df['Status'] == 'Completed']
        
        if len(completed_df) == 0:
            print("No completed trips to analyze for the specified date range")
            return None
        
        # Get appropriate grouping frequency and labels
        freq, x_labels = self.get_grouping_freq_and_labels(filtered_df, period_type)
        
        # Group data by the appropriate frequency
        if freq == 'D':
            # Group by day
            grouped_metrics = filtered_df.groupby(filtered_df['Date'].dt.date).agg({
                'Status': [
                    'count',  # total trips
                    lambda x: (x == 'Completed').sum() / len(x) * 100  # completion rate
                ]
            })
            
            completed_grouped = completed_df.groupby(completed_df['Date'].dt.date).agg({
                'Trip_Time': 'mean',
                'On_Time_Pickup': lambda x: (x == 'Yes').sum() / len(x) * 100
            })
        elif freq == 'W-MON':
            # Group by week
            grouped_metrics = filtered_df.groupby(pd.Grouper(key='Date', freq='W-MON')).agg({
                'Status': [
                    'count',  # total trips
                    lambda x: (x == 'Completed').sum() / len(x) * 100  # completion rate
                ]
            })
            
            completed_grouped = completed_df.groupby(pd.Grouper(key='Date', freq='W-MON')).agg({
                'Trip_Time': 'mean',
                'On_Time_Pickup': lambda x: (x == 'Yes').sum() / len(x) * 100
            })
        elif freq == 'MS':
            # Group by month
            grouped_metrics = filtered_df.groupby(pd.Grouper(key='Date', freq='MS')).agg({
                'Status': [
                    'count',  # total trips
                    lambda x: (x == 'Completed').sum() / len(x) * 100  # completion rate
                ]
            })
            
            completed_grouped = completed_df.groupby(pd.Grouper(key='Date', freq='MS')).agg({
                'Trip_Time': 'mean',
                'On_Time_Pickup': lambda x: (x == 'Yes').sum() / len(x) * 100
            })
        else:
            # Group by year
            grouped_metrics = filtered_df.groupby(pd.Grouper(key='Date', freq='YS')).agg({
                'Status': [
                    'count',  # total trips
                    lambda x: (x == 'Completed').sum() / len(x) * 100  # completion rate
                ]
            })
            
            completed_grouped = completed_df.groupby(pd.Grouper(key='Date', freq='YS')).agg({
                'Trip_Time': 'mean',
                'On_Time_Pickup': lambda x: (x == 'Yes').sum() / len(x) * 100
            })
        
        # Flatten columns and combine
        grouped_metrics.columns = ['total_trips', 'completion_rate']
        grouped_metrics = grouped_metrics.join(completed_grouped)
        
        # Remove empty periods
        grouped_metrics = grouped_metrics[grouped_metrics['total_trips'] > 0]
        
        if len(grouped_metrics) == 0:
            print("No data found after grouping")
            return None
        
        # Calculate period averages
        period_avg_completion = grouped_metrics['completion_rate'].mean()
        period_avg_ontime = grouped_metrics['On_Time_Pickup'].mean()
        period_avg_time = grouped_metrics['Trip_Time'].mean()
        
        # Calculate performance score (composite)
        grouped_metrics['performance_score'] = (
            (grouped_metrics['completion_rate'] / 100 * 0.3) +
            (grouped_metrics['On_Time_Pickup'] / 100 * 0.4) +
            ((100 - grouped_metrics['Trip_Time'] / period_avg_time * 100) / 100 * 0.3)
        ) * 100
        
        period_avg_score = grouped_metrics['performance_score'].mean()
        
        # Create X-axis labels based on frequency
        x_pos = range(len(grouped_metrics))
        if freq == 'D':
            x_labels = [date.strftime('%a %m/%d') for date in grouped_metrics.index]
        elif freq == 'W-MON':
            x_labels = [f"Week {date.strftime('%m/%d')}" for date in grouped_metrics.index]
        elif freq == 'MS':
            x_labels = [date.strftime('%b %Y') for date in grouped_metrics.index]
        else:
            x_labels = [date.strftime('%Y') for date in grouped_metrics.index]
        
        # Create 2x2 subplot dashboard
        fig = make_subplots(rows=2, cols=2, subplot_titles=(
            'Completion Rate vs Period Average',
            'On-Time Rate vs Period Average',
            'Trip Time vs Period Average',
            'Overall Performance Score vs Period Average'
        ), specs=[[{"type": "xy"}, {"type": "xy"}], [{"type": "xy"}, {"type": "xy"}]])

        # Color scheme - consistent with other plots
        above_avg_color = '#3b82f6'  # Blue for above average performance
        below_avg_color = '#60a5fa'  # Light Blue for below average performance
        
        # Completion rate
        colors1 = [above_avg_color if x >= period_avg_completion else below_avg_color for x in grouped_metrics['completion_rate']]
        fig.add_trace(go.Bar(x=x_labels, y=grouped_metrics['completion_rate'], 
                            marker_color=colors1, 
                            name='Completion Rate',
                            text=[f"{v:.1f}%" for v in grouped_metrics['completion_rate']],
                            textposition='outside',
                            textfont=dict(size=9, color='#f9fafb')), row=1, col=1)

        # On-time rate
        colors2 = [above_avg_color if x >= period_avg_ontime else below_avg_color for x in grouped_metrics['On_Time_Pickup']]
        fig.add_trace(go.Bar(x=x_labels, y=grouped_metrics['On_Time_Pickup'], 
                            marker_color=colors2, 
                            name='On-Time Rate',
                            text=[f"{v:.1f}%" for v in grouped_metrics['On_Time_Pickup']],
                            textposition='outside',
                            textfont=dict(size=9, color='#f9fafb')), row=1, col=2)

        # Trip time (lower is better)
        colors3 = [above_avg_color if x >= period_avg_time else below_avg_color for x in grouped_metrics['Trip_Time']]
        fig.add_trace(go.Bar(x=x_labels, y=grouped_metrics['Trip_Time'], 
                            marker_color=colors3, 
                            name='Avg Trip Time (min)',
                            text=[f"{v:.1f} min" for v in grouped_metrics['Trip_Time']],
                            textposition='outside',
                            textfont=dict(size=9, color='#f9fafb')), row=2, col=1)

        # Overall performance score (reverted colors)
        colors4 = [below_avg_color if x <= period_avg_score else above_avg_color for x in grouped_metrics['performance_score']]
        fig.add_trace(go.Bar(x=x_labels, y=grouped_metrics['performance_score'], 
                            marker_color=colors4, 
                            name='Performance Score',
                            text=[f"{v:.1f}" for v in grouped_metrics['performance_score']],
                            textposition='outside',
                            textfont=dict(size=9, color='#f9fafb')), row=2, col=2)

        # Axis labels
        if period_type == 'daily' or freq == 'D':
            xlabel = 'Date'
            title = 'Daily Performance Benchmarking Dashboard'
        elif period_type == 'weekly' or freq == 'W-MON':
            xlabel = 'Week'
            title = 'Weekly Performance Benchmarking Dashboard'
        elif period_type == 'monthly' or freq == 'MS':
            xlabel = 'Month'
            title = 'Monthly Performance Benchmarking Dashboard'
        else:
            xlabel = 'Year'
            title = 'Yearly Performance Benchmarking Dashboard'
        
        # Update all subplot axes with consistent styling
        for row in [1, 2]:
            for col in [1, 2]:
                fig.update_xaxes(
                    title_text=xlabel, 
                    tickangle=45 if len(x_labels) > 7 else 0,
                    showgrid=True, 
                    gridcolor='rgba(255,255,255,0.05)',  # Very subtle grid lines
                    zeroline=False,
                    tickfont=dict(size=10, color='#ffffff'),  # Changed to pure white for better visibility
                    title_font=dict(size=12, color='#ffffff'),  # Changed to pure white
                    row=row, col=col
                )
                fig.update_yaxes(
                    showgrid=True, 
                    gridcolor='rgba(255,255,255,0.05)',  # Very subtle grid lines
                    zeroline=False,
                    tickfont=dict(size=10, color='#ffffff'),  # Changed to pure white
                    title_font=dict(size=12, color='#ffffff'),  # Changed to pure white
                    row=row, col=col
                )

        # Clean transparent layout - consistent with other plots
        fig.update_layout(
            title=title,
            title_font=dict(size=16, color='#ffffff', family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),  # Opaque white for main title
            plot_bgcolor='rgba(0,0,0,0)',  # Fully transparent plot background
            paper_bgcolor='rgba(0,0,0,0)',  # Fully transparent paper background
            height=900, 
            width=1400,
            font=dict(color='#ffffff', family="Inter, -apple-system, BlinkMacSystemFont, sans-serif"),  # Opaque white for all text
            showlegend=False,  # Remove legend to keep it clean
            annotations=[
                # Add average annotations outside the plot areas
                dict(text=f'Avg: {period_avg_completion:.1f}%', x=0.48, y=0.85, xref='paper', yref='paper', 
                    showarrow=False, font=dict(color='#ffffff', size=12)),  # Changed to pure white
                dict(text=f'Avg: {period_avg_ontime:.1f}%', x=1.02, y=0.85, xref='paper', yref='paper', 
                    showarrow=False, font=dict(color='#ffffff', size=12)),  # Changed to pure white
                dict(text=f'Avg: {period_avg_time:.1f} min', x=0.48, y=0.35, xref='paper', yref='paper', 
                    showarrow=False, font=dict(color='#ffffff', size=12)),  # Changed to pure white
                dict(text=f'Avg: {period_avg_score:.1f}', x=1.02, y=0.35, xref='paper', yref='paper', 
                    showarrow=False, font=dict(color='#ffffff', size=12))  # Changed to pure white
            ]
        )

        # Ensure subplot titles are opaque
        fig.for_each_annotation(lambda a: a.update(font=dict(color='#ffffff', size=12)))

        chart_filename = save_chart(fig, f"{period_type}_performance_benchmarking")
        return chart_filename
    
    
    # Handler methods for tool execution
    def handle_weekly_trip_summary(self, args):
        """Handle comprehensive trip summary queries with dynamic date range support"""
        start_date = args.get('start_date')
        end_date = args.get('end_date')
        period_type = args.get('period_type', 'weekly')
        
        # Filter data and get summary
        filtered_df = self.filter_data_by_date_range(start_date, end_date)
        summary = self.get_summary(filtered_df)
        chart_filename = self.create_summary_plot(start_date, end_date, period_type)
        
        if chart_filename is None:
            return "❌ No data found for the specified date range."
        
        # Create date range string for display
        if start_date and end_date:
            date_str = f" ({start_date} to {end_date})"
        else:
            date_str = ""
        
        response = f"""📊 **TRIP SUMMARY{date_str}**

🚗 **Trip Overview:**
• Total trips: {summary['total_trips']}
• Completed: {summary['completed_trips']} ({summary['completion_rate']:.1f}%)
• Cancelled: {summary['cancelled_trips']}

⏱️ **Performance Metrics:**
• Average trip time: {summary['avg_trip_time']:.1f} minutes
• On-time pickups: {summary['on_time_count']} ({summary['on_time_rate']:.1f}%)

📈 **Chart generated:** {chart_filename}
🔗 **View chart:** http://localhost:5001/chart/{chart_filename}"""
        
        return {"response": response, "chart": chart_filename}
    
    def handle_trip_cancellations(self, args):
        """Handle trip cancellation analysis with dynamic date range support"""
        cancelled_df = self.df[self.df['Status'] == 'Cancelled']
        total_trips = len(self.df)
        cancelled_count = len(cancelled_df)
        cancellation_rate = (cancelled_count / total_trips * 100) if total_trips > 0 else 0
        
        # Daily cancellation breakdown
        daily_cancellations = cancelled_df.groupby(cancelled_df['Date'].dt.day_name()).size()
        
        response = f"""❌ **TRIP CANCELLATIONS ANALYSIS**

📊 **Cancellation Overview:**
• Total cancelled trips: {cancelled_count}
• Cancellation rate: {cancellation_rate:.1f}%
• Total trips: {total_trips}

📅 **Daily Breakdown:**"""
        
        for day, count in daily_cancellations.items():
            response += f"\n• {day}: {count} cancellations"
        
        # Generate chart
        chart_filename = self.create_weekly_plot()
        
        response += f"\n\n📈 **Stacked bar chart generated:** {chart_filename}"
        response += f"\n📊 **Shows:** Daily breakdown with completed vs cancelled trips for each day"
        response += f"\n🔗 **View chart:** http://localhost:5001/chart/{chart_filename}"
        return {"response": response, "chart": chart_filename}
    
    def handle_trip_completions(self, args):
        """Handle trip completion analysis with dynamic date range support"""
        completed_df = self.df[self.df['Status'] == 'Completed']
        total_trips = len(self.df)
        completed_count = len(completed_df)
        completion_rate = (completed_count / total_trips * 100) if total_trips > 0 else 0
        
        # Daily completion breakdown
        daily_completions = completed_df.groupby(completed_df['Date'].dt.day_name()).size()
        
        response = f"""✅ **TRIP COMPLETIONS ANALYSIS**

📊 **Completion Overview:**
• Total completed trips: {completed_count}
• Completion rate: {completion_rate:.1f}%
• Total trips: {total_trips}

📅 **Daily Breakdown:**"""
        
        for day, count in daily_completions.items():
            response += f"\n• {day}: {count} completions"
        
        # Generate chart
        self.create_weekly_plot()
        
        response += "\n\n📈 **Weekly summary chart generated showing completion patterns!**"
        return response
    
    def handle_on_time_pickup_analysis(self, args):
        """Handle on-time pickup analysis with dynamic date range support"""
        start_date = args.get('start_date')
        end_date = args.get('end_date')
        period_type = args.get('period_type', 'weekly')
        date_description = args.get('date_description', '')
        
        # Filter data by date range
        filtered_df = self.filter_data_by_date_range(start_date, end_date)
        completed_df = filtered_df[filtered_df['Status'] == 'Completed']
        
        if len(completed_df) == 0:
            return "❌ No completed trips found for on-time pickup analysis in the specified date range."
        
        on_time_count = len(completed_df[completed_df['On_Time_Pickup'] == 'Yes'])
        total_completed = len(completed_df)
        on_time_rate = (on_time_count / total_completed * 100)
        
        # Get appropriate grouping frequency and labels
        freq, x_labels = self.get_grouping_freq_and_labels(filtered_df, period_type)
        
        # Dynamic breakdown based on frequency
        if freq == 'D':
            breakdown = completed_df.groupby(completed_df['Date'].dt.date).agg({
                'On_Time_Pickup': lambda x: (x == 'Yes').sum() / len(x) * 100
            })
            breakdown_labels = [date.strftime('%a %m/%d') for date in breakdown.index]
        elif freq == 'W-MON':
            breakdown = completed_df.groupby(pd.Grouper(key='Date', freq='W-MON')).agg({
                'On_Time_Pickup': lambda x: (x == 'Yes').sum() / len(x) * 100
            })
            breakdown_labels = [f"Week {date.strftime('%m/%d')}" for date in breakdown.index]
        elif freq == 'MS':
            breakdown = completed_df.groupby(pd.Grouper(key='Date', freq='MS')).agg({
                'On_Time_Pickup': lambda x: (x == 'Yes').sum() / len(x) * 100
            })
            breakdown_labels = [date.strftime('%b %Y') for date in breakdown.index]
        else:
            breakdown = completed_df.groupby(pd.Grouper(key='Date', freq='YS')).agg({
                'On_Time_Pickup': lambda x: (x == 'Yes').sum() / len(x) * 100
            })
            breakdown_labels = [date.strftime('%Y') for date in breakdown.index]
        
        # Remove empty periods
        breakdown = breakdown[breakdown['On_Time_Pickup'] > 0]
        
        response = f"""🎯 **DYNAMIC ON-TIME PICKUP ANALYSIS**

⏰ **On-Time Performance:**
• On-time pickups: {on_time_count} out of {total_completed}
• On-time rate: {on_time_rate:.1f}%
• Late pickups: {total_completed - on_time_count}

🎯 **Analysis Period:** {date_description or f"{start_date} to {end_date}"}
⏰ **Time Grouping:** {freq}

📅 **Period Breakdown:**"""
        
        for i, (period, rate) in enumerate(breakdown.iterrows()):
            status = "🟢" if rate['On_Time_Pickup'] >= 90 else "🟡" if rate['On_Time_Pickup'] >= 75 else "🔴"
            response += f"\n• {breakdown_labels[i]}: {rate['On_Time_Pickup']:.1f}% {status}"
        
        # Generate dynamic chart
        chart_filename = self.create_on_time_pickup_plot(start_date, end_date, period_type)
        
        if chart_filename:
            response += f"\n\n📈 **Dynamic on-time pickup analysis chart generated:** {chart_filename}"
            response += f"\n📊 **Shows:** {period_type.capitalize()} on-time pickup rates with performance zones"
            response += f"\n🔗 **View chart:** http://localhost:5001/chart/{chart_filename}"
        else:
            response += "\n\n❌ **Chart generation failed**"
        
        return {"response": response, "chart": chart_filename}
    
    def handle_trip_time_analysis(self, args):
        """Handle trip time analysis with dynamic date range support"""
        start_date = args.get('start_date')
        end_date = args.get('end_date')
        period_type = args.get('period_type', 'weekly')
        
        # Filter data
        filtered_df = self.filter_data_by_date_range(start_date, end_date)
        completed_df = filtered_df[filtered_df['Status'] == 'Completed']
        
        if len(completed_df) == 0:
            return "❌ No completed trips found for trip time analysis in the specified date range."
        
        avg_time = completed_df['Trip_Time'].mean()
        min_time = completed_df['Trip_Time'].min()
        max_time = completed_df['Trip_Time'].max()
        
        # Generate chart
        chart_filename = self.create_trip_time_plot(start_date, end_date, period_type)
        
        if chart_filename is None:
            return "❌ No data found for the specified date range."
        
        # Create date range string for display
        if start_date and end_date:
            date_str = f" ({start_date} to {end_date})"
        else:
            date_str = ""
        
        response = f"""⏱️ **TRIP TIME ANALYSIS{date_str}**

🕐 **Time Statistics:**
• Average trip time: {avg_time:.1f} minutes
• Shortest trip: {min_time:.1f} minutes
• Longest trip: {max_time:.1f} minutes

📈 **Chart generated:** {chart_filename}
🔗 **View chart:** http://localhost:5001/chart/{chart_filename}

✨ **Features:** Dynamic chart type (line/bar), performance zones, and time period grouping based on data range."""
        
        return {"response": response, "chart": chart_filename}
    
    def handle_completion_rate_analysis(self, args):
        """Handle completion rate analysis with dynamic date range support"""
        total_trips = len(self.df)
        completed_trips = len(self.df[self.df['Status'] == 'Completed'])
        completion_rate = (completed_trips / total_trips * 100) if total_trips > 0 else 0
        
        # Daily completion rates
        daily_completion_rates = self.df.groupby(self.df['Date'].dt.day_name())['Status'].apply(
            lambda x: (x == 'Completed').sum() / len(x) * 100
        ).round(1)
        
        response = f"""📊 **COMPLETION RATE ANALYSIS**

✅ **Overall Performance:**
• Completion rate: {completion_rate:.1f}%
• Completed trips: {completed_trips} out of {total_trips}
• Success ratio: {completed_trips}/{total_trips}

📅 **Daily Completion Rates:**"""
        
        for day, rate in daily_completion_rates.items():
            status = "🟢" if rate >= 90 else "🟡" if rate >= 75 else "🔴"
            response += f"\n• {day}: {rate:.1f}% {status}"
        
        # Generate chart
        self.create_weekly_plot()
        
        response += "\n\n📈 **Weekly summary chart generated showing completion rate trends!**"
        return response
    
# Multi-axis handler removed - now using dynamic single-axis charts with adaptive grouping
    
    def handle_performance_benchmarking(self, args):
        """Handle performance benchmarking with dynamic date range support"""
        start_date = args.get('start_date')
        end_date = args.get('end_date')
        period_type = args.get('period_type', 'weekly')
        date_description = args.get('date_description', '')
        
        # Filter data by date range
        filtered_df = self.filter_data_by_date_range(start_date, end_date)
        summary = self.get_summary(filtered_df)
        
        # Generate dynamic chart
        chart_filename = self.create_performance_benchmarking_chart(start_date, end_date, period_type)
        
        if chart_filename is None:
            return "❌ No data found for the specified date range."
        
        response = f"""📊 **DYNAMIC PERFORMANCE BENCHMARKING ANALYSIS**

🎯 **Analysis Period:** {date_description or f"{start_date} to {end_date}"}
⏰ **Time Grouping:** {self.get_grouping_freq_and_labels(filtered_df, period_type)[0]}

📊 **Performance Metrics:**
• Completion rate: {summary['completion_rate']:.1f}%
• On-time rate: {summary['on_time_rate']:.1f}%
• Average trip time: {summary['avg_trip_time']:.1f} min
• Performance score: {summary['performance_score']:.1f}/100

🏆 **Performance Standards:**
• Green: Above period average
• Red: Below period average
• Target: Consistent performance across time periods

📈 **Dynamic performance benchmarking dashboard generated with color-coded comparisons against period averages!**"""
        
        return {"response": response, "chart": chart_filename}
    


# Tool definitions for LLM with enhanced dynamic capabilities
TOOL_DEFINITIONS = [
    {
        "name": "get_weekly_trip_summary",
        "description": "🚀 DYNAMIC TRIP SUMMARY: Get comprehensive trip analysis with intelligent date range support. Automatically adapts time grouping (≤7 days: daily, ≤35 days: weekly, ≤400 days: monthly, >400 days: yearly) and chart types (≤21 days: bars, >21 days: lines) based on data range. Perfect for general overview, total trips, performance metrics, or summary data for any time period."
    },
    {
        "name": "get_trip_cancellations",
        "description": "❌ DYNAMIC CANCELLATION ANALYSIS: Analyze trip cancellations with smart date range filtering. Automatically adapts visualization type and time grouping based on data size. Shows cancellation rates, patterns, and trends. Use for cancelled trips, failure rates, or failed trip analysis for any time period."
    },
    {
        "name": "get_trip_completions", 
        "description": "✅ DYNAMIC COMPLETION ANALYSIS: Analyze trip completions with intelligent date range support. Automatically switches between bar/line charts and adjusts time grouping based on data range. Shows success rates, completion patterns, and performance trends. Use for completed trips, success analysis, or completion status for any time period."
    },
    {
        "name": "get_on_time_pickup_analysis",
        "description": "⏰ DYNAMIC ON-TIME ANALYSIS: Analyze on-time pickup performance with intelligent date range filtering. Automatically adapts chart types and time grouping based on data characteristics. Shows punctuality rates, timing patterns, and schedule adherence. Use for on-time pickups, punctuality analysis, pickup rates, or schedule compliance for any time period."
    },
    {
        "name": "get_trip_time_analysis",
        "description": "⏱️ DYNAMIC TRIP TIME ANALYSIS: Analyze trip duration and efficiency with intelligent date range support. Automatically switches between bar/line charts and adjusts time grouping (daily/weekly/monthly/yearly) based on data range. Shows trip time trends, efficiency patterns, and performance zones. Use for trip duration, time analysis, efficiency metrics, or how long trips take for any time period."
    },
    {
        "name": "get_completion_rate_analysis",
        "description": "📊 DYNAMIC COMPLETION RATE ANALYSIS: Analyze completion rates with intelligent date range filtering and adaptive visualizations. Automatically adjusts chart types and time grouping based on data size. Shows success percentages, completion trends, and performance patterns. Use for completion rates, success percentages, or completion statistics for any time period."
    },
    {
        "name": "get_performance_benchmarking",
        "description": "🏆 DYNAMIC PERFORMANCE BENCHMARKING: Create intelligent performance comparison dashboard with date range support. Automatically adapts time grouping and chart types based on data range. Compares performance against period averages with color-coded insights. Use for performance comparison, benchmarking, comparing against averages, performance standards, or how numbers compare to benchmarks for any time period."
    },

]

class ToolExecutor:
    def __init__(self, analytics_tools):
        """Initialize with analytics tools instance"""
        self.analytics_tools = analytics_tools
        
        # Map tool names to handler methods
        self.tool_functions = {
            "get_weekly_trip_summary": self.analytics_tools.handle_weekly_trip_summary,
            "get_trip_cancellations": self.analytics_tools.handle_trip_cancellations,
            "get_trip_completions": self.analytics_tools.handle_trip_completions,
            "get_on_time_pickup_analysis": self.analytics_tools.handle_on_time_pickup_analysis,
            "get_trip_time_analysis": self.analytics_tools.handle_trip_time_analysis,
            "get_completion_rate_analysis": self.analytics_tools.handle_completion_rate_analysis,
            "get_performance_benchmarking": self.analytics_tools.handle_performance_benchmarking,

        }
    
    def execute_tool(self, tool_name, tool_args):
        """Execute a tool by name"""
        if tool_name in self.tool_functions:
            print(f"Executing tool: {tool_name}")
            return self.tool_functions[tool_name](tool_args)
        else:
            return f"Tool '{tool_name}' not found"

def get_llm_response_with_tools(user_query, tools, llm_server_url='http://192.168.100.20:5000/chat'):
    """Send query to LLM with available tools"""
    try:
        # Prepare the payload for your LLM server
        payload = {
            'user_input': user_query,
            'tools': tools
        }
        
        response = requests.post(
            llm_server_url,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ LLM server error: {response.status_code}")
            return None
            
    except requests.exceptions.ConnectionError:
        print(f"❌ Could not connect to LLM server at {llm_server_url}")
        return None
    except requests.exceptions.Timeout:
        print("⏰ LLM request timed out")
        return None
    except Exception as e:
        print(f"❌ Error communicating with LLM: {e}")
        return None

def process_user_query(user_query, analytics_tools, tool_executor):
    """Process user query and determine if tools are needed using LLM-powered date parsing"""
    # Keywords that indicate trip-related queries
    trip_indicators = ['trip', 'cancel', 'complete', 'week', 'percentage', 'data', 'plot', 
                      'on-time', 'pickup', 'time', 'duration', 'average', 'rate', 'punctual',
                      'analytics', 'analysis', 'summary', 'report', 'benchmark', 'benchmarking',
                      'compare', 'comparison', 'performance', 'vs', 'against', 'daily',
                      'multi-axis', 'dashboard', 'pattern']
    
    # Check if query is related to trip analytics
    is_trip_related = any(indicator in user_query.lower() for indicator in trip_indicators)
    
    if is_trip_related:
        print("Trip analytics query detected")
        
        # Send query to LLM with tools for date parsing and tool selection
        print("Sending query to LLM for date parsing and tool selection...")
        llm_response = get_llm_response_with_tools(user_query, TOOL_DEFINITIONS, LLM_SERVER_URL)
        
        if not llm_response:
            return "❌ Could not get response from LLM server"
        
        tool_result = None
        
        # If LLM chose a tool, execute it with the parsed date range
        if isinstance(llm_response, dict) and llm_response.get('type') == 'tool_call':
            tool_call = llm_response.get('tool_call', {})
            tool_name = tool_call.get('name')
            tool_args = tool_call.get('arguments', {})
            
            # Extract date range from LLM response
            start_date = tool_args.get('start_date')
            end_date = tool_args.get('end_date')
            period_type = tool_args.get('period_type', 'weekly')
            date_description = tool_args.get('date_description', '')
            
            print(f"✅ LLM chose tool: {tool_name}")
            print(f"📅 Date range: {start_date} to {end_date}")
            print(f"📊 Period type: {period_type}")
            print(f"📝 Description: {date_description}")
            
            # Validate date range
            if not start_date or not end_date:
                return """⚠️ **Date Range Parsing Issue**

The LLM couldn't parse a valid date range from your query. Please try rephrasing with a clearer date specification:

**Examples:**
• "Show me last week's data"
• "Analyze past month performance"
• "Last 30 days trip analysis"
• "Month of June completion rates"
• "Q1 2024 on-time pickup analysis"

The system now uses natural language understanding, so you can use conversational date expressions! 📅"""
            
            # Add original query and date info to tool arguments
            tool_args['original_query'] = user_query
            tool_args['date_description'] = date_description
            
            if tool_name:
                tool_result = tool_executor.execute_tool(tool_name, tool_args)
            else:
                tool_result = "❌ No tool name provided by LLM"
        
        # If LLM chose a tool and it was executed, return result
        if isinstance(llm_response, dict) and llm_response.get('type') == 'tool_call':
            print("✅ LLM successfully chose and executed tool with date parsing")
            return tool_result
        
        # If LLM said no tool needed, provide helpful guidance
        elif isinstance(llm_response, dict) and llm_response.get('type') == 'text_response':
            print("💬 LLM provided general response instead of using trip tools")
            return get_fallback_response()
        
        # If LLM didn't provide a valid response, provide guidance
        if not isinstance(llm_response, dict) or llm_response.get('type') not in ['tool_call', 'text_response']:
            print("⚠️ LLM response unclear, providing guidance")
            return get_fallback_response()
        
        # Return the tool result or fallback
        return tool_result
    
    else:
        # For non-trip queries, provide guidance to ask about trip data
        print("🤖 Query doesn't seem trip-related, providing guidance...")
        return get_fallback_response()

# Flask app for server mode
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize SocketIO for real-time updates
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global analytics tools instance
analytics_tools = None
tool_executor = None

# Workflow state tracking
current_workflow_stage = None
workflow_progress = 0
LLM_SERVER_URL = 'http://192.168.100.20:5000/chat'

def update_workflow_stage(stage, progress=0):
    """Update workflow stage and emit to connected clients"""
    global current_workflow_stage, workflow_progress
    current_workflow_stage = stage
    workflow_progress = progress
    print(f"🔄 CSV Analytics Workflow stage: {stage} (progress: {progress}%)")
    
    # Emit to all connected clients
    socketio.emit('csv_workflow_update', {
        'stage': stage,
        'progress': progress
    })

# SocketIO events
@socketio.on('connect')
def handle_connect():
    print(f"🔌 CSV Analytics Client connected: {request.sid}")
    # Send current workflow status to newly connected client
    socketio.emit('csv_workflow_update', {
        'stage': current_workflow_stage,
        'progress': workflow_progress
    }, room=request.sid)

@socketio.on('disconnect')
def handle_disconnect():
    print(f"🔌 CSV Analytics Client disconnected: {request.sid}")

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "loaded": analytics_tools is not None})

@app.route('/process_query', methods=['POST'])
def process_query_endpoint():
    """Process a query from STT server"""
    global analytics_tools, tool_executor
    
    if not analytics_tools:
        return jsonify({"error": "Analytics not initialized"}), 500
    
    data = request.get_json()
    if not data or 'query' not in data:
        return jsonify({"error": "No query provided"}), 400
    
    user_query = data['query']
    print(f"📝 Processing query: '{user_query}'")
    
    try:
        # Update workflow stages
        update_workflow_stage('llm_processing', 20)
        # Process the query
        response = process_user_query(user_query, analytics_tools, tool_executor)
        
        # Update workflow to tool calling stage (chart generation will be handled in save_chart)
        update_workflow_stage('tool_calling', 70)
        
        return jsonify({
            "query": user_query,
            "response": response,
            "status": "success"
        })
        
    except Exception as e:
        print(f"❌ Error processing query: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/status', methods=['GET'])
def get_status():
    """Get current status"""
    global analytics_tools
    
    return jsonify({
        "loaded": analytics_tools is not None,
        "csv_file": "Generated_Trip_Data.csv" if analytics_tools else None,
        "total_trips": len(analytics_tools.df) if analytics_tools else 0
    })

@app.route('/chart/<filename>')
def serve_chart(filename):
    """Serve chart images"""
    try:
        # Update workflow to displaying graph stage when chart is requested
        update_workflow_stage('displaying_graph', 100)
        print(f"🖼️ Chart requested and served: {filename}")
        return send_from_directory(CHARTS_DIR, filename)
    except Exception as e:
        return jsonify({"error": "Chart not found"}), 404

@app.route('/charts', methods=['GET'])
def list_charts():
    """List available charts"""
    try:
        charts = []
        for filename in os.listdir(CHARTS_DIR):
            if filename.endswith('.png'):
                charts.append({
                    "filename": filename,
                    "url": f"/chart/{filename}"
                })
        return jsonify({"charts": charts})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def main():
    global analytics_tools, tool_executor, LLM_SERVER_URL
    
    import argparse
    
    parser = argparse.ArgumentParser(description="CSV Analytics Server")
    parser.add_argument("--csv-file", type=str, default="Generated_Trip_Data.csv",
                       help="Path to CSV file")
    parser.add_argument("--port", type=int, default=5001,
                       help="Port for server")
    parser.add_argument("--llm-url", type=str, default="http://192.168.100.20:5000/chat",
                       help="LLM server URL")
    
    args = parser.parse_args()
    
    # Update LLM server URL
    LLM_SERVER_URL = args.llm_url
    
    # Initialize analytics tools
    print(f"🚀 Starting CSV Analytics Server on port {args.port}")
    print(f"📊 Loading data from: {args.csv_file}")
    
    try:
        analytics_tools = TripAnalyticsTools(args.csv_file)
        tool_executor = ToolExecutor(analytics_tools)
        print("✅ Analytics tools initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize analytics: {e}")
        return
    
    print(f"📡 Endpoints available:")
    print(f"   GET  /health - Health check")
    print(f"   GET  /status - Server status")
    print(f"   POST /process_query - Process analytics query")
    print()
    
    try:
        print(f"🔌 Starting SocketIO server on port {args.port}")
        socketio.run(app, host='0.0.0.0', port=args.port, debug=False)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")

if __name__ == "__main__":
    main()
