#!/usr/bin/env python3
"""
Test script for Analytics API endpoints
"""
import requests
import json
import time

# API Configuration
BASE_URL = "http://localhost:8000/api/v1"
TEST_EMAIL = "test@example.com"
TEST_PASSWORD = "testpassword123"

def get_auth_token():
    """Get authentication token"""
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    })
    
    if response.status_code == 200:
        return response.json()["access_token"]
    else:
        print(f"❌ Failed to authenticate: {response.text}")
        return None

def test_analytics_endpoints(token):
    """Test all analytics API endpoints"""
    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n📊 Testing Analytics API Endpoints...")
    
    # Test parameters
    test_params = {
        "days": 30,
        "organization_id": 1  # Assuming organization exists
    }
    
    # Test 1: Lead Overview
    print("\n📈 Test 1: Lead Overview Analytics...")
    response = requests.get(f"{BASE_URL}/analytics/overview", headers=headers, params=test_params)
    
    if response.status_code == 200:
        overview = response.json()
        print("✅ Lead Overview retrieved successfully!")
        print(f"   - Total Leads: {overview['overview']['total_leads']}")
        print(f"   - Qualified Leads: {overview['overview']['qualified_leads']}")
        print(f"   - Conversion Rate: {overview['overview']['conversion_rate']}%")
        print(f"   - Growth Rate: {overview['overview']['growth_rate']}%")
        print(f"   - Total Value: ${overview['overview']['total_estimated_value']:,.2f}")
        print(f"   - Won Value: ${overview['overview']['won_value']:,.2f}")
        print(f"   - Status Distribution: {len(overview['status_distribution'])} statuses")
        print(f"   - Priority Distribution: {len(overview['priority_distribution'])} priorities")
    else:
        print(f"❌ Failed to get overview: {response.text}")
    
    # Test 2: Conversion Funnel
    print("\n🔄 Test 2: Conversion Funnel Analytics...")
    response = requests.get(f"{BASE_URL}/analytics/conversion-funnel", headers=headers, params=test_params)
    
    if response.status_code == 200:
        funnel = response.json()
        print("✅ Conversion Funnel retrieved successfully!")
        print(f"   - Total Leads in Funnel: {funnel['total_leads']}")
        print(f"   - Overall Conversion: {funnel['overall_conversion']}%")
        print("   - Funnel Stages:")
        for stage in funnel['funnel']:
            print(f"     • {stage['label']}: {stage['count']} ({stage['percentage']}%)")
        print("   - Conversion Rates:")
        for rate in funnel['conversion_rates'][:3]:  # Show first 3
            print(f"     • {rate['from_stage']} → {rate['to_stage']}: {rate['rate']}%")
    else:
        print(f"❌ Failed to get funnel: {response.text}")
    
    # Test 3: Source Performance
    print("\n🎯 Test 3: Source Performance Analytics...")
    response = requests.get(f"{BASE_URL}/analytics/source-performance", headers=headers, params=test_params)
    
    if response.status_code == 200:
        sources = response.json()
        print(f"✅ Source Performance retrieved successfully! ({len(sources)} sources)")
        print("   - Top 3 Sources:")
        for source in sources[:3]:
            print(f"     • {source['source_name']}: {source['total_leads']} leads, {source['conversion_rate']}% conversion, ${source['won_value']:,.2f} revenue")
    else:
        print(f"❌ Failed to get source performance: {response.text}")
    
    # Test 4: Time Series Data
    print("\n📅 Test 4: Time Series Analytics...")
    time_params = {**test_params, "interval": "day"}
    response = requests.get(f"{BASE_URL}/analytics/time-series", headers=headers, params=time_params)
    
    if response.status_code == 200:
        time_series = response.json()
        print("✅ Time Series data retrieved successfully!")
        print(f"   - Data Points: {time_series['total_points']}")
        print(f"   - Interval: {time_series['interval']}")
        print(f"   - Date Range: {time_series['date_range']['start']} to {time_series['date_range']['end']}")
        if time_series['time_series']:
            recent_point = time_series['time_series'][-1]
            print(f"   - Latest Data Point: {recent_point['leads_created']} created, {recent_point['leads_qualified']} qualified, {recent_point['leads_won']} won")
    else:
        print(f"❌ Failed to get time series: {response.text}")
    
    # Test 5: Team Performance
    print("\n👥 Test 5: Team Performance Analytics...")
    response = requests.get(f"{BASE_URL}/analytics/team-performance", headers=headers, params=test_params)
    
    if response.status_code == 200:
        teams = response.json()
        print(f"✅ Team Performance retrieved successfully! ({len(teams)} teams)")
        if teams:
            print("   - Top Teams:")
            for team in teams[:3]:
                print(f"     • {team['team_name']}: {team['total_leads']} leads, {team['conversion_rate']}% conversion, ${team['won_value']:,.2f} revenue")
        else:
            print("   - No team data available")
    else:
        print(f"❌ Failed to get team performance: {response.text}")
    
    # Test 6: Activity Analytics
    print("\n📋 Test 6: Activity Analytics...")
    response = requests.get(f"{BASE_URL}/analytics/activity-analytics", headers=headers, params=test_params)
    
    if response.status_code == 200:
        activities = response.json()
        print("✅ Activity Analytics retrieved successfully!")
        print(f"   - Total Activities: {activities['total_activities']}")
        print(f"   - Activity Types: {len(activities['activity_types'])}")
        print(f"   - Daily Activity Points: {len(activities['daily_activities'])}")
        print(f"   - Most Active Leads: {len(activities['most_active_leads'])}")
        
        if activities['activity_types']:
            print("   - Activity Type Distribution:")
            for activity_type in activities['activity_types'][:3]:
                print(f"     • {activity_type['type']}: {activity_type['count']}")
    else:
        print(f"❌ Failed to get activity analytics: {response.text}")
    
    # Test 7: Dashboard Data (Comprehensive)
    print("\n🎛️ Test 7: Complete Dashboard Data...")
    response = requests.get(f"{BASE_URL}/analytics/dashboard", headers=headers, params=test_params)
    
    if response.status_code == 200:
        dashboard = response.json()
        print("✅ Dashboard data retrieved successfully!")
        print(f"   - Generated at: {dashboard['generated_at']}")
        print(f"   - Period: {dashboard['period_days']} days")
        print(f"   - Organization ID: {dashboard['organization_id']}")
        print("   - Components included:")
        print(f"     • Overview: ✅")
        print(f"     • Conversion Funnel: ✅")
        print(f"     • Top Sources: {len(dashboard['top_sources'])} sources")
        print(f"     • Time Series: {len(dashboard['time_series']['time_series'])} data points")
        print(f"     • Recent Activities: ✅")
    else:
        print(f"❌ Failed to get dashboard data: {response.text}")
    
    # Test 8: Export Analytics (JSON)
    print("\n📤 Test 8: Export Analytics Data...")
    export_params = {**test_params, "format": "json"}
    response = requests.get(f"{BASE_URL}/analytics/export", headers=headers, params=export_params)
    
    if response.status_code == 200:
        export_data = response.json()
        print("✅ Analytics export (JSON) retrieved successfully!")
        print(f"   - Format: {export_data['format']}")
        print(f"   - Exported at: {export_data['exported_at']}")
        print(f"   - Period: {export_data['period_days']} days")
        print("   - Data sections included:")
        for section in export_data['data'].keys():
            print(f"     • {section}: ✅")
    else:
        print(f"❌ Failed to export analytics: {response.text}")
    
    # Test 9: Export Analytics Data (CSV format)
    print("\n📊 Test 9: Export Analytics Data (CSV)...")
    csv_params = {**test_params, "format": "csv"}
    response = requests.get(f"{BASE_URL}/analytics/export", headers=headers, params=csv_params)
    
    if response.status_code == 200:
        csv_data = response.json()
        print("✅ Analytics export (CSV) retrieved successfully!")
        print(f"   - Format: {csv_data['format']}")
        print(f"   - CSV Ready: {csv_data['csv_ready']}")
        print("   - CSV Data sections:")
        for section in csv_data['data'].keys():
            print(f"     • {section}: ✅")
    else:
        print(f"❌ Failed to export CSV analytics: {response.text}")
    
    # Test 10: Export Analytics Data (Excel format)
    print("\n📈 Test 10: Export Analytics Data (Excel)...")
    excel_params = {**test_params, "format": "excel"}
    response = requests.get(f"{BASE_URL}/analytics/export", headers=headers, params=excel_params)
    
    if response.status_code == 200:
        excel_data = response.json()
        print("✅ Analytics export (Excel) retrieved successfully!")
        print(f"   - Format: {excel_data['format']}")
        print(f"   - Excel Ready: {excel_data['excel_ready']}")
        print(f"   - Filename: {excel_data['filename']}")
        print("   - Excel Workbook sheets:")
        for sheet_name, sheet_data in excel_data['data']['workbook'].items():
            print(f"     • {sheet_data['sheet_name']}: {len(sheet_data['data'])} rows, {sheet_data['formatting']['title']}")
    else:
        print(f"❌ Failed to export Excel analytics: {response.text}")
    
    # Test 11: Export Analytics Data (PDF format)
    print("\n📄 Test 11: Export Analytics Data (PDF)...")
    pdf_params = {**test_params, "format": "pdf"}
    response = requests.get(f"{BASE_URL}/analytics/export", headers=headers, params=pdf_params)
    
    if response.status_code == 200:
        pdf_data = response.json()
        print("✅ Analytics export (PDF) retrieved successfully!")
        print(f"   - Format: {pdf_data['format']}")
        print(f"   - PDF Ready: {pdf_data['pdf_ready']}")
        print(f"   - Filename: {pdf_data['filename']}")
        print(f"   - Document Title: {pdf_data['data']['document']['title']}")
        print(f"   - Document Sections: {len(pdf_data['data']['document']['sections'])}")
        print("   - PDF Report sections:")
        for section in pdf_data['data']['document']['sections']:
            print(f"     • {section['title']} ({section['type']})")
    else:
        print(f"❌ Failed to export PDF analytics: {response.text}")
    
    # Test 12: Different Time Periods
    print("\n⏰ Test 12: Different Time Periods...")
    time_periods = [7, 30, 90, 365]
    
    for days in time_periods:
        params = {"days": days, "organization_id": 1}
        response = requests.get(f"{BASE_URL}/analytics/overview", headers=headers, params=params)
        
        if response.status_code == 200:
            data = response.json()
            total_leads = data['overview']['total_leads']
            period_leads = data['overview']['period_leads']
            growth_rate = data['overview']['growth_rate']
            print(f"   - Last {days} days: {period_leads} leads ({growth_rate:+.1f}% growth) out of {total_leads} total")
        else:
            print(f"   - ❌ Failed for {days} days period")

def main():
    """Main test function"""
    print("🚀 Testing Analytics API Endpoints")
    print("=" * 60)
    
    # Get authentication token
    token = get_auth_token()
    if not token:
        print("❌ Cannot proceed without authentication")
        return
    
    print("✅ Authentication successful")
    
    # Test analytics functionality
    test_analytics_endpoints(token)
    
    print("\n🎉 Analytics API testing completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
