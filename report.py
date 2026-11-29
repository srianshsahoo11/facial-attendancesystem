from datetime import datetime
import csv
import sqlite3

def generate_daily_report():
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()
    
    # Get today's date in YYYY-MM-DD format
    today = datetime.now().strftime('%Y-%m-%d')
    
    # Query today's attendance records joined with user names and roles
    cursor.execute('''
        SELECT users.name, users.role, attendance.timestamp, attendance.status, attendance.shift 
        FROM attendance 
        JOIN users ON attendance.user_id = users.id 
        WHERE date(attendance.timestamp) = ?
    ''', (today,))
    
    records = cursor.fetchall()
    conn.close()
    
    if not records:
        print(f"No attendance records found for today ({today}).")
        return
    
    print("\n" + "="*50)
    print(f"       END-OF-DAY ATTENDANCE REPORT ({today})")
    print("="*50)
    print(f"{'Name':<15} | {'Role':<12} | {'Shift':<22} | {'Time':<19}")
    print("-" * 75)
    
    # Also save to a CSV file for the owner
    csv_filename = f"attendance_report_{today}.csv"
    with open(csv_filename, mode='w', newline='') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Name", "Role", "Shift", "Timestamp", "Status"])
        
        for row in records:
            name, role, timestamp, status, shift = row
            print(f"{name:<15} | {role:<12} | {shift:<22} | {timestamp:<19}")
            writer.writerow([name, role, shift, timestamp, status])
            
    print("="*50)
    print(f"Report successfully saved as '{csv_filename}'!")

if __name__ == '__main__':
    generate_daily_report()