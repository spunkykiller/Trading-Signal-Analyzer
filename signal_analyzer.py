import os
import re
import sys
from datetime import datetime
from bs4 import BeautifulSoup
from collections import defaultdict

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
import json

def parse_html_file(filepath):
    """Parse a single HTML file and extract messages with timestamps"""
    with open(filepath, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    messages = []
    current_date = None
    
    # Find all message divs
    for div in soup.find_all('div', class_=True):
        # Check if it's a date marker
        if 'service' in div.get('class', []) and 'message' in div.get('class', []):
            date_div = div.find('div', class_='body details')
            if date_div:
                date_text = date_div.get_text(strip=True)
                # Try to parse date like "17 December 2022"
                try:
                    current_date = datetime.strptime(date_text, '%d %B %Y').date()
                except:
                    pass
        
        # Check if it's a regular message
        if 'default' in div.get('class', []) and 'message' in div.get('class', []):
            # Get timestamp
            date_div = div.find('div', class_='pull_right date details')
            if date_div and current_date:
                time_text = date_div.get_text(strip=True)
                title = date_div.get('title', '')
                
                # Parse time
                try:
                    time_parts = time_text.split(':')
                    hour = int(time_parts[0])
                    minute = int(time_parts[1])
                except:
                    continue
                
                # Get message text
                text_div = div.find('div', class_='text')
                if text_div:
                    text = text_div.get_text(strip=True)
                    
                    # Check if message has tick mark
                    has_tick = '✅' in text
                    
                    # Extract numbers (like 200, 300, 400, etc.)
                    numbers = re.findall(r'\b([2-9]\d{2,3})\s*✅', text)
                    
                    if has_tick and numbers:
                        for num in numbers:
                            messages.append({
                                'date': current_date,
                                'hour': hour,
                                'minute': minute,
                                'time': f"{hour:02d}:{minute:02d}",
                                'number': int(num),
                                'text': text[:100]  # First 100 chars for reference
                            })
    
    return messages

def analyze_signals(messages):
    """Analyze signal patterns by day and time"""
    # Group by day of week and hour
    by_day = defaultdict(lambda: defaultdict(int))
    by_hour = defaultdict(int)
    by_time_slot = defaultdict(int)
    
    first_date = None
    last_date = None
    
    for msg in messages:
        date = msg['date']
        if first_date is None or date < first_date:
            first_date = date
        if last_date is None or date > last_date:
            last_date = date
        
        day_name = date.strftime('%A')
        hour = msg['hour']
        
        by_day[day_name][hour] += 1
        by_hour[hour] += 1
        
        # Create time slots (morning, afternoon, etc.)
        if 6 <= hour < 10:
            slot = "Early Morning (6-10 AM)"
        elif 10 <= hour < 12:
            slot = "Late Morning (10-12 PM)"
        elif 12 <= hour < 15:
            slot = "Early Afternoon (12-3 PM)"
        elif 15 <= hour < 18:
            slot = "Late Afternoon (3-6 PM)"
        else:
            slot = "Other"
        
        by_time_slot[slot] += 1
    
    return {
        'first_date': first_date,
        'last_date': last_date,
        'total_signals': len(messages),
        'by_day': dict(by_day),
        'by_hour': dict(sorted(by_hour.items())),
        'by_time_slot': dict(sorted(by_time_slot.items(), key=lambda x: x[1], reverse=True))
    }

def main():
    # Get all HTML files
    base_dir = os.path.dirname(os.path.abspath(__file__))
    messages_dir = os.path.join(base_dir, 'Messages')
    
    if not os.path.exists(messages_dir):
        print(f"Error: Messages directory not found at {messages_dir}")
        return

    html_files = [f for f in os.listdir(messages_dir) if f.startswith('messages') and f.endswith('.html')]
    
    print(f"Found {len(html_files)} HTML files to analyze in {messages_dir}...")
    
    all_messages = []
    
    for html_file in sorted(html_files):
        filepath = os.path.join(messages_dir, html_file)
        print(f"Processing {html_file}...")
        messages = parse_html_file(filepath)
        all_messages.extend(messages)
    
    print(f"\nTotal signals with ✅ and numbers found: {len(all_messages)}")
    
    if all_messages:
        # Analyze patterns
        analysis = analyze_signals(all_messages)
        
        print("\n" + "="*60)
        print("SIGNAL ANALYSIS REPORT")
        print("="*60)
        
        print(f"\nFirst signal date: {analysis['first_date']}")
        print(f"Last signal date: {analysis['last_date']}")
        print(f"Total signals analyzed: {analysis['total_signals']}")
        
        print("\n" + "-"*60)
        print("SIGNALS BY TIME SLOT:")
        print("-"*60)
        for slot, count in analysis['by_time_slot'].items():
            percentage = (count / analysis['total_signals'] * 100)
            print(f"{slot:30s}: {count:4d} signals ({percentage:5.1f}%)")
        
        print("\n" + "-"*60)
        print("SIGNALS BY HOUR OF DAY:")
        print("-"*60)
        for hour, count in analysis['by_hour'].items():
            percentage = (count / analysis['total_signals'] * 100)
            bar = '█' * int(percentage / 2)
            print(f"{hour:02d}:00 - {hour:02d}:59: {count:4d} signals ({percentage:5.1f}%) {bar}")
        
        print("\n" + "-"*60)
        print("SIGNALS BY DAY OF WEEK:")
        print("-"*60)
        day_totals = {}
        for day, hours in analysis['by_day'].items():
            total = sum(hours.values())
            day_totals[day] = total
        
        for day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']:
            if day in day_totals:
                count = day_totals[day]
                percentage = (count / analysis['total_signals'] * 100)
                print(f"{day:12s}: {count:4d} signals ({percentage:5.1f}%)")
        
        print("\n" + "-"*60)
        print("HIGHEST PROBABILITY TIMES:")
        print("-"*60)
        
        # Find top 5 hours
        top_hours = sorted(analysis['by_hour'].items(), key=lambda x: x[1], reverse=True)[:5]
        for i, (hour, count) in enumerate(top_hours, 1):
            percentage = (count / analysis['total_signals'] * 100)
            print(f"{i}. {hour:02d}:00-{hour:02d}:59 -> {count} signals ({percentage:.1f}%)")
        
        # Save detailed results to JSON
        # Convert dates to strings for JSON serialization
        analysis_for_json = {
            'first_date': str(analysis['first_date']),
            'last_date': str(analysis['last_date']),
            'total_signals': analysis['total_signals'],
            'by_hour': analysis['by_hour'],
            'by_time_slot': analysis['by_time_slot'],
            'by_day': analysis['by_day']
        }
        
        output_file = os.path.join(base_dir, 'signal_analysis.json')
        with open(output_file, 'w') as f:
            json.dump(analysis_for_json, f, indent=2)
        
        print(f"\n✅ Detailed analysis saved to: signal_analysis.json")
        
        # Save sample messages for review
        sample_file = os.path.join(base_dir, 'sample_signals.txt')
        with open(sample_file, 'w', encoding='utf-8') as f:
            f.write("SAMPLE SIGNALS (First 50)\n")
            f.write("="*80 + "\n\n")
            for i, msg in enumerate(all_messages[:50], 1):
                f.write(f"{i}. Date: {msg['date']}, Time: {msg['time']}, Number: {msg['number']}\n")
                f.write(f"   Text: {msg['text']}\n\n")
        
        print(f"✅ Sample signals saved to: sample_signals.txt")
    
    else:
        print("No signals with ✅ and numbers found!")

if __name__ == "__main__":
    main()
